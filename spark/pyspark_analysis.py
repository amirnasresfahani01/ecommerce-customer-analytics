from pyspark.sql import SparkSession
from pyspark.sql.functions import col, sum as spark_sum

spark = SparkSession.builder \
    .appName("EcommerceCustomerAnalytics") \
    .getOrCreate()

df = spark.read.csv(
    "data/raw/online_retail.csv",
    header=True,
    inferSchema=True
)

df = df.filter(
    (col("Quantity") > 0) &
    (col("UnitPrice") > 0) &
    (col("CustomerID").isNotNull())
)

df = df.withColumn(
    "Revenue",
    col("Quantity") * col("UnitPrice")
)

country_revenue = df.groupBy("Country") \
    .agg(spark_sum("Revenue").alias("TotalRevenue")) \
    .orderBy(col("TotalRevenue").desc())

country_revenue.show(10)

country_revenue.coalesce(1).write.csv(
    "spark/output_country_revenue",
    header=True,
    mode="overwrite"
)

spark.stop()
