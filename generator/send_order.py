import json
import os
import random
import uuid
from datetime import datetime, timedelta, timezone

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

# make the order message
now = datetime.now(timezone.utc)

order = {
    "event_id": str(uuid.uuid4()),      # unique id of this message
    "order_id": str(uuid.uuid4()),      # id of the order
    "event_type": "placed",
    "event_time": now.isoformat(),
    "schema_version": 1,                # version of this message format
    "customer_id": customer_id,
    "restaurant_id": restaurant_id,
    "area": area,
    "amount": random.randint(150, 900),
    "promised_time": (now + timedelta(minutes=40)).isoformat(),
}

# send it to Kafka
producer = Producer({"bootstrap.servers": "localhost:9092"})
producer.produce("order_events", key=order["order_id"], value=json.dumps(order))
producer.flush()  # wait until the message is sent

print("Order sent:", order)