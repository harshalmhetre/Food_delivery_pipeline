import os
import random
import psycopg
from faker import Faker
from dotenv import load_dotenv

load_dotenv()  # read settings from .env
fake = Faker("en_IN")  # Indian style fake data

areas = ["Baner", "Kothrud", "Hinjewadi", "Wakad", "Viman Nagar"]
cuisines = ["Indian", "Chinese", "Italian", "South Indian"]

conn = psycopg.connect(
    host="localhost",
    port=os.getenv("POSTGRES_PORT"),
    user=os.getenv("POSTGRES_USER"),
    password=os.getenv("POSTGRES_PASSWORD"),
    dbname="app_source",
)
cur = conn.cursor()

# stop if data is already there
cur.execute("SELECT COUNT(*) FROM restaurants")
if cur.fetchone()[0] > 0:
    print("Data already added. Nothing to do.")
else:
    for i in range(50):
        cur.execute(
            "INSERT INTO restaurants (name, area, cuisine, commission_rate, rating_tier) "
            "VALUES (%s, %s, %s, %s, %s)",
            (fake.company(), random.choice(areas), random.choice(cuisines),
             random.choice([15, 18, 20]), random.choice(["Gold", "Silver"])),
        )

    for i in range(500):
        cur.execute(
            "INSERT INTO customers (name, phone, address, area, membership_type) "
            "VALUES (%s, %s, %s, %s, %s)",
            (fake.name(), fake.phone_number(), fake.street_address(),
             random.choice(areas), random.choice(["Regular", "Premium"])),
        )

    conn.commit()  # save the changes
    print("Added 50 restaurants and 500 customers.")

conn.close()