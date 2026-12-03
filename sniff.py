import paho.mqtt.client as m, json, time

sn = "F010N6JTFFS1VD3"
cid = "1_PC_1619"

def on_connect(cli, *a):
    cli.subscribe(f"elegoo/{sn}/#")

def on_message(cli, u, m):
    p" m.payload.decode("utf-8", "ignore")
    if "{\""\ in p or "result" in p:
        if "PING" not in p and "PONG" not in p:
            print("\n[TOPIC]:", m.topic)
            print("[DATA]:", p[:400])

cl = m.Client(client_id=cid, callback_api_version=m.CallbackAPIVersion.VERSION2)
cl.username_pw_set("elegoo", "123456")
cl.on_connect = on_connect
cl.on_message = on_message
cl.connect("10.0.100.82", 1883)
cl.loop_start()
time.sleep(10)
cl.loop_stop()
