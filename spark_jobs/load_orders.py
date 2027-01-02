import os
from dotenv import load_dotenv
from pyspark.sql import SparkSession

load_dotenv()

builder = (SparkSession.builder.appName("load_orders").master("local[2]")
           .config("spark.driver.memory", "1g")
           .config("spark.sql.session.timeZone", "UTC"))

jar = os.getenv("JDBC_JAR")  # set only inside Airflow
if jar:
    builder = builder.config("spark.jars", jar)
else:
    builder = builder.config("spark.jars.packages", "org.postgresql:postgresql:42.7.7")

spark = builder.getOrCreate()
spark.sparkContext.setLogLevel("ERROR")

orders = spark.read.parquet(os.getenv("PROJECT_DIR") + "/data/lake/silver")
host = os.getenv("POSTGRES_HOST", "localhost")
url = "jdbc:postgresql://" + host + ":" + os.getenv("POSTGRES_PORT") + "/warehouse"

(orders.write.format("jdbc")
 .option("url", url)
 .option("dbtable", "staging.order_events")
 .option("user", os.getenv("POSTGRES_USER"))
 .option("password", os.getenv("POSTGRES_PASSWORD"))
 .option("driver", "org.postgresql.Driver")
 .option("truncate", "true")
 .mode("overwrite")
 .save())

print("Order messages loaded:", orders.count())