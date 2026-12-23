# Smart Parking

Access control for a parking lot, combining RFID badges, license plate recognition and smoke detection. A car enters only if its badge is active and its plate matches a vehicle registered to the same user.

2CS end-of-year project at ESI-SBA, built by a team of 4.

![Full prototype](./screenshots/full-setup.jpg)

## Features

- **Two-factor entry:** the RFID badge and the license plate must both match.
- **RFID exit:** the exit barrier stays closed if the server does not answer.
- **Smoke detection:** an MQ-2 sensor opens the exit barrier, sounds a buzzer and triggers an email alert to active users.
- **Admin dashboard:** management of users, vehicles and RFID tags, live access log, alert history and manual barrier opening.

## Architecture

![System architecture](./screenshots/architecture-diagram.png)

**Entry:** the Raspberry Pi reads the badge, waits for the car, takes a photo and sends both to the server. The server reads the plate, checks it against the database and returns the decision.

**Exit:** the Arduino reads the badge and asks the server through the bridge. If there is no answer within 5 seconds, the barrier stays closed.

| Entry prototype | Exit prototype |
|---|---|
| ![Entry prototype](./screenshots/entry-prototype.jpg) | ![Exit prototype](./screenshots/exit-prototype.jpg) |

## License plate recognition

Recognition runs on the PC in two stages, so that text is read only inside the detected plate:

1. **Detection:** YOLOv12 (ONNX, confidence threshold 0.5) locates and crops the plate.
2. **Reading:** EasyOCR reads the cropped region on the CPU.
3. **Post-processing:** a scoring heuristic handles multi-line plates, and IoU-based deduplication removes overlapping detections.
4. **Validation:** the normalized plate is checked against the user's registered vehicles.

The model is loaded once and kept in memory. The first request takes 40 to 60 s, later requests 3 to 8 s.

![Detection example](./screenshots/ocr-detection-test.jpg)
![Tests on several plate formats](./screenshots/ocr-formats-test.jpg)

## Test results

Functional tests on the prototype:

| Scenario | Outcome |
|---|---|
| Active user with a registered plate | Access granted |
| Active user with a plate not linked to them | Refused |
| Inactive user | Refused |
| Unknown badge | Refused |
| Exit with an active badge | Barrier opens |
| Clear plate, normal lighting | Read and matched |
| Slightly angled plate | Matched after text normalization |
| Plate with reflections | Partially read |
| Dense smoke | Barrier opens, buzzer sounds, email and dashboard alert |

These are scenario tests, not a measurement of recognition accuracy on a dataset.

## Dashboard

Screenshots of the application running with fictional sample data.

![Dashboard](./screenshots/dashboard-main.png)
![Access log](./screenshots/dashboard-access-log.png)
![Alerts](./screenshots/dashboard-alerts.png)
![Users](./screenshots/dashboard-users.png)

<img src="./screenshots/fire-alert-email.png" alt="Alert email" width="360">

## Hardware

Raspberry Pi 4, Pi Camera v2, Arduino Uno, RC522 RFID reader, HC-SR04 distance sensor, SG90 / MG996R servo, 16x2 I2C LCD, MQ-2 gas sensor, buzzer and LED.

## Software

Python, Flask, Flask-Login, MongoDB (PyMongo), YOLOv12 (ONNX), EasyOCR, OpenCV, Arduino C++, SMTP.

## Repository structure

```text
backend/     Flask application (routes, templates) and plate recognition (ocr/)
iot/         Raspberry Pi entry code, Arduino exit firmware, serial bridge
database/    MongoDB collections
docs/        Remote plate recognition guide
screenshots/ Images used in this README
```

## Setup

You need Python and a running MongoDB server.

**1. Server**

```bash
cd backend
pip install -r requirements.txt -r requirements-ocr-pc.txt
cp .env.example .env    # set SECRET_KEY, MONGO_URI and ADMIN_PASSWORD (required to sign in)
python run.py
```

**2. Exit system**

Upload `iot/arduino/system_sortie.cpp` with the Arduino IDE. Set `SERIAL_PORT`, `EMAIL_SENDER` and `EMAIL_PASSWORD` in `backend/.env`, then start it from the `backend` folder in a second terminal:

```bash
python ../iot/serial_handler.py
```

**3. Entry system (on the Raspberry Pi)**

Set the server address in `rpi_config.json`, then:

```bash
cd iot/raspberry/entry_remote
sudo apt install -y python3-picamera2
pip install -r requirements-rpi.txt
python rpi_entry_system.py
```

## Limitations

This is a prototype, not ready for real deployment:

- The device API routes have no authentication and use plain HTTP.
- The admin password is compared in plain text.
- The plate detector was trained on European plates and may be less accurate on Algerian ones.
- Plate recognition was tested on a few cases, without a measured accuracy.
- The system handles one car at a time at each barrier.

## Future work

- API keys, HTTPS and password hashing
- A detector trained on Algerian and Maghreb plates
- ESP32 in place of the Arduino and serial bridge
- Mobile application for users to see their access history
- Containerized deployment for several cameras

## Team

Fadla Rekia, Esma Bouhouche, Amro Dennai, Lilya Bensaha

Supervised by Mr. Abdellatif Rahmoun, ESI-SBA.