"""The bridge between the broker and the table. Runs day and night."""
import time
import paho.mqtt.client as mqtt
from store import connect, save

db = connect()

def on_connect(client, userdata, flags, reason, properties):
    client.subscribe("hives/+/+", qos=1)     # again after every loss

def on_message(client, userdata, message):
    new = save(db, message.topic, message.payload, time.time())
    if new == 0:
        print("ignored:", message.topic, message.payload[:80])

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2,
                     client_id="store", clean_session=False)
client.username_pw_set("store", open("password.txt").read().strip())
client.on_connect = on_connect
client.on_message = on_message
client.connect("127.0.0.1")
client.loop_forever()
