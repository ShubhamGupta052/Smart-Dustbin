# 🗑️ Smart Dustbin Monitor

An IoT-based smart dustbin system that monitors the **dustbin fill level and smoke/fire conditions in real time** using an ESP32. The collected data is uploaded to **Firebase Realtime Database** and displayed on a web-based dashboard.

## 📸 Project Preview

### 🗑️ Actual Project

> **Add your actual project image here**

<!-- Replace `images/smart-dustbin.jpg` with your image path -->

![Smart Dustbin Monitor](images/smart-dustbin.png)

### 🔌 Circuit & Connections

> **Add your circuit/connection diagram here**

<!-- Replace `images/circuit-diagram.png` with your connection diagram -->

![Circuit and Connections](images/circuit-diagram.png)

---

## 🚀 Features

* 📏 **Ultrasonic fill-level monitoring**
* 📊 Real-time fill percentage calculation
* 🔒 Automatically locks the dustbin when it reaches the configured fill level
* 🔥 Smoke detection for fire/smoke alerts
* 🚨 Buzzer alert when smoke exceeds the threshold
* 💡 LED indicators for different fill levels
* 🌐 Wi-Fi connectivity using ESP32
* ☁️ Firebase Realtime Database integration
* 🖥️ Web dashboard for remote monitoring

## 🛠️ Technologies & Components

### Hardware

* ESP32
* HC-SR04 Ultrasonic Sensor
* Servo Motor
* Smoke Sensor
* Buzzer
* LEDs
* Jumper Wires
* Power Supply

### Software

* MicroPython
* Firebase Realtime Database
* HTML
* CSS
* JavaScript

## 📁 Project Structure

```text
Smart-Dustbin-Monitor/
│
├── ESP32/
│   ├── boot.py
│   └── main.py
│
├── Web/
│   ├── index.html
│   ├── style.css
│   └── script.js
│
├── images/
│   ├── smart-dustbin.jpg
│   └── circuit-diagram.png
│
└── README.md
```

## ⚙️ How It Works

The ultrasonic sensor measures the distance between the sensor and the garbage inside the bin. The ESP32 converts this distance into a fill percentage.

```text
Greater distance → Less garbage → Lower fill percentage
Smaller distance → More garbage → Higher fill percentage
```

When the fill level reaches the configured limit, the servo motor locks the dustbin.

The smoke sensor continuously monitors for abnormal smoke levels. If the measured value exceeds the configured threshold, the buzzer is activated.

The ESP32 sends the collected data to Firebase, where it can be accessed by the web dashboard.

```text
              ┌─────────────────┐
              │      ESP32       │
              └────────┬────────┘
                       │
          ┌────────────┼────────────┐
          │            │            │
          ▼            ▼            ▼
     Ultrasonic     Smoke Sensor   Control
       Sensor                      Devices
          │            │        Servo/LED/Buzzer
          └────────────┼────────────┘
                       │
                       ▼
                Calculate Fill %
                       │
                       ▼
                   Firebase
                       │
                       ▼
                Web Dashboard
```

## 📡 Firebase Data

The ESP32 sends information similar to:

```json
{
  "distance": 18.5,
  "status": "Open",
  "smokeValue": 1250,
  "buzzer": "Off",
  "fillPercent": 66.0
}
```

The web dashboard reads this information from Firebase and displays the current condition of the dustbin.

## 🔌 Pin Configuration

| Component       | ESP32 Pin |
| --------------- | --------: |
| Ultrasonic TRIG |    GPIO 5 |
| Ultrasonic ECHO |   GPIO 18 |
| Servo Motor     |   GPIO 13 |
| Smoke Sensor    |   GPIO 34 |
| Buzzer          |   GPIO 27 |
| LED 1           |    GPIO 2 |
| LED 2           |    GPIO 4 |
| LED 3           |   GPIO 19 |
| LED 4           |   GPIO 21 |
| LED 5           |   GPIO 26 |

## 📊 Fill-Level Logic

| Fill Level | System Behaviour |
| ---------- | ---------------- |
| 0–20%      | Low fill         |
| 20–40%     | Normal           |
| 40–60%     | Medium           |
| 60–80%     | High             |
| 80–90%     | Very high        |
| ≥90%       | Dustbin locked   |

## 🔥 Smoke Detection

The smoke sensor value is compared against a predefined threshold.

```text
Smoke value > threshold
        ↓
    Buzzer ON
        ↓
 Firebase updated
        ↓
Dashboard displays alert
```

## 🌐 Web Dashboard

The web interface provides a visual representation of the dustbin's current condition.

It displays:

* Current fill percentage
* Distance measured by the ultrasonic sensor
* Dustbin status
* Smoke sensor value
* Buzzer status
* Last updated information

## ▶️ Setup

### 1. Configure ESP32

Install MicroPython on the ESP32 and upload:

```text
ESP32/
├── boot.py
└── main.py
```

### 2. Configure Wi-Fi

Update the Wi-Fi credentials in `main.py`:

```python
WIFI_SSID = "YOUR_WIFI_NAME"
WIFI_PASSWORD = "YOUR_WIFI_PASSWORD"
```

### 3. Configure Firebase

Create a Firebase Realtime Database and update the Firebase URL in `main.py`.

### 4. Configure the Web Dashboard

Open the files inside the `Web` directory and configure the Firebase connection in `script.js`.

### 5. Run the System

```text
ESP32
  ↓
Connects to Wi-Fi
  ↓
Reads sensors
  ↓
Calculates dustbin status
  ↓
Controls servo / LEDs / buzzer
  ↓
Uploads data to Firebase
  ↓
Web dashboard displays the data
```

## ⚠️ Security Note

Do **not** upload real Wi-Fi credentials, passwords, API keys, or private Firebase configuration to a public GitHub repository.

Use placeholders such as:

```python
WIFI_SSID = "YOUR_WIFI_NAME"
WIFI_PASSWORD = "YOUR_WIFI_PASSWORD"
```

For production deployment, Firebase authentication and appropriate database security rules should be used.

## 🔮 Future Improvements

* 📱 Mobile application for remote monitoring
* 📧 Email/SMS notifications
* 🔋 Solar-powered operation
* 🔌 Battery-level monitoring
* 📍 Multiple dustbin/device support
* 📈 Historical fill-level graphs
* 🔐 Firebase authentication and secure database rules
* 📡 MQTT-based communication
* 🧠 Predictive waste-level monitoring

## 👨‍💻 Project

**Smart Dustbin Monitor**

An IoT project based on **ESP32, MicroPython, Firebase, and Web Technologies**.

---

⭐ If you found this project useful, consider giving the repository a star!
