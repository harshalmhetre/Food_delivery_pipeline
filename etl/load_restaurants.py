import os
import psycopg
from dotenv import load_dotenv

load_dotenv()


def connect(db):
    return psycopg.connect(host=os.getenv("POSTGRES_HOST", "localhost"), port=os.getenv("POSTGRES_PORT"),
                           user=os.getenv("POSTGRES_USER"),
                           password=os.getenv("POSTGRES_PASSWORD"), dbname=db)


# read from the app database
with connect("app_source") as source:
    rows = source.execute(
        "SELECT restaurant_id, name, area, cuisine, commission_rate, "
        "rating_tier, created_at, updated_at FROM restaurants").fetchall()

# copy into the warehouse and apply history
with connect("warehouse") as wh:
    wh.execute("TRUNCATE staging.restaurants")  # empty the temporary table
    wh.cursor().executemany(
        "INSERT INTO staging.restaurants VALUES (%s,%s,%s,%s,%s,%s,%s,%s)", rows)
    wh.execute(open("sql/04_scd2_restaurant.sql").read())

print("Restaurants loaded:", len(rows))