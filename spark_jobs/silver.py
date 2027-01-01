from pyspark.sql import SparkSession
from pyspark.sql.functions import coalesce, col, from_json, lit, try_to_timestamp

spark = SparkSession.builder.appName("silver").master("local[2]").getOrCreate()
spark.sparkContext.setLogLevel("ERROR")

# the fields we expect in a message
fields = """
    event_id STRING, order_id STRING, event_type STRING, event_time STRING,
    schema_version INT, customer_id INT, restaurant_id INT, area STRING,
    amount INT, promised_time STRING, partner_id INT, reason STRING
"""

bronze_schema = spark.read.parquet("data/lake/bronze").schema
bronze = spark.readStream.schema(bronze_schema).parquet("data/lake/bronze")

# turn the text into columns
data = (bronze
        .withColumn("e", from_json(col("message"), fields))
        .select("message", "ingested_at", "e.*")
        .withColumn("event_time", try_to_timestamp("event_time"))
        .withColumn("promised_time", try_to_timestamp("promised_time")))

# rules for a good message
types = ["placed", "accepted", "ready_for_pickup", "picked_up", "delivered", "cancelled"]
has_basics = (col("event_id").isNotNull() & col("order_id").isNotNull()
              & col("event_time").isNotNull() & col("event_type").isin(types))
has_order_details = ((col("event_type") != "placed")
                     | (col("customer_id").isNotNull()
                        & col("restaurant_id").isNotNull()
                        & (col("amount") > 0)))
is_good = coalesce(has_basics & has_order_details, lit(False))

good = data.filter(is_good).drop("message")
bad = data.filter(~is_good).select("message", "ingested_at")


def save(df, name):
    return (df.writeStream
            .format("parquet")
            .option("path", "data/lake/" + name)
            .option("checkpointLocation", "data/lake/checkpoints/" + name)
            .trigger(availableNow=True)  # process what is there, then stop
            .start())


queries = [save(good, "silver"), save(bad, "quarantine")]
for q in queries:
    q.awaitTermination()

print("Silver job finished.")