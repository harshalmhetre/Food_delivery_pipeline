from pyspark.sql import SparkSession

spark = SparkSession.builder.master("local[1]").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")

good = spark.read.parquet("data/lake/silver")
bad = spark.read.parquet("data/lake/quarantine")

print("Good messages:", good.count())
print("Bad messages:", bad.count())

good.select("order_id", "event_type", "event_time").show(5, truncate=False)
bad.select("message").show(truncate=False)

spark.stop()