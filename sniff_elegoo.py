import paho.mqtt.client as mqtt
import time, json

def on_connect(client, userdata, flags, rc, properties=None):
    client.subscribe("elegoo/F010N6JTFZS1VD3/api_status")

def on_message(client, userdata, msg):
    try:
        data = json.loads(msg.payload.decode("utf-8", "ignore"))
        res = data.get("result", {})
        print("Keys:", list(res.keys()), "Payload:", res)
    except Exception as e:
        print("Parse error:", e)

client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2 if hasattr(mqtt, "CallbackAPIVersion") else "sniff_script")
client.username_pw_set("elegoo", "123456")
client.on_connect = on_connect
client.on_message = on_message
client.connect("10.0.100.82", 1883, 10)
client.loop_start()
time.sleep(15)
client.loop_stop()
