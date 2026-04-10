---
source: https://docs.databricks.com/getting-started/etl-quick-start
ingested_at: 2026-04-10T10:00:56.844242+00:00
file_type: url
word_count: 853
compiled: true
compiled_at: 2026-04-10T10:03:25.418840+00:00
---

# Tutorial: Build an ETL pipeline with Apache Spark on the Databricks platform | Databricks on AWS

Tutorial: Build an ETL pipeline with Apache Spark on the Databricks platform
============================================================================

This tutorial shows you how to develop and deploy your first ETL (extract, transform, and load) pipeline for data orchestration with Apache Spark. Although this tutorial uses Databricks all-purpose compute, you can also use serverless compute if it's enabled for your workspace.

You can also use Lakeflow Spark Declarative Pipelines to build ETL pipelines. Databricks Lakeflow Spark Declarative Pipelines reduces the complexity of building, deploying, and maintaining production ETL pipelines. See [Tutorial: Build an ETL pipeline with Lakeflow Spark Declarative Pipelines](/aws/en/getting-started/data-pipeline-get-started).

By the end of this article, you will know how to:

1. [Launch a Databricks all-purpose compute resource](#cluster).
2. [Create a Databricks notebook](#notebook).
3. [Configure incremental data ingestion to Delta Lake with Auto Loader](#auto-loader).
4. [Process and interact with data](#process).
5. [Schedule a notebook as a Databricks job](#schedule).

This tutorial uses interactive notebooks to complete common ETL tasks in Python or Scala.

You can also use the [Databricks Terraform provider](/aws/en/dev-tools/terraform/) to create this article's resources. See [Create clusters, notebooks, and jobs with Terraform](/aws/en/dev-tools/terraform/cluster-notebook-job).

Requirements[â](#requirements "Direct link to Requirements")
--------------------------------------------------------------

If you do not have compute control privileges, you can still complete most of the steps below as long as you have [access to a compute resource](/aws/en/compute/use-compute#permissions).

Step 1: Create a compute resource[â](#step-1-create-a-compute-resource "Direct link to step-1-create-a-compute-resource")
---------------------------------------------------------------------------------------------------------------------------

To do exploratory data analysis and data engineering, create a compute resource to execute commands.

1. Click  **Compute** in the sidebar.
2. On the Compute page, click **Create compute**.
3. Specify a unique name for the compute resource, leave the remaining values in their default state, and click **Create compute**.

To learn more about Databricks compute, see [Compute](/aws/en/compute/).

Step 2: Create a Databricks notebook[â](#step-2-create-a-databricks-notebook "Direct link to step-2-create-a-databricks-notebook")
------------------------------------------------------------------------------------------------------------------------------------

To create a notebook in your workspace, click  **New** in the sidebar, and then click **Notebook**. A blank notebook opens in the workspace.

To learn more about creating and managing notebooks, see [Manage notebooks](/aws/en/notebooks/notebooks-manage).

Step 3: Configure Auto Loader to ingest data to Delta Lake[â](#step-3-configure-auto-loader-to-ingest-data-to-delta-lake "Direct link to step-3-configure-auto-loader-to-ingest-data-to-delta-lake")
------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------------

Databricks recommends using [Auto Loader](/aws/en/ingestion/cloud-object-storage/auto-loader/) for incremental data ingestion. Auto Loader automatically detects and processes new files as they arrive in cloud object storage.

Databricks recommends storing data with [Delta Lake](/aws/en/delta/). Delta Lake is an open source storage layer that provides ACID transactions and enables the data lakehouse. Delta Lake is the default format for tables created in Databricks.

To configure Auto Loader to ingest data to a Delta Lake table, copy and paste the following code into the empty cell in your notebook:

Python

```
from pyspark.sql.functions import col, current_timestamp  
  
  
file_path = "/databricks-datasets/structured-streaming/events"  
username = spark.sql("SELECT regexp_replace(session_user(), '[^a-zA-Z0-9]', '_')").first()[0]  
table_name = f"{username}_etl_quickstart"  
checkpoint_path = f"/tmp/{username}/_checkpoint/etl_quickstart"  
  
  
spark.sql(f"DROP TABLE IF EXISTS {table_name}")  
dbutils.fs.rm(checkpoint_path, True)  
  
  
(spark.readStream  
  .format("cloudFiles")  
  .option("cloudFiles.format", "json")  
  .option("cloudFiles.schemaLocation", checkpoint_path)  
  .load(file_path)  
  .select("*", col("_metadata.file_path").alias("source_file"), current_timestamp().alias("processing_time"))  
  .writeStream  
  .option("checkpointLocation", checkpoint_path)  
  .trigger(availableNow=True)  
  .toTable(table_name))
```

Scala

```
import org.apache.spark.sql.functions.current_timestamp  
import org.apache.spark.sql.streaming.Trigger  
import spark.implicits._  
  
  
val file_path = "/databricks-datasets/structured-streaming/events"  
val username = spark.sql("SELECT regexp_replace(session_user(), '[^a-zA-Z0-9]', '_')").first.get(0)  
val table_name = s"${username}_etl_quickstart"  
val checkpoint_path = s"/tmp/${username}/_checkpoint"  
  
  
spark.sql(s"DROP TABLE IF EXISTS ${table_name}")  
dbutils.fs.rm(checkpoint_path, true)  
  
  
spark.readStream  
  .format("cloudFiles")  
  .option("cloudFiles.format", "json")  
  .option("cloudFiles.schemaLocation", checkpoint_path)  
  .load(file_path)  
  .select($"*", $"_metadata.file_path".as("source_file"), current_timestamp.as("processing_time"))  
  .writeStream  
  .option("checkpointLocation", checkpoint_path)  
  .trigger(Trigger.AvailableNow)  
  .toTable(table_name)
```

The variables defined in this code should allow you to safely execute it without risk of conflicting with existing workspace assets or other users. Restricted network or storage permissions will raise errors when executing this code; contact your workspace administrator to troubleshoot these restrictions.

To learn more about Auto Loader, see [What is Auto Loader?](/aws/en/ingestion/cloud-object-storage/auto-loader/).

Step 4: Process and interact with data[â](#step-4-process-and-interact-with-data "Direct link to step-4-process-and-interact-with-data")
------------------------------------------------------------------------------------------------------------------------------------------

Notebooks execute logic cell-by-cell. To execute the logic in your cell:

1. To run the cell you completed in the previous step, select the cell and press **SHIFT+ENTER**.
2. To query the table you've just created, copy and paste the following code into an empty cell, then press **SHIFT+ENTER** to run the cell.

   Python

   ```
   df = spark.read.table(table_name)
   ```

   Scala

   ```
   val df = spark.read.table(table_name)
   ```
3. To preview the data in your DataFrame, copy and paste the following code into an empty cell, then press **SHIFT+ENTER** to run the cell.

To learn more about interactive options for visualizing data, see [Visualizations in Databricks notebooks and SQL editor](/aws/en/visualizations/).

Step 5: Schedule a job[â](#step-5-schedule-a-job "Direct link to step-5-schedule-a-job")
------------------------------------------------------------------------------------------

You can run Databricks notebooks as production scripts by adding them as a task in a Databricks job. In this step, you will create a new job that you can trigger manually.

To schedule your notebook as a task:

1. Click **Schedule** on the right side of the header bar.
2. Enter a unique name for the **Job name**.
3. Click **Manual**.
4. In the **Compute** drop-down, select the compute resource you created in step 1.
5. Click **Create**.
6. In the window that appears, click **Run now**.
7. To see the job run results, click the  icon next to the **Last run** timestamp.

For more information on jobs, see [What are jobs?](/aws/en/jobs/#jobs).

Additional integrations[â](#additional-integrations "Direct link to Additional integrations")
-----------------------------------------------------------------------------------------------

Learn more about integrations and tools for data engineering with Databricks: