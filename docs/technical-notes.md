# Implementation notes

These notes describe the supplied code; the original presentation is a project-level description. Where wording differs, the firmware is authoritative.

## Simulation

`sim_step()` integrates vehicle, battery and thermal states at nominal Ts = 0.1 s. The outer loop checks elapsed millis rather than running a hardware timer or catching up missed ticks. It always selects Power mode. Throttle filtering (1.5 s time constant), torque slew limit and a brief boost on fast throttle increases emulate response. Vehicle mass includes 118 kg base + input rider mass + 3.5 kg equivalent rotational mass. Aerodynamic drag is 0.5 rho CdAf v², rolling resistance is Crr mg. Motor torque is proportional to pack current (Kt = 1.18 Nm/A); wheel radius is 0.24 m. The speed integrator uses net force divided by mass.

When throttle is released below 2%, regeneration is allowed above 8 km/h and below 97% SOC, otherwise the simulated vehicle coasts. Positive throttle may also command negative torque subject to limits. Negative current denotes regeneration.

## Battery and thermal model

The code uses 14 series × 14 parallel cells and 67.3 Ah pack capacity. An 11-point SOC table provides OCV, R0, R1, R2, C1 and C2 using linear interpolation.

- Cell current = pack current / 14.
- For each polarization branch: dV/dt = -V/(RC) + Icell/C.
- SOC = previous SOC - Icell × Ts / cell capacity in ampere-seconds, clipped to [0,1].
- Vcell = OCV - R0 × Icell - V1 - V2; Vpack = 14 × Vcell.
- Pack power = Vpack × Ipack; C-rate = Ipack / 67.3 Ah.
- Heat generation = Ipack² × Rthermal, with modeled resistance clipped to 0.03–0.06 ohm.
- Cooling = UA × (Tbat - Tamb); UA = 2.2 + 0.15 × speed in km/h.
- Thermal capacity = 18 × 900 = 16200 J/K. Tbat advances by (heat generation - cooling) × Ts / thermal capacity, with a 90°C numerical cap.
- Current is reduced linearly above 45°C to zero at 55°C; explicit cutoff at 60°C. Limp-home current limiting uses pack voltage below 44 V with hysteresis. SOC depletion halts the simulation.

These are model settings, not verified manufacturer specifications or safe operating limits for physical hardware.

## BSAD

`diagnoser_feed()` collects 600 samples into a buffer, processes a non-overlapping 60-second nominal window and resets for the next window. The firmware extracts:

| Feature | Meaning |
|---|---|
| throttle_std | Standard deviation of throttle |
| accel_above3_pct | Fraction of differences above 3 km/h/s, expressed in percent |
| speed_mean | Mean speed |
| speed_above60_pct | Percentage of speed values above 60 km/h |
| throttle_transitions | Adjacent throttle changes above 10 percentage points |
| current_std | Current standard deviation |
| throttle_above80_pct | Percentage of throttle above 80% |
| zero_throttle_frac | Percentage below 5% throttle |
| on_off_score | Product of the high/low throttle fractions, scaled by 100 |
| power_std | Power standard deviation |
| accel_mean_pos | Mean positive derived acceleration (km/h/s) |
| accel_efficiency | accel_above3_pct divided by transitions + 1 |
| peak_current | Maximum sampled pack current |
| temp_rise_per_min | Temperature change divided by nominal window duration in minutes |

`diagnose_window()` returns zero scores if temperature rise is below 0.05°C/min. Otherwise it adds rule points favoring AA (acceleration/current variability and peaks) and SHS (constant throttle, high speed, lower acceleration and stable power). Max possible AA score = 15, SHS = 16. Not every extracted feature is used independently in the score.

After five windows, `generate_bsad_report()` normalizes cumulative AA and SHS points into percentages, chooses AA on a tie and sets the readiness flag if total points are nonzero. The percentages are normalized heuristic scores, not calibrated probabilities or classification accuracy.

## Payload and combined report

`payload_feed()` accepts samples with |acceleration| < 0.05 m/s², speed > 8 m/s and current > 0. At 3000 ticks it evaluates medians of retained steady-state samples. At least 10 samples are required.

- Fmotor = Kt × median current / radius.
- Fdrag = 0.5 × air density × CdAf × median velocity².
- Estimated mass = (Fmotor - Fdrag)/(Crr × g).
- Estimated payload = max(0, estimated mass - 118 kg); percent = payload/120 × 100.
- Overload = payload > 120 kg.

The five-minute temperature rise is the last minus first temperature. When both report readiness flags are true, the serial report includes BSAD scores, dominant pattern, estimated payload and overload, combined result, and:
- SHS and rise >= 0.4°C/5 min: ADVISORY.
- AA and rise >= 0.6°C/5 min: WARNING.
- Otherwise: normal range.

This is trend-based detection, not an independently validated forecast.

## Serial and desktop application

Firmware streams a human-readable telemetry line at approximately 10 Hz (not JSON). The dashboard uses a regex for the ordered fields, a stateful parser for multi-line diagnosis blocks, a background thread, and a thread-safe queue. Tkinter polls the queue every 100 ms, displays values, and shows alert overlays with automatic dismissal. DemoReader bypasses firmware and produces synthetic telemetry.

## Known limitations and future validation

- No ESP32 compilation/flash or board measurements are included in this package's new verification. Original code is retained, not redesigned.
- The vehicle acceleration calculation occurs before temperature/limp-home derating, and SOC/polarization update occurs before limp-home current limiting. This can yield internally inconsistent dynamics and electrical estimates when limiting is active.
- Payload estimation subtracts base mass but not the 3.5 kg rotational-mass term; even ideal flat-road estimates can have bias. Road slope, wind, motor efficiency and calibration are not modeled in the estimator.
- If insufficient steady-state samples exist (or net force is nonpositive), payload readiness is set without clearing the prior result. Zero BSAD scores suppress report readiness; previous diagnostic labels can persist.
- Windows are tick-count based; serial I/O and computation can introduce timing drift. No measured latency benchmark is supplied.
- Thermal alerts use the modeled temperature and normalized heuristic scores, not real pack sensing, independent prediction or a certified BMS.
- No trained ML model, CAN bus interface, cloud upload or actual scooter integration is implemented in the supplied files.
- Public-release review: the original academic documents include student roll numbers. Obtain consent or exclude/redact them before uploading publicly.

## References and provenance

Project post: https://uhvarunkumar.wordpress.com/2026/06/18/hello/

The original PDF/PPTX, firmware, dashboard and supplied architecture are retained unmodified. The documents include the project's references and proposed future work; bibliography and claims were not independently verified. This repository adds documentation and parser tests, not new claims of hardware performance.
