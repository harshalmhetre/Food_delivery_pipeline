from pyspark.sql import SparkSession

spark = SparkSession.builder.master("local[1]").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")

data = spark.read.parquet("data/lake/bronze")

print("Total messages saved:", data.count())
data.select("message", "partition", "offset").show(5, truncate=80)

spark.stop()