"""Compare Spark aggregates with the Python pipeline over the same sales facts."""
from pyspark.sql import SparkSession, functions as F
from pyspark.sql.types import LongType, StringType, StructField, StructType

from retail_pipeline import FACT_FIELDS


def verify(facts_path, local_countries, local_customers):
    spark = (SparkSession.builder.master("local[2]").appName("RetailPipelineParity")
             .config("spark.ui.enabled", "false").config("spark.sql.shuffle.partitions", "4")
             .config("spark.sql.ansi.enabled", "true").getOrCreate())
    try:
        schema = StructType([StructField(name, StringType(), False) for name in FACT_FIELDS[:-1]]
                            + [StructField(FACT_FIELDS[-1], LongType(), False)])
        facts = spark.read.csv(facts_path.resolve().as_uri(), header=True, schema=schema,
                               mode="FAILFAST", enforceSchema=False, multiLine=True,
                               quote='"', escape='"').cache()
        countries = {row["country"]: row["revenue"] for row in facts.groupBy("country")
                     .agg(F.sum("revenue_mills").alias("revenue")).collect()}
        customers = {row["customer_id"]: (row["last_date"], row["frequency"], row["revenue"])
                     for row in facts.groupBy("customer_id").agg(
                         F.max("invoice_date").alias("last_date"),
                         F.countDistinct("invoice").alias("frequency"),
                         F.sum("revenue_mills").alias("revenue"),
                     ).collect()}
        if countries != local_countries or customers != local_customers:
            raise ValueError("Spark and Python aggregates differ")
    finally:
        spark.stop()
