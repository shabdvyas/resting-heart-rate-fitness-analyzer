# Resting Heart Rate Fitness Analyzer

![Python](https://img.shields.io/badge/Python-3.x-blue)

Interprets resting heart rate by age/fitness bands, tracks 7-day trend, and estimates heart-rate reserve training zones (Karvonen).

## Features

- Age-adjusted resting-HR fitness bands
- 7-day trend and variability check
- Karvonen training zones from HR reserve
- Recovery flag when RHR jumps above baseline

## How to run

```bash
python3 resting_heart_rate_fitness_analyzer.py
```

Runs a non-interactive demo with example scenarios. Python 3.10+, standard library only — no installation needed. Import `analyze(...)` / `demo_reports()` from the module to use it in your own code.

> Note: general fitness guidance, not medical advice.


## Author

**Shabd Vyas — AI Engineer**

- Website: https://shabdvyas.in
- LinkedIn: https://www.linkedin.com/in/shabdvyas
