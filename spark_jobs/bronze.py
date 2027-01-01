import pyspark
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, current_timestamp

# extra package that lets Spark talk to Kafka
kafka_package = "org.apache.spark:spark-sql-kafka-0-10_2.13:" + pyspark.__version__

spark = (SparkSession.builder
         .appName("bronze")
         .master("local[2]")
         .config("spark.jars.packages", kafka_package)
         .getOrCreate())
spark.sparkContext.setLogLevel("WARN")  # show fewer messages

# read from Kafka
orders = (spark.readStream
          .format("kafka")
          .option("kafka.bootstrap.servers", "localhost:9092")
          .option("subscribe", "order_events")
          .option("startingOffsets", "earliest")  # read old messages too
          .load())

# keep the message as it is, and note when we got it
raw = orders.select(
    col("value").cast("string").alias("message"),
    col("partition"),
    col("offset"),
    current_timestamp().alias("ingested_at"),
)

# save to files every 10 seconds
query = (raw.writeStream
         .format("parquet")
         .option("path", "data/lake/bronze")
         .option("checkpointLocation", "data/lake/checkpoints/bronze")
         .trigger(processingTime="10 seconds")
         .start())

print("Bronze job running. Press Ctrl+C to stop.")
query.awaitTermination()