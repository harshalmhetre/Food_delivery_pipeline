import os
import pyspark
from dotenv import load_dotenv
from pyspark.sql import SparkSession

load_dotenv()

spark = (SparkSession.builder.appName("load_orders").master("local[2]")
         .config("spark.jars.packages", "org.postgresql:postgresql:42.7.7")
         .config("spark.sql.session.timeZone", "UTC")
         .getOrCreate())
spark.sparkContext.setLogLevel("ERROR")

orders = spark.read.parquet("data/lake/silver")

(orders.write.format("jdbc")
 .option("url", "jdbc:postgresql://localhost:" + os.getenv("POSTGRES_PORT") + "/warehouse")
 .option("dbtable", "staging.order_events")
 .option("user", os.getenv("POSTGRES_USER"))
 .option("password", os.getenv("POSTGRES_PASSWORD"))
 .option("driver", "org.postgresql.Driver")
 .option("truncate", "true")
 .mode("overwrite")
 .save())

print("Order messages loaded:", orders.count())