# Lakeflow Spark Declarative Pipelines

Lakeflow Spark Declarative Pipelines is a Databricks framework for building ETL pipelines using Python decorators and PySpark. It provides a declarative approach to defining data transformations with built-in data quality expectations.

## Core Concepts

### Declarative Table Definition

The framework uses Python decorators to define data pipeline components:

```python
from pyspark import pipelines as dp

@dp.table(comment="Description of the table")
def table_name():
    return spark.readStream...
```

### Pipeline Components

**Tables** (`@dp.table`): Define streaming or batch data sources. These are typically used for ingestion layers where data enters the pipeline.

**Materialized Views** (`@dp.materialized_view`): Define transformed datasets that are persisted. These enable efficient querying of transformed data without recomputing on every read.

### Data Quality Expectations

The framework supports declarative data quality rules using `@dp.expect`:

```python
@dp.expect("valid_artist_name", "artist_name IS NOT NULL")
@dp.expect("valid_duration", "duration > 0")
def songs_prepared():
    return spark.read.table("songs_raw")
```

Expectations define constraints that data must meet. They can be used for:
- Validation (logging violations)
- Filtering (dropping invalid records)
- Failing pipelines on constraint violations

## Example Pipeline Structure

### Bronze Layer (Raw Ingestion)

```python
@dp.table(comment="Raw data ingestion")
def songs_raw():
    return (spark.readStream
        .format("cloudFiles")
        .schema(schema)
        .option("cloudFiles.format", "csv")
        .load(file_path))
```

This layer ingests raw data using Auto Loader (`cloudFiles`) with schema enforcement.

### Silver Layer (Cleaned Data)

```python
@dp.materialized_view(comment="Cleaned data")
@dp.expect("valid_artist_name", "artist_name IS NOT NULL")
def songs_prepared():
    return (spark.read.table("songs_raw")
        .withColumnRenamed("title", "song_title")
        .select(columns))
```

This layer applies transformations and data quality checks.

### Gold Layer (Aggregations)

```python
@dp.materialized_view(comment="Aggregated metrics")
def top_artists_by_year():
    return (spark.read.table("songs_prepared")
        .groupBy("artist_name", "year")
        .count()
        .sort(desc("count")))
```

This layer creates business-ready aggregations and metrics.

## Key Features

### Auto Loader Integration

The framework integrates with Databricks Auto Loader for incremental data ingestion:

```python
.format("cloudFiles")
.option("cloudFiles.format", "csv")
```

Auto Loader automatically processes new files as they arrive in cloud storage.

### Schema Enforcement

Explicit schema definition ensures data quality at ingestion:

```python
schema = StructType([
    StructField("artist_id", StringType(), True),
    StructField("duration", DoubleType(), True)
])
```

### Streaming and Batch Support

The same decorators work for both streaming (`readStream`) and batch (`read`) operations, enabling unified pipeline definitions.

## Pipeline Dependencies

Tables reference each other using `spark.read.table()` or `spark.readStream.table()`, creating an implicit dependency graph. The framework automatically determines execution order based on these references.

## Comparison to Delta Live Tables

Lakeflow Spark Declarative Pipelines is the successor to Delta Live Tables (DLT), offering:
- More explicit Python integration
- Simplified decorator syntax
- Direct PySpark API compatibility
- Similar declarative data quality features

## Use Cases

- **ETL Pipelines**: Transform raw data through bronze/silver/gold layers
- **Data Quality Monitoring**: Enforce constraints and track data quality metrics
- **Incremental Processing**: Handle streaming data with Auto Loader
- **Feature Engineering**: Prepare data for machine learning workflows
- **Data Aggregation**: Create business metrics and summary tables