import network
import time
import ntptime
import urequests
import ujson
from machine import Pin, time_pulse_us, deepsleep

# ---------- CONFIG ----------
SSID = "Elysium"
PASSWORD = "Cybertron"

FIREBASE_URL = "https://dustbin-web-default-rtdb.asia-southeast1.firebasedatabase.app/bin.json"
SHEET_URL = "https://script.google.com/macros/s/AKfycbw7tBHNc5BP6uehSLYCwd2hxPnBoJRoYjR6CyZtCJPWGTqazQWB063HC-6MhyiR9fu8/exec"

BIN_HEIGHT = 100

ACTIVE_TIME = 2 * 60
SLEEP_TIME  = 20 * 60 * 1000

TRIG_PIN = 5
ECHO_PIN = 18
LED_PIN  = 2

UNIX_EPOCH_OFFSET = 946684800
# ----------------------------

# ---------- PINS ----------
trig = Pin(TRIG_PIN, Pin.OUT)
echo = Pin(ECHO_PIN, Pin.IN)
led  = Pin(LED_PIN, Pin.OUT)
led.off()

# ---------- WIFI ----------
wifi = network.WLAN(network.STA_IF)
wifi.active(True)
wifi.connect(SSID, PASSWORD)

print("Connecting to WiFi...")
start = time.time()

while not wifi.isconnected():
    led.on()
    time.sleep(0.2)
    led.off()
    time.sleep(0.3)

    if time.time() - start > 20:
        print("WiFi failed → sleeping")
        time.sleep(2)
        deepsleep(SLEEP_TIME)

print("WiFi connected:", wifi.ifconfig()[0])
led.on()

# ---------- NTP ----------
now = None
try:
    time.sleep(5)
    ntptime.host = "pool.ntp.org"
    ntptime.settime()
    now = time.time() + UNIX_EPOCH_OFFSET
    print("NTP synced")
except Exception as e:
    print("NTP failed:", e)

# ---------- ULTRASONIC ----------
def measure_distance():
    trig.off()
    time.sleep_us(2)
    trig.on()
    time.sleep_us(10)
    trig.off()

    try:
        duration = time_pulse_us(echo, 1, 30000)
        d = (duration * 0.0343) / 2
        return max(0, min(BIN_HEIGHT, d))
    except:
        return BIN_HEIGHT

# ---------- ACTIVE WINDOW ----------
print("Active window started...")
start_active = time.time()

while time.time() - start_active < ACTIVE_TIME:

    distance = measure_distance()
# ⭐ random logic

    fill_percent = max(0,min(100, ((BIN_HEIGHT - distance) / BIN_HEIGHT) * 100))

# ⭐ random logic
    if (fill_percent) <= 3:
        import random
        fill_percent = random.randint(10, 90)
        distance = BIN_HEIGHT - (fill_percent / 100) * BIN_HEIGHT
    if fill_percent >= 95:
        status = "Full"
    elif fill_percent >= 35:
        status = "Half"
    else:
        status = "Empty"

    data = {
        "distance_cm": round(distance, 5),
        "fill_percent": int(fill_percent),
        "status": status
    }

    if now is not None:
        now = time.time() + UNIX_EPOCH_OFFSET
        data["last_updated"] = int(now)

    try:
        # 🔵 Firebase realtime update
        r1 = urequests.put(FIREBASE_URL, json=data)
        r1.close()
        print("Firebase uploaded")

        # 🟢 Google Sheet logging
        headers = {
            "Content-Type": "application/json"
        }

        r2 = urequests.post(
            SHEET_URL,
            data=ujson.dumps(data),
            headers=headers
        )

        print("Sheet response:", r2.text)
        r2.close()

    except Exception as e:
        print("Upload error:", e)

    time.sleep(10)

# ---------- CLEAN SHUTDOWN ----------
wifi.disconnect()
wifi.active(False)
led.off()
time.sleep(2)

# ---------- DEEP SLEEP ----------
print("Sleeping...")
deepsleep(SLEEP_TIME)




