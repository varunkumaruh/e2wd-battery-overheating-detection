# Running E2WD 2.0

## 1. Hardware requirements

- ESP32 development board supporting GPIO 34, 35 and 32 as ADC pins (the sketch targets the classic ESP32 pin numbering).
- Three potentiometers, breadboard and jumper leads.
- USB data cable and computer with Arduino IDE and Python/Tkinter.

This is a low-voltage simulation setup. No traction battery, motor controller or high-voltage connection is needed.

| Potentiometer | Wiper | Low end | High end | Simulated variable |
|---|---|---|---|---|
| Throttle | GPIO 34 | GND | 3.3 V | 0–100% |
| Load | GPIO 35 | GND | 3.3 V | 40–150 kg |
| Ambient | GPIO 32 | GND | 3.3 V | 30–50 °C |

Confirm pin labels for your exact board. ADC reading is mapped linearly from 0–4095; real ADC nonlinearity/calibration is not corrected in the sketch.

## 2. Firmware

Open the Arduino sketch in its matching folder, install the ESP32 Arduino core, choose the matching board and USB port, compile and upload. The code uses Arduino, math and string headers only. The supplied source calls `analogSetAttenuation(ADC_11db)`; if your installed ESP32 core rejects that identifier, consult that core's ADC API and select a compatible core or adapt the constant. The original code has not been changed.

Open Serial Monitor at 115200 baud to check lines containing Throttle, Rider Load, Ambient Temp, Current, Bat Temp, C-Rate, Speed, Power, SoC and Regen Active. Close Serial Monitor before using the dashboard, since the USB serial port can only be held by one program at a time.

## 3. Desktop dashboard

From the extracted repository root on Windows:
```powershell
py -m venv .venv
.venv\Scripts\python.exe -m pip install -r requirements.txt
.venv\Scripts\python.exe dashboard\ev_dashboard.py
```

On Linux/macOS:
```sh
python3 -m venv .venv
.venv/bin/python -m pip install -r requirements.txt
.venv/bin/python dashboard/ev_dashboard.py
```

If Tkinter is missing, install it for your Python distribution (on Ubuntu, commonly `python3-tk`). A graphical desktop session is required. Connect using the correct serial port typed into the manual field: the default COM8 takes precedence over the dropdown when the manual field is nonempty. On Linux the port can be /dev/ttyUSB0 or /dev/ttyACM0; on macOS use the actual detected /dev/cu.* device. Choose Demo Mode to display synthetic telemetry without the board.

## 4. Demo procedure

| Scenario | Inputs | What to observe |
|---|---|---|
| Startup | Low throttle, mid load and ambient | SOC initially 100%, speed near zero |
| Ramp | Increase throttle gradually | Speed, positive current and battery temperature model response |
| AA | Repeated rapid throttle changes | Current transients and AA rule-score tendency |
| SHS | Sustain high throttle with sufficient speed | SHS rule-score tendency, thermal trend |
| Payload | Vary load and hold steady speed | Estimated mass when the estimator has adequate valid samples |
| Regen | Release throttle after consuming some SOC while moving | Negative current when regen eligibility conditions hold |
| Thermal | Sustain stress with higher ambient input | Simulated heating; advisory/warning only if the relevant pattern and rise conditions are satisfied |

These are suggested test scenarios, not guaranteed measured outcomes. AA and SHS scores require a positive thermal rise gate; five-minute reports can be absent when total scores are zero. No actual vehicle is involved. The supplied PC demo generates only synthetic telemetry and does not demonstrate the embedded BSAD algorithm.

## 5. Troubleshooting

- No serial data: confirm correct port, cable, baud rate and board upload; close other serial applications.
- No diagnosis: allow 3000 simulation ticks after boot; confirm heating and nonzero rule scores. Some windows intentionally have no report.
- Payload unchanged: check whether steady-state sample criteria are met; the supplied estimator can retain a previous result when samples are inadequate.
- Overload flag unexpected: see the estimator assumptions and known mass bias in technical notes.
- Empty or disappearing diagnosis: the original GUI resets displayed diagnosis after a timeout/alert dismissal.
- GUI does not start: check Python, Tkinter, graphical session, and pyserial installation. Use `python -m tkinter` to check Tk availability.
