import os
import psycopg
from dotenv import load_dotenv

load_dotenv()


def connect(db):
    return psycopg.connect(host=os.getenv("POSTGRES_HOST", "localhost"), port=os.getenv("POSTGRES_PORT"),
                           user=os.getenv("POSTGRES_USER"),
                           password=os.getenv("POSTGRES_PASSWORD"), dbname=db)


with connect("app_source") as source:
    rows = source.execute(
        "SELECT customer_id, name, phone, address, area, membership_type, "
        "created_at, updated_at FROM customers").fetchall()

with connect("warehouse") as wh:
    wh.execute("TRUNCATE staging.customers")
    wh.cursor().executemany(
        "INSERT INTO staging.customers VALUES (%s,%s,%s,%s,%s,%s,%s,%s)", rows)
    wh.execute(open("sql/06_scd2_customer.sql").read())

print("Customers loaded:", len(rows))