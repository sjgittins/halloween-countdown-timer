# SPDX-FileCopyrightText: 2023 Adafruit Industries
# SPDX-License-Identifier: MIT

import os
import wifi
import socketpool
import adafruit_requests

# Get wifi details from settings.toml file
ssid = os.getenv("CIRCUITPY_WIFI_SSID")
password = os.getenv("CIRCUITPY_WIFI_PASSWORD")

print("Matrix Portal S3 WiFi Test")
print("=" * 40)

# Connect to WiFi
print(f"Connecting to {ssid}...")
wifi.radio.connect(ssid, password)

print("Connected!")
print(f"IP Address: {wifi.radio.ipv4_address}")
print(f"Signal Strength: {wifi.radio.ap_info.rssi} dBm")
print()

# Create socket pool and requests session
pool = socketpool.SocketPool(wifi.radio)
requests = adafruit_requests.Session(pool)

# Test fetching a webpage
TEXT_URL = "http://wifitest.adafruit.com/testwifi/index.html"
print(f"Fetching: {TEXT_URL}")
print("-" * 40)

response = requests.get(TEXT_URL)
print(response.text)
print("-" * 40)
response.close()

print()

# Test fetching JSON
JSON_URL = "http://wifitest.adafruit.com/testwifi/sample.json"
print(f"Fetching: {JSON_URL}")
print("-" * 40)

response = requests.get(JSON_URL)
print(response.json())
print("-" * 40)
response.close()

print()
print("WiFi test complete!")
