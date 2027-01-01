import json
import os
import random
import uuid
from datetime import datetime, timedelta, timezone
import time

import psycopg
from confluent_kafka import Producer
from dotenv import load_dotenv

load_dotenv()

# pick one random customer and restaurant from the database
conn = psycopg.connect(
    host="localhost",
    port=os.getenv("POSTGRES_PORT"),
    user=os.getenv("POSTGRES_USER"),
    password=os.getenv("POSTGRES_PASSWORD"),
    dbname="app_source",
)
cur = conn.cursor()

cur.execute("SELECT customer_id, area FROM customers ORDER BY random() LIMIT 1")
customer_id, area = cur.fetchone()

cur.execute("SELECT restaurant_id FROM restaurants ORDER BY random() LIMIT 1")
restaurant_id = cur.fetchone()[0]
conn.close()

# make the order and send every stage
producer = Producer({"bootstrap.servers": "localhost:9092"})
order_id = str(uuid.uuid4())  # same for all stages

stages = ["placed", "accepted", "ready_for_pickup", "picked_up", "delivered"]

for stage in stages:
    now = datetime.now(timezone.utc)

    event = {
        "event_id": str(uuid.uuid4()),  # new for every message
        "order_id": order_id,
        "event_type": stage,
        "event_time": now.isoformat(),
        "schema_version": 1,
    }

    # order details are needed only when the order is placed
    if stage == "placed":
        event["customer_id"] = customer_id
        event["restaurant_id"] = restaurant_id
        event["area"] = area
        event["amount"] = random.randint(150, 900)
        event["promised_time"] = (now + timedelta(minutes=40)).isoformat()

    # a delivery partner joins at pickup
    if stage == "picked_up":
        event["partner_id"] = random.randint(1, 300)

    producer.produce("order_events", key=order_id, value=json.dumps(event))
    producer.flush()
    print("Sent:", stage)
    time.sleep(2)  # wait 2 seconds before the next stage

print("Order finished:", order_id)