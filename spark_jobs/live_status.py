import os
import psycopg
import pyspark
from dotenv import load_dotenv
from pyspark.sql import SparkSession
from pyspark.sql.functions import col, from_json

load_dotenv()

spark = (SparkSession.builder.appName("live_status").master("local[2]")
         .config("spark.jars.packages",
                 "org.apache.spark:spark-sql-kafka-0-10_2.13:" + pyspark.__version__)
         .getOrCreate())
spark.sparkContext.setLogLevel("ERROR")

stage_numbers = {"placed": 1, "accepted": 2, "ready_for_pickup": 3,
                 "picked_up": 4, "delivered": 5, "cancelled": 6}

# update only if the new stage is further ahead
upsert = """
INSERT INTO ops.order_current_status AS t (order_id, status, stage_no, area, updated_at)
VALUES (%s, %s, %s, %s, %s)
ON CONFLICT (order_id) DO UPDATE SET
    status     = CASE WHEN EXCLUDED.stage_no > t.stage_no THEN EXCLUDED.status ELSE t.status END,
    stage_no   = GREATEST(t.stage_no, EXCLUDED.stage_no),
    area       = COALESCE(t.area, EXCLUDED.area),
    updated_at = GREATEST(t.updated_at, EXCLUDED.updated_at)
"""


def save_to_postgres(batch, batch_id):
    rows = batch.collect()  # fine here because our data is small
    with psycopg.connect(host="localhost", port=os.getenv("POSTGRES_PORT"),
                         user=os.getenv("POSTGRES_USER"),
                         password=os.getenv("POSTGRES_PASSWORD"),
                         dbname="warehouse") as conn:
        for r in rows:
            if r.order_id and r.event_type in stage_numbers:
                conn.execute(upsert, (r.order_id, r.event_type,
                                      stage_numbers[r.event_type], r.area, r.event_time))
    print("Batch", batch_id, "- messages read:", len(rows))


fields = "order_id STRING, event_type STRING, area STRING, event_time STRING"

orders = (spark.readStream.format("kafka")
          .option("kafka.bootstrap.servers", "localhost:9092")
          .option("subscribe", "order_events")
          .option("startingOffsets", "earliest")
          .load()
          .select(from_json(col("value").cast("string"), fields).alias("e"))
          .select("e.*"))

query = (orders.writeStream
         .foreachBatch(save_to_postgres)
         .option("checkpointLocation", "data/lake/checkpoints/live_status")
         .trigger(processingTime="5 seconds")
         .start())

query.awaitTermination()