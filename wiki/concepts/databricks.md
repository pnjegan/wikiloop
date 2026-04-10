# Databricks

Databricks is a unified, open analytics platform for building, deploying, sharing, and maintaining enterprise-grade data, analytics, and AI solutions at scale. The Databricks Data Intelligence Platform integrates with cloud storage and security, and manages cloud infrastructure automatically.

## Core Architecture

The platform uses generative AI with the data lakehouse to understand data semantics, automatically optimize performance, and manage infrastructure. Natural language processing enables searching and discovering data through conversational queries, while natural language assistance helps with code writing, error troubleshooting, and documentation search.

## Open Source Integration

Databricks is committed to the open source community and manages updates of open source integrations with Databricks Runtime releases. Key open source projects originally created by Databricks employees include:

- **Apache Spark** — distributed data processing engine
- **Delta Lake** — ACID-compliant storage layer
- **MLflow** — machine learning lifecycle management
- **Lakeflow Spark Declarative Pipelines** — simplified ETL framework

## Use Cases

### Data Lakehouse

Combines enterprise data warehouses and data lakes to accelerate, simplify, and unify enterprise data solutions. Provides a single source of truth for data engineers, data scientists, analysts, and production systems, reducing the complexity of maintaining distributed data systems.

### ETL and Data Engineering

Provides backbone for data-centric companies by ensuring data is available, clean, and stored in efficient data models. Combines Apache Spark with Delta Lake and custom tools to provide ETL capabilities through SQL, Python, and Scala. Includes tools for data ingestion like Auto Loader for incrementally loading data from cloud object storage.

### Machine Learning and AI

Expands core platform functionality with tools tailored to data scientists and ML engineers, including MLflow and Databricks Runtime for Machine Learning. Supports integration with Hugging Face Transformers and OpenAI models. Enables customization of large language models (LLMs) on proprietary data using open source tooling like Hugging Face and DeepSpeed.

### Data Warehousing and Analytics

Combines user-friendly UIs with cost-effective compute resources and infinitely scalable storage. Administrators configure SQL warehouses as scalable compute clusters. Users can run queries using the SQL query editor or in notebooks supporting Python, R, Scala, and SQL with embedded visualizations and dashboards.

### Data Governance

Unity Catalog provides unified data governance for the data lakehouse. Cloud administrators configure coarse access control, while Databricks administrators manage team and individual permissions through access control lists (ACLs) using UIs or SQL syntax. Includes Delta Sharing for secure external data sharing.

### DevOps and CI/CD

Provides tools for versioning, automating, scheduling, and deploying code and production resources:
- Jobs for scheduling notebooks, SQL queries, and arbitrary code
- Declarative Automation Bundles for programmatically defining and deploying resources
- Git folders for syncing projects with popular git providers

### Streaming Analytics

Leverages Apache Spark Structured Streaming for working with streaming data and incremental data changes. Structured Streaming integrates with Delta Lake and provides foundations for Lakeflow Spark Declarative Pipelines and Auto Loader.

### Online Transactional Processing

Lakebase is a fully managed Postgres OLTP database integrated with the Databricks Data Intelligence Platform, allowing creation and management of OLTP databases in Databricks-managed storage.

## Key Technologies

- **Databricks Runtime** — managed Spark environment with optimizations
- **Unity Catalog** — unified data governance and metadata management
- **Delta Sharing** — secure data sharing protocol
- **Auto Loader** — incremental data ingestion from cloud storage
- **SQL Warehouses** — scalable compute clusters for SQL workloads
- **Notebooks** — interactive development environment
- **Jobs** — workflow orchestration and scheduling
- **Lakebase** — managed Postgres OLTP database