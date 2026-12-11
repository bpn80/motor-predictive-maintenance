# Motor Predictive Maintenance using ESP32 and AI Anomaly Detection

**Summary:** Measure vibration and current from a small low-voltage motor, stream telemetry with ESP32, and train an anomaly detector using normal-operation data.

- **Difficulty:** Intermediate
- **Estimated time:** 8–12 hours
- **Audience:** Undergraduate EEE/ECE learners

## 1. Learning outcomes
- Explain condition monitoring and predictive maintenance.
- Sample vibration and current signals.
- Publish telemetry from ESP32 over MQTT.
- Extract statistical features from sensor windows.
- Train and evaluate an unsupervised anomaly detector.

## 2. Prerequisites
Basic C/C++, Python, ESP32, serial monitor, basic electrical machines and introductory statistics.

## 3. Parts list

| Part | Qty | Purpose | Approx. cost |
|---|---:|---|---:|
| ESP32 DevKit | 1 | Acquisition and Wi-Fi | ₹400–700 |
| Low-voltage DC motor with guarded coupling | 1 | Test motor | ₹150–400 |
| MPU6050 accelerometer module | 1 | Vibration proxy | ₹100–200 |
| Hall current sensor module | 1 | Motor current | ₹100–250 |
| Suitable low-voltage motor driver | 1 | Motor control | ₹100–250 |
| Current-limited DC supply | 1 | Safe motor supply | Varies |
| Wires and mounting base | 1 set | Assembly | ₹100–250 |

Prices are approximate and vary by supplier. A vibration sensor mounted loosely on a desk gives poor repeatability; secure it to the motor housing.

## 4. Theory and concept

Condition monitoring observes changes in machine signals. This project uses a baseline trained on normal operating data. An anomaly score indicates that a new feature vector differs from the learned normal distribution; it does not identify a bearing fault, imbalance, or misalignment by itself.

```mermaid
flowchart LR
  M[Low-voltage motor] --> S[Accelerometer and current sensor]
  S --> E[ESP32]
  E -->|MQTT telemetry| B[Broker]
  B --> L[Python logger]
  L --> F[Window features]
  F --> A[Anomaly detector]
  A --> D[Dashboard / alert]
```

## 5. Wiring and pin table

| Signal | ESP32 pin | Notes |
|---|---|---|
| MPU6050 SDA | GPIO21 | I2C |
| MPU6050 SCL | GPIO22 | I2C |
| MPU6050 VCC | 3V3 | Confirm breakout rating |
| MPU6050 GND | GND | Common sensor ground |
| Current sensor analog out | GPIO34 | ADC1; scale to 0–3.3 V |
| Motor driver control | GPIO25 | Logic input only; driver handles motor current |

**Safety:** Use a small low-voltage motor with a guarded shaft and current-limited supply. Never power a motor from an ESP32 GPIO. Keep hands, hair and loose clothing away from rotating parts. No mains wiring is part of this student project.

## 6. Software setup
- Arduino IDE 2.x or PlatformIO.
- ESP32 board support and `PubSubClient`, `Adafruit MPU6050`, `Adafruit Unified Sensor`.
- Python 3.10+ and `python -m pip install -r software/requirements.txt`.
- Mosquitto MQTT broker or institution-approved broker.

## 7. Practical implementation

1. **Goal:** Read accelerometer values. **Action:** Upload firmware and open Serial Monitor at 115200. **Expected result:** X/Y/Z acceleration values. **Check yourself:** Do values change when the motor is running?
2. **Goal:** Capture baseline data. **Action:** Run motor at a fixed safe condition and log readings. **Expected result:** Timestamped CSV. **Check yourself:** Are mounting and speed consistent?
3. **Goal:** Extract features. **Action:** Run `python software/make_features.py`. **Expected result:** Windowed RMS and standard deviation features. **Check yourself:** Is each window labelled with a time?
4. **Goal:** Train anomaly detector. **Action:** Run `python software/train_anomaly_model.py`. **Expected result:** Saved Isolation Forest model. **Check yourself:** Was training data normal-only?
5. **Goal:** Evaluate. **Action:** Introduce a safe, controlled variation such as a different speed, not a dangerous mechanical fault. **Expected result:** Anomaly scores may change. **Check yourself:** Do not call this a validated fault classifier.

## 8. Firmware

The following starter firmware reads MPU6050 acceleration and a current-sensor ADC channel. Confirm sensor breakout voltage compatibility and calibrate the current sensor.

```cpp
#include <Wire.h>
#include <Adafruit_MPU6050.h>
#include <Adafruit_Sensor.h>
#include <WiFi.h>
#include <PubSubClient.h>

const char* WIFI_SSID = "YOUR_WIFI";
const char* WIFI_PASSWORD = "YOUR_PASSWORD";
const char* MQTT_HOST = "192.168.1.10";
const int MQTT_PORT = 1883;
const char* TOPIC = "lab/motor/telemetry";

constexpr int CURRENT_PIN = 34; // ADC1
constexpr float ADC_REF = 3.3f;
constexpr float ADC_MAX = 4095.0f;
Adafruit_MPU6050 mpu;
WiFiClient wifiClient;
PubSubClient mqtt(wifiClient);

void connectMqtt() {
  while (!mqtt.connected()) {
    if (mqtt.connect("esp32-motor-monitor")) break;
    delay(2000);
  }
}
void setup() {
  Serial.begin(115200);
  Wire.begin(21, 22);
  if (!mpu.begin()) {
    Serial.println("MPU6050 not detected. Check wiring.");
    while (true) delay(1000);
  }
  mpu.setAccelerometerRange(MPU6050_RANGE_4_G);
  WiFi.begin(WIFI_SSID, WIFI_PASSWORD);
  while (WiFi.status() != WL_CONNECTED) delay(500);
  mqtt.setServer(MQTT_HOST, MQTT_PORT);
}
void loop() {
  if (!mqtt.connected()) connectMqtt();
  mqtt.loop();

  sensors_event_t a, g, temp;
  mpu.getEvent(&a, &g, &temp);
  int raw = analogRead(CURRENT_PIN);
  float currentVoltage = raw * ADC_REF / ADC_MAX; // convert only after calibration

  char payload[220];
  snprintf(payload, sizeof(payload),
    "{\"ax\":%.4f,\"ay\":%.4f,\"az\":%.4f,\"current_sensor_v\":%.4f}",
    a.acceleration.x, a.acceleration.y, a.acceleration.z, currentVoltage);
  mqtt.publish(TOPIC, payload);
  Serial.println(payload);
  delay(100);
}
```

## 9. Python AI pipeline

```bash
python -m pip install -r software/requirements.txt
python software/generate_mock_data.py
python software/make_features.py
python software/train_anomaly_model.py
```

The demo creates synthetic feature windows and trains an Isolation Forest. For hardware work, replace the synthetic CSV with measurements captured from a securely mounted sensor. Keep normal training data separate from evaluation data.

## 10. Demo evidence
Add your own screenshots:
- `[IMAGE PLACEHOLDER] ESP32 acceleration serial output`
- `[IMAGE PLACEHOLDER] MQTT telemetry`
- `[IMAGE PLACEHOLDER] Normal baseline feature plot`
- `[IMAGE PLACEHOLDER] Anomaly score output`

## 11. Troubleshooting
- MPU6050 not detected: verify SDA/SCL, address and 3.3 V supply.
- Noisy readings: rigidly mount the sensor and use repeatable sampling.
- Current reading unstable: calibrate offset, sensor range and ADC scaling.
- MQTT disconnects: check broker address and Wi-Fi.
- Model flags everything: inspect scaling, baseline variation and sensor mounting.

## 12. AI methodology
- **Dataset:** normal-operation sensor windows; mock dataset supplied for pipeline practice.
- **Features:** acceleration magnitude RMS, standard deviation, peak-to-peak and current statistics.
- **Model:** Isolation Forest trained on normal samples.
- **Metrics:** anomaly score distribution and, only with labelled test cases, precision/recall/F1.
- **Validation:** separate acquisition sessions and operating conditions; avoid random leakage across overlapping windows.
- **Deployment:** this starter performs inference on a PC. TinyML/edge inference is an extension.
- **Limitations:** no labelled fault dataset is supplied; do not claim fault diagnosis or predictive accuracy.

## 13. Practice exercises
Easy: 1) Change MQTT topic. 2) Plot acceleration. 3) Save sensor samples to CSV.  
Medium: 4) Add RMS per window. 5) Compare normal operation at two speeds. 6) Add a dashboard indicator.  
Challenge: 7) Collect labelled imbalance data safely with a supervised lab protocol. 8) Compare Isolation Forest and One-Class SVM. 9) Profile edge inference memory and latency.

Hints: see `exercises/answer_hints.md`.

## 14. Viva questions
1. What is condition monitoring? — Observing machine variables to assess operating condition.
2. What is vibration? — Mechanical oscillation about an equilibrium position.
3. What does an accelerometer measure? — Acceleration along its axes.
4. Why mount the sensor rigidly? — To improve repeatability and coupling.
5. What is RMS? — Root mean square, a measure of signal magnitude.
6. What is anomaly detection? — Finding observations that differ from learned normal patterns.
7. What is Isolation Forest? — An unsupervised method that isolates unusual samples.
8. Why use normal-only training data? — To model baseline operation without requiring fault labels.
9. Does an anomaly prove a fault? — No; it can also reflect speed, load, mounting or sensor changes.
10. Why use a motor driver? — GPIO pins cannot supply motor current.

## 15. Extensions, references and license
Extensions: add FFT features, collect labelled fault data under supervision, compare TinyML models, add dashboard alerts. Consult ESP32, MPU6050 and current sensor datasheets. MIT License. Author: `bpn80`.
