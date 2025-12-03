📦 Amazon Distributed Crawler

Sistema distribuído para monitorar produtos da Amazon com Jobs, Tasks e Worker assíncrono.

Este projeto implementa uma arquitetura simples e escalável para coleta de dados de produtos da Amazon.
A ideia é ter um “mini Scrapy Cloud”, onde a API cria jobs de monitoramento e um worker separado processa as tasks e salva snapshots das coletas.

Tudo funciona usando:

FastAPI (API)

SQLite (banco local)

SQLAlchemy Async

Worker assíncrono

httpx (para acessar a página real do produto)

Logs estruturados em JSON

🧱 Funcionalidades

Cadastro de Sites (ex: Amazon BR)

Cadastro de Produtos (ASIN + URL)

Criação de Jobs para monitorar produtos

Criação automática de Tasks pendentes

Worker roda separado e processa task por task

Armazena um snapshot por execução

Rotas para reprocessar jobs e atualizar o produto

Logs estruturados em JSON (pronto para observabilidade)

Estrutura preparada para futura implementação com fila (Redis)

🚀 Fluxo de funcionamento

Cadastre um produto via API.

Crie um job para monitorar esse produto.

O job gera uma task pendente.

Rode o worker (python worker.py).

O worker pega a task, acessa o link do produto e grava um snapshot.

Consulte os snapshots pela API.

Simples e direto.

📁 Estrutura do projeto
amazon_crawler/
├─ app/
│  ├─ main.py
│  ├─ db.py
│  ├─ models.py
│  ├─ schemas.py
│  ├─ core/
│  │   ├─ config.py
│  │   └─ logger.py
│  └─ services/
│      └─ amazon_client.py
├─ worker.py
├─ requirements.txt
└─ .env

🛠️ Como rodar
Instalar dependências
pip install -r requirements.txt

Subir a API
uvicorn app.main:app --reload

Rodar o worker (em outro terminal)
python worker.py

🔗 Rotas principais

Todas documentadas automaticamente em:

http://127.0.0.1:8000/docs

Criar Site

POST /sites

Criar Produto

POST /products

Criar Job para um produto

POST /products/{product_id}/jobs

Reprocessar um job

POST /jobs/{job_id}/reprocess

Listar snapshots de um produto

GET /products/{product_id}/snapshots

🧪 Exemplo rápido de uso

Criar site:

{
  "name": "Amazon BR",
  "base_url": "https://www.amazon.com.br"
}


Criar produto:

{
  "site_id": 1,
  "asin": "B0CHX9RCNM",
  "url": "https://www.amazon.com.br/dp/B0CHX9RCNM",
  "name": "Echo Pop"
}


Criar job:

POST /products/1/jobs

Rodar worker:

python worker.py


Ver snapshot:

GET /products/1/snapshots

⚙️ Como funciona a coleta real

A coleta usa a URL do produto da Amazon:

Faz request com httpx

Captura:

status code

tamanho da página

title da página

Armazena no campo raw_payload

O campo price e rating estão prontos para receber dados reais no futuro.

A lógica fica isolada em:

app/services/amazon_client.py


Basta trocar a implementação para conectar com a API oficial da Amazon.

🎯 Próximos passos (já preparados)

Substituir busca de tasks no DB por fila Redis

Dashboard simples em React

A base está toda pronta para evoluir para uma plataforma distribuída maior.

📜 Licença

Livre para uso e modificação.