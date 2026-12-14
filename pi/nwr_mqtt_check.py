#!/usr/bin/env python3
"""Check the configured MQTT login and data path without publishing an alert."""

from __future__ import annotations

import sys
import threading
import uuid

import paho.mqtt.client as mqtt
from dotenv import dotenv_values


def check(config_path: str) -> bool:
    config = dotenv_values(config_path)
    host = (config.get("MQTT_HOST") or "").strip()
    password = config.get("MQTT_PASS") or ""
    user = config.get("MQTT_USER") or ""
    root = (config.get("MQTT_TOPIC_ROOT") or "nwr").strip().strip("/")
    try:
        port = int(config.get("MQTT_PORT") or "1883")
    except ValueError:
        print("  FAIL MQTT_PORT must be a number")
        return False
    if not host or not (1 <= port <= 65535):
        print("  FAIL Set a valid MQTT_HOST and MQTT_PORT")
        return False
    if password == "change-me":
        print("  FAIL Replace the example MQTT password")
        return False
    if not root or any(part in root for part in ("+", "#", "//")):
        print("  FAIL MQTT_TOPIC_ROOT must be a plain topic path")
        return False

    token = uuid.uuid4().hex
    topic = f"{root}/_nwr_check/{token}"
    received = threading.Event()
    subscribed = threading.Event()
    connected = threading.Event()
    failed = threading.Event()
    client = mqtt.Client(mqtt.CallbackAPIVersion.VERSION2, client_id=f"nwr-check-{token[:16]}")
    if user:
        client.username_pw_set(user, password)

    def on_connect(client, _userdata, _flags, reason_code, _properties):
        if reason_code.is_failure:
            failed.set()
            return
        connected.set()
        client.subscribe(topic, qos=1)

    def on_subscribe(client, _userdata, _mid, reason_codes, _properties):
        if not reason_codes or any(code.is_failure for code in reason_codes):
            failed.set()
            return
        subscribed.set()
        client.publish(topic, token, qos=1, retain=False)

    def on_message(_client, _userdata, message):
        if message.topic == topic and message.payload == token.encode():
            received.set()

    client.on_connect = on_connect
    client.on_subscribe = on_subscribe
    client.on_message = on_message
    try:
        if (config.get("MQTT_TLS") or "false").lower() in ("1", "true", "yes", "on"):
            client.tls_set(ca_certs=config.get("MQTT_CA_CERT") or None)
        client.connect(host, port, keepalive=10)
        client.loop_start()
        received.wait(timeout=8)
        if received.is_set():
            return True
        if failed.is_set():
            print("  FAIL Broker rejected login or topic access")
        elif not connected.is_set():
            print("  FAIL Broker did not accept the connection")
        elif not subscribed.is_set():
            print("  FAIL Broker did not allow test-topic subscription")
        else:
            print("  FAIL Test message was not received from the broker")
        return False
    except (OSError, ValueError, mqtt.MQTTException):
        print("  FAIL Could not connect to the configured MQTT broker")
        return False
    finally:
        client.loop_stop()
        client.disconnect()


if __name__ == "__main__":
    sys.exit(0 if check(sys.argv[1]) else 1)
