# 📦 Amazon Distributed Crawler

Sistema distribuído para monitoramento de produtos da Amazon.\
A API gerencia o cadastro de produtos e a criação de jobs; um worker
assíncrono separado processa as tasks e gera snapshots das coletas.\
O objetivo é ter uma base simples, leve e escalável, fácil de evoluir.

------------------------------------------------------------------------

## 🧱 Recursos principais

-   Cadastro de sites (ex.: Amazon Brasil)\
-   Cadastro de produtos (ASIN + URL)\
-   Criação de jobs de monitoramento\
-   Geração automática de tasks pendentes\
-   Worker assíncrono que processa uma task por vez\
-   Registro de snapshots por execução\
-   Rotas para reprocessar jobs\
-   Logs estruturados em JSON\
-   Estrutura preparada para futura integração com Redis/filas

------------------------------------------------------------------------

## 🚀 Como funciona (resumo)

1.  Cadastre um produto via API\
2.  Crie um job para esse produto\
3.  O sistema cria automaticamente uma task pendente\
4.  Rode o worker (`python worker.py`)\
5.  O worker executa a coleta e salva um snapshot\
6.  Consulte o histórico via API

Simples e direto.

------------------------------------------------------------------------

## 📁 Estrutura do projeto

    amazon_crawler/
    │
    ├─ app/
    │  ├─ main.py
    │  ├─ db.py
    │  ├─ models.py
    │  ├─ schemas.py
    │  ├─ core/
    │  │  ├─ config.py
    │  │  └─ logger.py
    │  └─ services/
    │     └─ amazon_client.py
    │
    ├─ worker.py
    ├─ requirements.txt
    └─ .env

------------------------------------------------------------------------

## 🛠️ Rodando o projeto

### 1. Instale as dependências:

``` bash
pip install -r requirements.txt
```

### 2. Inicie a API:

``` bash
uvicorn app.main:app --reload
```

### 3. Rode o worker (em outro terminal):

``` bash
python worker.py
```

------------------------------------------------------------------------

## 📚 Documentação da API

A documentação automática está disponível em:

    http://127.0.0.1:8000/docs

------------------------------------------------------------------------

## 🔗 Endpoints principais

  Ação               Método / Rota
  ------------------ ----------------------------------------
  Criar site         `POST /sites`
  Criar produto      `POST /products`
  Criar job          `POST /products/{product_id}/jobs`
  Reprocessar job    `POST /jobs/{job_id}/reprocess`
  Listar snapshots   `GET /products/{product_id}/snapshots`

------------------------------------------------------------------------

## 🧪 Exemplo rápido

### Criar site:

``` json
{
  "name": "Amazon BR",
  "base_url": "https://www.amazon.com.br"
}
```

### Criar produto:

``` json
{
  "site_id": 1,
  "asin": "B0CHX9RCNM",
  "url": "https://www.amazon.com.br/dp/B0CHX9RCNM",
  "name": "Echo Pop"
}
```

### Criar job:

    POST /products/1/jobs

### Rodar worker:

    python worker.py

### Consultar snapshots:

    GET /products/1/snapshots

------------------------------------------------------------------------

## ⚙️ Como funciona a coleta

A coleta usa a URL real do produto e armazena:

-   status code\
-   tamanho da página\
-   título da página\
-   conteúdo bruto (`raw_payload`)

Toda a lógica está em:

    app/services/amazon_client.py
