# Pipeline de Big Data - Ingestão de Vendas de Café

Este repositório contém a implementação da **Avaliação N3**, referente ao desenvolvimento de um *pipeline* de ingestão e processamento de dados baseado no projeto planejado na etapa N2. O objetivo é ler dados transacionais brutos, realizar limpeza e transformação, e persistir os resultados em formatos otimizados e em um banco NoSQL.

## 📋 Funcionalidades

* **Extração:**

  * Leitura de datasets de vendas, como `coffee_shop_sales.csv`.

* **Transformação:**

  * Unificação e padronização de campos de data e hora.
  * Conversão e tratamento de tipos (moeda, inteiros, datas).
  * Cálculo de agregações:

    * Vendas diárias.
    * Vendas por produto.

* **Carga:**

  * Exportação local dos dados transformados em formato **Parquet**.
  * Inserção dos dados agregados como documentos JSON no **MongoDB Atlas**.

---

## 🛠️ Tecnologias Utilizadas

* **Linguagem:** Python 3.8+
* **Bibliotecas:** Pandas, PyMongo, PyArrow, FastParquet, Certifi
* **Banco de Dados:** MongoDB Atlas (Cluster M0 Sandbox)

---

## ⚙️ Instalação e Configuração

### 1. Preparar o Ambiente

#### Linux/macOS:

```bash
# Criar ambiente virtual
python3 -m venv venv

# Ativar ambiente
source venv/bin/activate

# Instalar dependências
pip install -r requirements.txt
```

#### Windows:

```bash
# Criar ambiente virtual
python -m venv venv

# Ativar ambiente
.\venv\Scripts\activate

# Instalar dependências
pip install -r requirements.txt
```

---

### 2. Configurar Conexão com o MongoDB Atlas

Antes da execução, configure sua string de conexão:

1. Abra o arquivo `pipeline_vendas.py`.
2. Localize a variável `STRING_CONEXAO` no início do arquivo.
3. Substitua pelo valor da string fornecida pelo MongoDB Atlas.

   * Exemplo: `mongodb+srv://usuario:senha@cluster0.abcde.mongodb.net/`
4. Certifique-se de liberar o IP da sua máquina em **Network Access** no painel do Atlas (ou configure `0.0.0.0/0`).

---

## ▶️ Execução

Certifique-se de que o dataset (ex.: `coffee_shop_sales.csv`) está na raiz do projeto.

```bash
python pipeline_vendas.py
```

---

## 📊 Resultados

Ao final da execução, serão gerados:

### 1. Arquivos Locais (Parquet)

* `agg_venda_diaria.parquet`
* `agg_venda_produto.parquet`

### 2. Coleções no MongoDB (Database: `cafeteria_bigdata`)

* **agg_venda_diaria**: total de vendas, quantidade de transações e ticket médio por dia.
* **agg_venda_produto_dia**: desempenho de vendas de cada produto por data.

---

## 📁 Estrutura do Projeto

```
├── coffee_shop_sales.csv
├── pipeline_vendas.py
├── requirements.txt
├── agg_venda_diaria.parquet
├── agg_venda_produto.parquet
└── README.md
```

---