import os
import psycopg
from dotenv import load_dotenv

load_dotenv()

with psycopg.connect(host=os.getenv("POSTGRES_HOST", "localhost"),
                     port=os.getenv("POSTGRES_PORT"),
                     user=os.getenv("POSTGRES_USER"),
                     password=os.getenv("POSTGRES_PASSWORD"),
                     dbname="warehouse") as conn:
    conn.execute(open("sql/07_fact_order.sql").read())

print("Order report built.")