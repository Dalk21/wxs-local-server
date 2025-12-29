import os
import time
import paho.mqtt.client as mqtt

BROKER_HOST = "localhost"
BROKER_PORT = 8080
PASSWORD = "b63e4baafd92c9e03f888927d8741d59"

PUBLISH_TOPIC = "uploads/123456"
SUBSCRIBE_TOPIC = "wxsxl/123456"

ZIP_TO_SEND = "./test.zip"
RECEIVED_DIR = "./received"

os.makedirs(RECEIVED_DIR, exist_ok=True)

def on_connect(client, userdata, flags, rc):
    print("Connected with result code:", rc)
    client.subscribe(SUBSCRIBE_TOPIC)

def on_message(client, userdata, msg):
    print(f"Message received on topic: {msg.topic}")
    
    # Basic check for zip file signature (PK\x03\x04)
    if msg.payload[:4] == b"PK\x03\x04":
        filename = f"received_{int(time.time())}.zip"
        path = os.path.join(RECEIVED_DIR, filename)
        with open(path, "wb") as f:
            f.write(msg.payload)
        print(f"Saved ZIP file to {path}")
    else:
        print("Received message is not a ZIP file")

def send_zip(client):
    if not os.path.exists(ZIP_TO_SEND):
        print("Zip file not found:", ZIP_TO_SEND)
        return

    with open(ZIP_TO_SEND, "rb") as f:
        data = f.read()

    client.publish(PUBLISH_TOPIC, payload=data, qos=1)
    print(f"Sent {ZIP_TO_SEND} to topic {PUBLISH_TOPIC}")

# Create MQTT client (WebSocket transport)
client = mqtt.Client(transport="websockets")

# Username is optional; password is required per your setup
client.username_pw_set(username="", password=PASSWORD)

client.on_connect = on_connect
client.on_message = on_message

# Connect
client.connect(BROKER_HOST, BROKER_PORT, keepalive=60)

# Start loop
client.loop_start()

# Give time to connect, then send zip
time.sleep(1)
send_zip(client)

try:
    while True:
        time.sleep(1)
except KeyboardInterrupt:
    print("Disconnecting...")
    client.loop_stop()
    client.disconnect()
