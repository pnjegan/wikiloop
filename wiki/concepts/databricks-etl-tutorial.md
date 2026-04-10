# Databricks ETL Tutorial

A hands-on tutorial for building ETL (extract, transform, and load) pipelines using Apache Spark on the Databricks platform.

## Overview

This tutorial demonstrates the foundational workflow for data orchestration on Databricks using all-purpose compute resources. It covers the complete pipeline from data ingestion through processing to job scheduling.

## Key Components

### Compute Resources

Databricks compute resources execute commands for exploratory data analysis and data engineering. Users can create compute resources through the Databricks UI with minimal configuration, though compute control privileges may be required.

### Auto Loader for Incremental Ingestion

Auto Loader is Databricks' recommended approach for incremental data ingestion. It automatically detects and processes new files as they arrive in cloud object storage, supporting schema inference and evolution.

**Key features:**
- Automatic file detection in cloud storage
- Schema inference via `cloudFiles.schemaLocation`
- Checkpoint management for exactly-once processing
- Metadata enrichment (source file path, processing timestamps)

### Delta Lake Storage

Delta Lake serves as the default storage format for tables in Databricks. It provides ACID transactions and enables the data lakehouse architecture by combining data warehouse reliability with data lake flexibility.

### Structured Streaming Pattern

The tutorial demonstrates a streaming ETL pattern using:
- `readStream` for continuous data ingestion
- `writeStream` with `trigger(availableNow=True)` for micro-batch processing
- Checkpoint locations for fault tolerance
- Table sinks for direct Delta Lake writes

## Workflow Steps

1. **Create compute resource** - Provision execution environment
2. **Create notebook** - Develop transformation logic interactively
3. **Configure Auto Loader** - Set up incremental ingestion to Delta Lake
4. **Process data** - Query and visualize results using DataFrames
5. **Schedule job** - Convert notebook to production pipeline

## Streaming Code Pattern

The tutorial uses a standard pattern for streaming ingestion:

```python
(spark.readStream
  .format("cloudFiles")
  .option("cloudFiles.format", "json")
  .option("cloudFiles.schemaLocation", checkpoint_path)
  .load(file_path)
  .select("*", col("_metadata.file_path").alias("source_file"), 
          current_timestamp().alias("processing_time"))
  .writeStream
  .option("checkpointLocation", checkpoint_path)
  .trigger(availableNow=True)
  .toTable(table_name))
```

This pattern includes:
- Schema location for automatic schema management
- Metadata enrichment for lineage tracking
- Checkpoint for exactly-once semantics
- `availableNow` trigger for micro-batch execution

## Job Scheduling

Notebooks can be converted to production jobs through the Databricks Jobs UI. Jobs support:
- Manual or scheduled triggers
- Compute resource selection
- Run history and monitoring
- Task orchestration for complex workflows

## Alternative Approaches

While this tutorial uses notebooks with all-purpose compute, Databricks also offers:
- **Serverless compute** - Instant-start compute without cluster management
- **Lakeflow Spark Declarative Pipelines** - Reduced complexity for production ETL with declarative syntax and built-in quality controls

## Use Cases

- Incremental data ingestion from cloud storage
- Real-time data processing with micro-batches
- ETL pipeline development and testing
- Data lakehouse architecture implementation
- Production data pipeline deployment

## Related Technologies

- Apache Spark for distributed processing
- Delta Lake for reliable storage
- Auto Loader for cloud file ingestion
- Databricks Jobs for orchestration
- Databricks notebooks for development