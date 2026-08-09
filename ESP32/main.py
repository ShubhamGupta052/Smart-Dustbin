# ===== Safe Smart Dustbin — ESP32 (Firebase Realtime Version) =====
# Works with open Firebase rules and no auth key

import network
import urequests
import time
import gc
from machine import Pin, PWM, ADC

# ----- Wi-Fi Configuration -----
WIFI_SSID = "OnePlus"
WIFI_PASSWORD = "12345678"

# ----- Firebase URL (NO AUTH TOKEN NEEDED) -----
FIREBASE_URL = "https://smart-dustbin-71083-default-rtdb.asia-southeast1.firebasedatabase.app/bin.json"

# ----- Pin Setup -----
TRIG = Pin(5, Pin.OUT)
ECHO = Pin(18, Pin.IN)
SERVO = PWM(Pin(13), freq=50)
SMOKE_ADC = ADC(Pin(34))
SMOKE_ADC.atten(ADC.ATTN_11DB)
SMOKE_ADC.width(ADC.WIDTH_12BIT)
BUZZER = Pin(27, Pin.OUT)

# LED indicators (optional)
LED_PINS = [Pin(p, Pin.OUT) for p in (2, 4, 19, 21, 26)]
for led in LED_PINS:
    led.off()
BUZZER.off()

# ----- Constants -----
BIN_MAX_DIST = 35
LOCK_FILL_LEVEL = 90
SMOKE_THRESHOLD = 3500
FIREBASE_SEND_INTERVAL = 2
LOOP_SLEEP = 1.5

# ----- Connect Wi-Fi -----
def connect_wifi(timeout=15):
    wlan = network.WLAN(network.STA_IF)
    wlan.active(True)
    if wlan.isconnected():
        print("✅ Wi-Fi connected:", wlan.ifconfig())
        return True

    print("🔄 Connecting to Wi-Fi...")
    wlan.connect(WIFI_SSID, WIFI_PASSWORD)
    start = time.time()

    while not wlan.isconnected():
        if time.time() - start > timeout:
            print("❌ Wi-Fi connection failed!")
            return False
        time.sleep(0.5)

    print("✅ Wi-Fi connected:", wlan.ifconfig())
    return True


# ----- Measure Distance -----
def measure_distance():
    try:
        TRIG.value(0)
        time.sleep_us(5)
        TRIG.value(1)
        time.sleep_us(10)
        TRIG.value(0)

        t0 = time.ticks_us()
        while not ECHO.value():
            if time.ticks_diff(time.ticks_us(), t0) > 30000:
                return None
        start = time.ticks_us()
        while ECHO.value():
            if time.ticks_diff(time.ticks_us(), start) > 30000:
                return None

        dur = time.ticks_diff(time.ticks_us(), start)
        distance = (dur * 0.0343) / 2
        return distance
    except Exception:
        return None


# ----- Servo Control -----
def set_servo(angle):
    angle = max(0, min(180, angle))
    pulse_us = 500 + (angle / 180.0) * 2000
    try:
        SERVO.duty(int((pulse_us / 20000.0) * 1023))
    except:
        SERVO.duty_u16(int((pulse_us / 20000.0) * 65535))


# ----- Smoke Reading -----
def read_smoke():
    try:
        return SMOKE_ADC.read()
    except:
        return 0


# ----- Fill Level Calculation -----
def calculate_fill_percent(distance):
    if distance is None:
        return 0.0
    if distance <= 10.0:
        return 100.0
    if distance >= 35.0:
        return 0.0
    return 100.0 - ((distance - 10.0) / (35.0 - 10.0)) * 100.0


# ----- LED Update -----
def update_leds(fill_percent):
    thresholds = [20, 40, 60, 80, 100]
    for i, th in enumerate(thresholds):
        LED_PINS[i].value(1 if fill_percent >= th else 0)


# ----- Firebase Update -----
_last_fb = 0
def send_to_firebase(distance, status, smoke, buzzer_state, fill_percent):
    global _last_fb
    now = time.time()

    payload = {
        "distance": distance,
        "status": status,
        "smokeValue": smoke,
        "buzzer": buzzer_state,
        "fillPercent": fill_percent
    }

    if not network.WLAN(network.STA_IF).isconnected():
        print("⚠️ Wi-Fi lost, reconnecting...")
        connect_wifi()
        return

    try:
        gc.collect()
        res = urequests.patch(FIREBASE_URL, json=payload, headers={"Content-Type": "application/json"})
        print("✅ Firebase:", res.status_code, res.text)
        res.close()
        _last_fb = now
    except Exception as e:
        print("❌ Firebase Error:", e)
    finally:
        gc.collect()


# ----- MAIN PROGRAM -----
print("🚀 Starting Smart Dustbin...")
connect_wifi()

locked = False

try:
    while True:
        dist = measure_distance()
        if dist is None:
            dist = BIN_MAX_DIST

        fill_percent = calculate_fill_percent(dist)
        smoke = read_smoke()
        update_leds(fill_percent)

        # Lock Logic
        if fill_percent >= LOCK_FILL_LEVEL:
            set_servo(0)
            locked = True
            status = "Locked (Full)"
        else:
            set_servo(90)
            locked = False
            status = "Open"

        # Smoke + Buzzer Logic
        if smoke > SMOKE_THRESHOLD:
            BUZZER.on()
            buzzer_state = "On"
        else:
            BUZZER.off()
            buzzer_state = "Off"

        # Firebase Send
        send_to_firebase(round(dist, 2), status, smoke, buzzer_state, round(fill_percent, 1))

        print(f"📏 {dist:.1f} cm | 🧾 Fill: {fill_percent:.1f}% | 🔥 Smoke: {smoke} | 🚨 {status}")
        time.sleep(LOOP_SLEEP)

except KeyboardInterrupt:
    print("🛑 Stopped manually.")
finally:
    SERVO.deinit()
    BUZZER.off()
    for led in LED_PINS:
        led.off()
    print("✅ Clean shutdown.")

