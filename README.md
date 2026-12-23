# E2WD 2.0 — Early Battery Overheating Detection in Two-Wheeler EVs

An ESP32-based electric scooter diagnostic simulator combining physics-based battery/vehicle models, rule-based rider behavior analysis, steady-state payload estimation and a live Python instrument cluster.

**Academic project • Embedded systems • EV diagnostics • Physics-based simulation**

![System architecture](images/working.webp)

## Overview

The project investigates early indicators of battery thermal stress in a two-wheeler EV. Three potentiometers represent throttle, rider load and ambient temperature. An ESP32 simulates the behavior of a TVS iQube-inspired 3.5 kWh drivetrain, calculates electrical and thermal parameters, and evaluates operating patterns. A desktop application receives simulated telemetry and displays the diagnosis.

The system is a demonstration platform, not a production battery management system (BMS). It does not monitor an actual vehicle or battery pack.

## Architecture

```mermaid
flowchart TD
  A["Potentiometers: throttle, load, ambient temperature"] --> B["ESP32 simulation: vehicle dynamics, 2RC ECM, thermal model"]
  B --> C["BSAD: 600 samples / 60 s, 14 features"]
  B --> D["Payload: 3000 ticks / 5 min, steady-state medians"]
  C --> E["Combined diagnostic report"]
  D --> E
  B --> F["USB serial text telemetry: 115200 baud"]
  E --> F
  F --> G["Python Tkinter dashboard"]
```

## Implemented features

- Physics-based 14S14P battery equivalent circuit with SoC-dependent lookup tables and two RC polarization branches.
- Vehicle dynamics, throttle filtering, simulated regenerative braking, current limits and thermal derating.
- Battery Stress & Adaptive Diagnosis (BSAD): rule-based scores for **AA** (Aggressive Acceleration) and **SHS** (Sustained High Speed).
- Payload estimation from current and velocity during steady-state driving, without using the simulated rider load directly in the estimator.
- Thermal advisory/warning based on dominant behavior and five-minute battery temperature rise.
- Live instrument cluster showing speed, throttle, current, load input, battery/ambient temperature, C-rate and SoC; diagnosis bars, estimated payload and alert banners.
- Standalone dashboard demo mode with synthetic telemetry.

## Key parameters

| Parameter | Firmware configuration |
|---|---|
| Simulated battery | 14S14P; 52 V nominal, 58.8 V full; 67.3 Ah |
| Nominal energy | Approximately 3.5 kWh (52 V × 67.3 Ah) |
| Simulation tick | 100 ms nominal (10 Hz) |
| Current limits | Eco 45 A; Power 125 A (mode fixed to Power in the supplied loop) |
| Speed limits | 45 km/h Eco, 78 km/h Power/pillion |
| Throttle input | GPIO 34, 0–100% |
| Rider load input | GPIO 35, 40–150 kg |
| Ambient input | GPIO 32, 30–50 °C |
| BSAD window | 600 ticks (60 seconds nominal) |
| Combined diagnosis | Five BSAD windows / 3000 ticks (5 minutes nominal), conditional on report readiness |
| Payload overload threshold | >120 kg estimated |
| Communication | Human-readable text over USB serial, 115200 baud |

## Repository structure

| Path | Purpose |
|---|---|
| [firmware/esp32_003/esp32_003.ino](firmware/esp32_003/esp32_003.ino) | Original Arduino ESP32 simulator and diagnostic engine |
| [dashboard/ev_dashboard.py](dashboard/ev_dashboard.py) | Original Python dashboard and serial reader |
| [requirements.txt](requirements.txt) | Python dependency |
| [docs/technical-notes.md](docs/technical-notes.md) | Algorithms, formulae, implementation details and limitations |
| [docs/run-guide.md](docs/run-guide.md) | Hardware wiring, flashing, desktop setup and troubleshooting |
| [docs/original/TVS_iQube_EV_Diagnostic_System.pdf](docs/original/TVS_iQube_EV_Diagnostic_System.pdf) | Supplied project presentation PDF |
| [docs/original/Early_battery_overheating_detection_in_two_wheeler_Ev.pptx](docs/original/Early_battery_overheating_detection_in_two_wheeler_Ev.pptx) | Supplied editable academic presentation |
| [images/](images/) | Original architecture and output screenshots |
| [tests/test_serial_parser.py](tests/test_serial_parser.py) | Added tests of the dashboard's text parser |

## Quick start

### Dashboard without hardware

Install Python 3 with Tkinter available on your desktop. From the repository root:

```sh
python -m pip install -r requirements.txt
python dashboard/ev_dashboard.py
```

Select **Demo Mode** in the connection dialog. The synthetic demo produces live telemetry, not the ESP32's behavior/payload diagnosis reports.

### Run with ESP32

1. Install Arduino IDE and the ESP32 boards package; select your exact ESP32 board.
2. Open `firmware/esp32_003/esp32_003.ino`.
3. Connect three potentiometer wipers to GPIO 34, 35 and 32 on a compatible classic ESP32 board, with outer terminals at 3.3 V and GND. Do not apply a vehicle battery voltage to the pins.
4. Connect the ESP32 by USB and upload the sketch.
5. Close Arduino Serial Monitor, launch the Python dashboard as above, and enter the actual serial port in the manual field (e.g., COM8).
6. Adjust the potentiometers to generate riding scenarios. The first combined diagnostic report requires a nominal five-minute window with nonzero BSAD score.
7. Follow the [complete run guide](docs/run-guide.md) for detailed verification.

## Output examples

### Sustained high-speed thermal advisory

![Dashboard thermal advisory](images/thermal-advisory.png)

### Aggressive acceleration thermal warning

![Dashboard thermal warning](images/thermal-warning.png)

These screenshots document the project demonstration. They do not establish independent prediction accuracy, measured battery aging or real-world thermal safety.

## Testing

```sh
python -m unittest discover -s tests -v
```

The tests exercise parsing of synthetic representative serial telemetry and diagnosis lines and do not require a physical ESP32 or display server (Tkinter must be importable). They do not verify the physical model or firmware on hardware.

## Credits

- Prawin Kumar J
- Varunkumar U H
- Aakash P
- Ragul R

**Supervisor:** Dr. M. Baritha Begum, Department of Electronics and Communication Engineering, Saranathan College of Engineering.

Original project post: [Trace — E2WD 2.0](https://uhvarunkumar.wordpress.com/2026/06/18/hello/).

The supplied original firmware, Python code, architecture and presentation files are retained unchanged. No license has been assigned without the contributors' approval. The original PPTX/PDF contain student roll numbers; before a public GitHub upload, obtain permission or remove/redact those documents.
