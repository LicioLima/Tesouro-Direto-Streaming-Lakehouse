# 🏛️ Pipeline de Engenharia de Dados — Tesouro Direto (Arquitetura Medalhão)

![Docker](https://img.shields.io/badge/Docker-2496ED?logo=docker&logoColor=white)
![Apache Kafka](https://img.shields.io/badge/Apache%20Kafka-231F20?logo=apachekafka&logoColor=white)
![Apache Spark](https://img.shields.io/badge/Apache%20Spark-E25A1C?logo=apachespark&logoColor=white)
![PostgreSQL](https://img.shields.io/badge/PostgreSQL-4169E1?logo=postgresql&logoColor=white)
![Amazon S3](https://img.shields.io/badge/Amazon%20S3-569A31?logo=amazons3&logoColor=white)
![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)

> Pipeline ETL completo, de ponta a ponta, que ingere os dados públicos do Tesouro Direto e os refina em três camadas (**Bronze → Silver → Gold**), integrando PostgreSQL, Apache Kafka, Kafka Connect, Amazon S3 e Apache Spark — toda a infraestrutura orquestrada com Docker.

---

## 📑 Índice
- [Sobre o projeto](#-sobre-o-projeto)
- [Arquitetura](#-arquitetura)
- [Stack de tecnologias](#-stack-de-tecnologias)
- [Estrutura do repositório](#-estrutura-do-repositório)
- [Como executar](#-como-executar)
- [As camadas do pipeline](#-as-camadas-do-pipeline)
- [Resultados e entregáveis](#-resultados-e-entregáveis)
- [Boas práticas e segurança](#-boas-práticas-e-segurança)
- [Aprendizados](#-aprendizados)
- [Autor](#-autor)

---

## 🎯 Sobre o projeto

**O problema.** Dados públicos costumam chegar "crus" — um CSV bruto, sem tratamento, difícil de analisar diretamente. Como transformar esse dado bruto em informação confiável e pronta para consumo analítico, usando uma arquitetura escalável e próxima da que empresas usam de verdade?

**A solução.** Um pipeline de dados que aplica a **arquitetura medalhão**: o dado é ingerido cru (Bronze), depois limpo e padronizado (Silver) e, por fim, agregado em métricas de negócio (Gold). A ingestão é feita via streaming com Kafka; o armazenamento em um data lake no Amazon S3; e o processamento distribuído com Apache Spark. Toda a infraestrutura local sobe com Docker.

**O resultado.** Um lago de dados com as três camadas populadas no S3, métricas analíticas prontas para BI e um pipeline reproduzível que demonstra, na prática, os fundamentos da Engenharia de Dados moderna.

---

## 🏗️ Arquitetura

```mermaid
flowchart LR
    A[Tesouro Direto<br/>CSV] --> B[(PostgreSQL<br/>fonte)]
    B --> C{{Kafka<br/>tópicos}}
    C --> D[Amazon S3<br/>Bronze · JSON]
    D --> E[Apache Spark]
    E --> F[Amazon S3<br/>Silver · Parquet]
    E --> G[Amazon S3<br/>Gold · Parquet]

    B -. Kafka Connect source .-> C
    C -. Kafka Connect sink .-> D
```

<!-- 💡 GIF/IMAGEM: substitua o placeholder abaixo por um gif dos containers subindo (docker-compose up) -->
<p align="center">
  <img src="assets/img/00-arquitetura.gif" alt="Containers subindo via docker-compose" width="700"/>
</p>

**Princípio-chave: separação entre armazenamento e processamento.** O S3 apenas guarda os arquivos; todo o tratamento acontece no Spark, que lê do lake, processa e devolve os resultados ao lake. Isso permite escalar storage e compute de forma independente.

---

## 🧰 Stack de tecnologias

| Camada | Tecnologia | Propósito |
|---|---|---|
| Orquestração | **Docker / docker-compose** | Sobe cada serviço em containers isolados |
| Fonte | **PostgreSQL** | Banco de origem com os dados brutos |
| Ingestão | **Python / pandas** | Carga inicial do CSV no Postgres |
| Streaming | **Apache Kafka + Zookeeper** | Transporte dos dados em tópicos |
| Schemas | **Schema Registry** | Governança do formato das mensagens (Avro) |
| Integração | **Kafka Connect** | Move dados Postgres→Kafka→S3 sem código |
| Data Lake | **Amazon S3** | Armazena as camadas Bronze, Silver e Gold |
| Processamento | **Apache Spark** | Transformações Silver e Gold |
| Conectores S3 | **hadoop-aws + aws-java-sdk-bundle** | Integração do Spark com o S3 |
| Interface | **Jupyter** | Execução do notebook de transformação |

---

## 📂 Estrutura do repositório

```
.
├── connectors/
│   ├── source/          # conectores JDBC (Postgres → Kafka)
│   └── sink/            # conectores S3 (Kafka → S3)
├── custom-kafka-connector-image/
│   └── Dockerfile       # imagem customizada do Kafka Connect
├── postgres/
│   └── docker-compose.yaml
├── spark/
│   └── docker-compose.yaml
├── notebooks/
│   ├── importar.ipynb   # ingestão: CSV → PostgreSQL
│   └── etl-spark.ipynb  # transformações: Bronze → Silver → Gold
├── jars/                # hadoop-aws, aws-java-sdk-bundle
├── docker-compose.yaml  # plataforma Confluent (Kafka)
├── .env_kafka_connect.example
├── .gitignore
└── README.md
```

---

## ▶️ Como executar

### Pré-requisitos
- Docker e docker-compose
- Uma conta AWS (free tier) com um bucket S3 e chaves de acesso IAM

### Passo a passo (resumido)

```bash
# 1. Configurar credenciais AWS (copie o exemplo e preencha com suas chaves)
cp .env_kafka_connect.example .env_kafka_connect

# 2. Buildar a imagem customizada do Kafka Connect
cd custom-kafka-connector-image
docker buildx build . -t connect-custom:1.0.0
cd ..

# 3. Subir o PostgreSQL
cd postgres && docker-compose up -d && cd ..

# 4. Carregar os dados no Postgres (rodar o notebook importar.ipynb)

# 5. Subir a plataforma Confluent (Kafka)
docker-compose up -d

# 6. Criar os tópicos
docker exec -it broker bash
kafka-topics --create --bootstrap-server localhost:9092 --partitions 1 --replication-factor 1 --topic postgres-dadostesouroipca
kafka-topics --create --bootstrap-server localhost:9092 --partitions 1 --replication-factor 1 --topic postgres-dadostesouropre
exit

# 7. Registrar os conectores source e sink
cd connectors/source
curl -X POST -H "Content-Type: application/json" --data @connect_jdbc_postgres_ipca.config http://localhost:8083/connectors
curl -X POST -H "Content-Type: application/json" --data @connect_jdbc_postgres_pre.config http://localhost:8083/connectors
cd ../sink
curl -X POST -H "Content-Type: application/json" --data @connect_s3_sink_ipca.config http://localhost:8083/connectors
curl -X POST -H "Content-Type: application/json" --data @connect_s3_sink_pre.config http://localhost:8083/connectors

# 8. Subir o Spark e rodar o notebook etl-spark.ipynb (http://localhost:8888)
cd ../../spark && docker-compose up -d
```

> ⚠️ Ajuste os nomes dos **buckets** nos arquivos `.config` (sink) e no notebook do Spark para os seus. No Git Bash (Windows), use `winpty docker exec -it broker bash`.

---

## 🥉🥈🥇 As camadas do pipeline

### Bronze — ingestão bruta
Dados carregados no PostgreSQL e transportados via Kafka até o S3, em JSON cru e particionado.

<!-- IMAGEM: tabelas no Postgres (DBeaver) -->
<p align="center"><img src="assets/img/01-postgres.png" alt="Tabelas no PostgreSQL" width="700"/></p>

<!-- IMAGEM: arquivos JSON crus no S3 (partition=0) -->
<p align="center"><img src="assets/img/02-s3-bronze.png" alt="Dados crus no S3" width="700"/></p>

### Silver — limpeza e padronização
O Spark remove duplicações, converte timestamps em datas legíveis, trata nulos e padroniza colunas. Salvo em Parquet.

<!-- IMAGEM: código + saída da camada Silver -->
<p align="center"><img src="assets/img/03-silver.png" alt="Camada Silver" width="700"/></p>

### Gold — agregação e métricas
Métricas analíticas por tipo de título (média de preços unitários, contagem de registros), prontas para consumo em BI.

<!-- IMAGEM: código + saída da camada Gold -->
<p align="center"><img src="assets/img/04-gold.png" alt="Camada Gold" width="700"/></p>

---

## ✅ Resultados e entregáveis

| Entregável | Descrição | Evidência |
|---|---|---|
| 1 | Tabelas carregadas no PostgreSQL (IPCA e Prefixados) | `assets/img/01-postgres.png` |
| 2 | Código Spark e consultas (Bronze → Silver → Gold) | `assets/img/03-silver.png`, `04-gold.png` |
| 3 | Dados processados no S3, organizados e particionados | `assets/img/02-s3-bronze.png`, `05-s3-camadas.png` |

<!-- IMAGEM: as 3 camadas no bucket S3 -->
<p align="center"><img src="assets/img/05-s3-camadas.png" alt="Três camadas no S3" width="700"/></p>

---

## 🔒 Boas práticas e segurança

- **Credenciais nunca versionadas.** O arquivo `.env_kafka_connect` (com as chaves AWS) está no `.gitignore`. O repositório traz apenas o `.env_kafka_connect.example` como modelo.
- **Chaves no notebook do Spark** devem ser substituídas por placeholders antes do commit.
- **Rotação de chaves** recomendada sempre que uma credencial for exposta.

---

## 📚 Aprendizados

- Arquitetura medalhão (Bronze/Silver/Gold) na prática.
- Ingestão via streaming com Kafka e Kafka Connect (source e sink) sem escrever código de integração.
- Data lake em object storage (Amazon S3) e o conceito de **separação entre storage e compute**.
- Processamento distribuído com Apache Spark lendo e escrevendo direto no S3.
- Orquestração de múltiplos serviços com Docker.

---

## 👤 Autor

**Lício Lima** — Engenheiro de Dados
<!-- Substitua pelo seu link -->
[LinkedIn](https://www.linkedin.com/in/SEU-PERFIL) · [GitHub](https://github.com/SEU-USUARIO)
