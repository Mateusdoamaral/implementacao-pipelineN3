
import pandas as pd
import pymongo
import os
import certifi

# Configurações do Banco e Arquivos
STRING_CONEXAO = "mongodb+srv://..."  # <--- INSIRA SUA STRING DE CONEXÃO AQUI
NOME_BANCO = "cafeteria_bigdata"
ARQUIVO_CSV = 'coffee_shop_sales.csv'

def conectar_mongo():
    """Estabelece conexão com o MongoDB Atlas usando certificados seguros."""
    try:
        # Usa certifi para garantir que o SSL funcione em qualquer SO
        client = pymongo.MongoClient(STRING_CONEXAO, tlsCAFile=certifi.where())
        client.admin.command('ping')
        return client
    except Exception as e:
        print(f"Erro de conexão: {e}")
        return None

def processar_dados():
    print("Iniciando processamento ETL...")

    # Validação do arquivo de entrada
    arquivo_alvo = ARQUIVO_CSV
    if not os.path.exists(ARQUIVO_CSV):
        # Fallback: procura qualquer CSV na pasta
        csvs = [f for f in os.listdir('.') if f.endswith('.csv')]
        if csvs:
            arquivo_alvo = csvs[0]
            print(f"Aviso: Usando '{arquivo_alvo}' como fonte de dados.")
        else:
            print("Erro: Nenhum arquivo CSV encontrado.")
            return

    # 1. Extração
    df = pd.read_csv(arquivo_alvo)
    
    # 2. Transformação e Limpeza
    # Unificação de data/hora (Tratamento para formatos variados)
    try:
        if 'transaction_date' in df.columns and 'transaction_time' in df.columns:
            df['data_hora'] = pd.to_datetime(df['transaction_date'] + ' ' + df['transaction_time'], format='mixed')
        elif 'Date' in df.columns and 'Time' in df.columns:
            df['data_hora'] = pd.to_datetime(df['Date'] + ' ' + df['Time'], format='mixed')
        else:
            col_data = next((c for c in df.columns if 'date' in c.lower() or 'time' in c.lower()), None)
            df['data_hora'] = pd.to_datetime(df[col_data], format='mixed')
    except Exception as e:
        print(f"Falha ao processar datas: {e}")
        return

    # Enriquecimento (Dimensão Tempo)
    df['data_str'] = df['data_hora'].dt.strftime('%Y-%m-%d')
    df['ano'] = df['data_hora'].dt.year
    df['mes'] = df['data_hora'].dt.month
    
    # Normalização monetária
    col_preco = next((c for c in df.columns if c in ['money', 'price', 'unit_price', 'amount']), None)
    col_qtd = next((c for c in df.columns if c in ['transaction_qty', 'qty', 'quantity']), None)

    if not col_preco:
        print("Erro: Coluna de valor não identificada.")
        return

    # Remove formatação de moeda se necessário
    if df[col_preco].dtype == 'O':
        df[col_preco] = df[col_preco].astype(str).str.replace('$', '').astype(float)

    # Cálculo do valor total
    if col_qtd:
        df['total_venda'] = df[col_qtd] * df[col_preco]
    else:
        df['total_venda'] = df[col_preco]
        col_qtd = 'qtd_temp'
        df[col_qtd] = 1

    # 3. Agregações (Regras de Negócio N2)
    # Agregado Diário
    agg_diaria = df.groupby('data_str').agg(
        total_vendas=('total_venda', 'sum'),
        qtd_transacoes=('total_venda', 'count'),
        ticket_medio=('total_venda', 'mean')
    ).reset_index()

    # Agregado por Produto
    agg_produto = None
    col_prod_nome = next((c for c in ['coffee_name', 'product_detail', 'product_name'] if c in df.columns), None)
    
    if col_prod_nome:
        agg_produto = df.groupby(['data_str', col_prod_nome]).agg(
            total_vendas=('total_venda', 'sum'),
            qtd_vendida=(col_qtd, 'sum')
        ).reset_index()

    # Persistência em Parquet (Data Lake)
    agg_diaria.to_parquet('agg_venda_diaria.parquet')
    if agg_produto is not None:
        agg_produto.to_parquet('agg_venda_produto.parquet')
    
    print("Arquivos Parquet gerados localmente.")

    # 4. Carga (Load) no MongoDB Atlas
    client = conectar_mongo()
    if client:
        db = client[NOME_BANCO]
        
        # Carga Diária
        coll_diaria = db['agg_venda_diaria']
        coll_diaria.delete_many({}) # Limpeza prévia para evitar duplicatas em testes
        coll_diaria.insert_many(agg_diaria.to_dict('records'))
        print(f"Sucesso: {len(agg_diaria)} registros inseridos em 'agg_venda_diaria'.")

        # Carga Produto
        if agg_produto is not None:
            coll_prod = db['agg_venda_produto_dia']
            coll_prod.delete_many({})
            coll_prod.insert_many(agg_produto.to_dict('records'))
            print(f"Sucesso: {len(agg_produto)} registros inseridos em 'agg_venda_produto_dia'.")
        
        print("Pipeline finalizado com sucesso.")
    else:
        print("Pipeline finalizado apenas com arquivos locais (sem conexão ao banco).")

if __name__ == "__main__":
    if "mongodb+srv" in STRING_CONEXAO:
        processar_dados()
    else:
        print("Configure a STRING_CONEXAO no arquivo antes de executar.")