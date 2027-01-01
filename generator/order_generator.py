import json
import os
import random
import time
import uuid
from datetime import datetime, timedelta, timezone

import psycopg
from confluent_kafka import Producer
from dotenv import load_dotenv

load_dotenv()

# read customers and restaurants once
conn = psycopg.connect(
    host="localhost",
    port=os.getenv("POSTGRES_PORT"),
    user=os.getenv("POSTGRES_USER"),
    password=os.getenv("POSTGRES_PASSWORD"),
    dbname="app_source",
)
cur = conn.cursor()
cur.execute("SELECT customer_id, area FROM customers")
customers = cur.fetchall()
cur.execute("SELECT restaurant_id FROM restaurants")
restaurants = cur.fetchall()
conn.close()

producer = Producer({"bootstrap.servers": "localhost:9092"})
next_stage = {
    "placed": "accepted",
    "accepted": "ready_for_pickup",
    "ready_for_pickup": "picked_up",
    "picked_up": "delivered",
}
active_orders = {}  # order_id -> current stage


def send(order_id, stage, extra={}):
    event = {
        "event_id": str(uuid.uuid4()),
        "order_id": order_id,
        "event_type": stage,
        "event_time": datetime.now(timezone.utc).isoformat(),
        "schema_version": 1,
    }
    event.update(extra)  # add the extra details
    producer.produce("order_events", key=order_id, value=json.dumps(event))
    producer.flush()
    print(order_id[:8], stage)


print("Generator started. Press Ctrl+C to stop.")

try:
    while True:
        # keep 5 orders running
        if len(active_orders) < 5:
            order_id = str(uuid.uuid4())
            customer_id, area = random.choice(customers)
            # short promise time, so some orders are late in our demo
            promised = datetime.now(timezone.utc) + timedelta(seconds=20)
            send(order_id, "placed", {
                "customer_id": customer_id,
                "restaurant_id": random.choice(restaurants)[0],
                "area": area,
                "amount": random.randint(150, 900),
                "promised_time": promised.isoformat(),
            })
            active_orders[order_id] = "placed"

        # move one random order forward
        order_id = random.choice(list(active_orders))
        stage = active_orders[order_id]

        # small chance of cancelling, only before pickup
        if stage != "picked_up" and random.random() < 0.05:
            send(order_id, "cancelled", {"reason": "customer changed mind"})
            del active_orders[order_id]
        else:
            new_stage = next_stage[stage]
            extra = {}
            if new_stage == "picked_up":
                extra["partner_id"] = random.randint(1, 300)
            send(order_id, new_stage, extra)

            if new_stage == "delivered":
                del active_orders[order_id]
            else:
                active_orders[order_id] = new_stage

        time.sleep(1)
except KeyboardInterrupt:
    print("Generator stopped.")