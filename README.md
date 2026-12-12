# Open-Source Fitbit & Google Health Analytics: Sleep, Recovery & Circadian Audit

An open-source, reproducible data science toolkit that turns raw Fitbit / Google Health exports into clear, medically grounded insights about your sleep quality, biological clock, and daily recovery.

Whether you are an everyday Fitbit owner trying to discover how many hours of sleep your body actually needs, or a researcher reviewing wearable signal processing and longitudinal autonomic modeling, this repository is designed to be approachable, self-contained, and immediately runnable.

---

## What This Project Does (In Plain English)

Smartwatches record millions of heartbeats and movement readings, yet the single "Sleep Score" shown inside the app hides how those numbers are calculated—and often gives an 84 or 86 for 6 hours of sleep.

Using **835 days** of continuous longitudinal wearable telemetry (**26.67 million** raw 5-second heart-rate readings and **62,510** sleep-stage intervals collected between August 2024 and December 2026), this pipeline answers four practical questions:

1. **How does Google/Fitbit actually calculate your Sleep Score?** We reverse-engineered the proprietary 0–100 formula to **92.7% accuracy ($R^2 = 0.9266$, average error 1.37 points)** using only raw sleep measurements.
2. **How accurate are wrist-worn Deep and REM sleep estimates?** Wristbands use green LEDs (photoplethysmography, PPG) rather than brainwave sensors (EEG), causing systematic stage misclassifications. We apply a mathematical correction matrix ($C^{-1}$) derived from clinical Dreem 2 EEG validation studies to debias Deep and REM durations.
3. **How many hours of sleep does *your* body actually need?** Instead of trusting a generic score, we compare how much you slept last night against two independent physical recovery markers the next day: **Resting Heart Rate (RHR)** and **Heart Rate Variability (HRV)**.
4. **Is your biological clock aligned with your schedule?** By locating the exact 30-minute window each night when your heart rate reaches its lowest point (the **nocturnal HR nadir**), we measure whether late bedtimes or weekend schedule shifts delay physical recovery.

---

## How to Use This Repository

### Option 1: Try It Immediately (No Fitbit Required — 30 Seconds)
We include a date-stripped, anonymized 835-day dataset (`data/anonymized_daily_cohort.csv`) so anyone can test the code and verify every statistical result right away:

```bash
git clone [https://github.com/](https://github.com/)<your-username>/<your-repo-name>.git
cd <your-repo-name>
pip install -r requirements.txt
python run_audit.py
```
You can also launch `jupyter lab` and run `notebooks/04` through `notebooks/08` directly on the anonymized dataset.

### Option 2: Run It on Your Own Fitbit / Google Health Data
Works worldwide in **any timezone** and supports both legacy Fitbit CSV exports (2024–2025) and newer Google Health Takeout schemas (2025–2026):

1. **Export your data:** Visit [Google Takeout](https://takeout.google.com/), select **Fitbit** (or **Google Fit / Health**), and download the `.zip` archive.
2. **Place your folders:** Unzip the archive and place the sleep CSV folder into `sleep_data/` and the heart-rate/HRV/readiness CSV folders into `heart_rate_data/` inside this project directory.
3. **Set your timezone:** Open `notebooks/02_build_master_daily.ipynb` and `notebooks/03_build_raw_parquet.ipynb`, and set `LOCAL_TZ` at the top of Cell 1:
   ```python
   LOCAL_TZ = "America/New_York"  # Examples: "Europe/London", "Asia/Kolkata", "Asia/Tokyo"
   ```
4. **Run the pipeline:** Execute notebooks `01` through `08` in order. Your personal raw files stay safely on your computer (automatically blocked from Git commits by `.gitignore`).

---

## Visual Results & Key Findings

### 1. Reverse-Engineering Google's Sleep Score ($R^2 = 0.9266$)
![Fitbit Score Audit](figures/fig2_fitbit_score_audit.png)
- **What the chart shows:** Each dot compares Fitbit's official Sleep Score (x-axis) against our transparent piece-wise linear equation (y-axis) across $n = 718$ nights.
- **Key takeaway:** Google's formula uses a **hard 8-hour (480-minute) ceiling**. Up to 8 hours, each minute of sleep adds `+0.0553 pts/min` (`+3.32 pts/hr`), but past 8 hours the slope drops 10× to `+0.0055 pts/min`. REM sleep (`+0.0997 pts/min`) is weighted **2.6× higher** than Deep sleep (`+0.0379 pts/min`), while restlessness (`-51.77`) and micro-awakenings (`-0.117 pts/event`) deduct points.

### 2. Debiasing Sleep Stages ($C^{-1}$) & Clinical Sleep Score (`phys_sleep_score`)
![EEG Stage Debiasing and Custom Score](figures/fig3_debiasing_and_phys_score.png)
- **What the chart shows:** Left: raw optical wrist estimates vs. EEG-equivalent Deep and REM percentages after inverting the Dreem 2 confusion matrix ($\kappa = 2.21$). Right: 14-day rolling comparison between Google's consumer score and our clinical `phys_sleep_score`.
- **How `phys_sleep_score` is constructed (0–100 scale, zero supervised tuning on heart rate):**
  - **Duration Plateau (20 pts):** Awards full points between **7.5 h and 8.5 h** (`450–510 min`) with a smooth Gaussian taper outside, avoiding unfair penalties on healthy weekend catch-up sleep while discouraging chronic `<7 h` sleep debt.
  - **EEG-Debiased Stage Architecture (30 pts):** Evaluates unbiased Deep and REM durations.
  - **Autonomic Restoration (35 pts):** Combines sleeping heart-rate dip below waking RHR and 14-day z-scored overnight HRV (`RMSSD`).
  - **Circadian Midpoint Stability (15 pts):** Penalizes erratic bedtime/wake shifts (`midpoint_shift_hrs`), capturing biological clock regularity omitted from consumer scores.

### 3. Finding Your Personal Sleep Sweet Spot
![Personal Sleep Sweet Spot](figures/fig5_personal_sleep_sweet_spot.png)
- **What the chart shows:** Prior-night sleep duration binned in 30-minute increments (x-axis) plotted against **Next-Day Resting Heart Rate** (left, lower = better recovery) and **Overnight HRV RMSSD** (right, higher = stronger parasympathetic rebound).
- **How to read it:** Rather than plotting sleep duration against a sleep score (which would create circular logic), this chart uses independent cardiovascular markers to locate the exact duration window (shaded in green) where resting heart rate bottoms out and HRV peaks.

### 4. Two-Year Circadian Phase & Autonomic Recovery Trajectory
![Circadian and HRV Trajectory](figures/fig4_circadian_and_hr_nadir.png)
- **What the chart shows:** 14-day rolling sleep duration, sleep midpoint vs. 30-minute HR minimum (`nadir`), and overnight HRV across 2024–2026.
- **Real-world physiological overload & rebound:** The pipeline captures a multi-month academic/training strain cycle from Dec 2025 (`121.2 ms` HRV, `60.0 bpm` RHR, `6.85 h` sleep) to an Oct 2026 trough (`72.9 ms` HRV, `64.2 bpm` RHR, `6.11 h` sleep), followed by an autonomic rebound in Nov 2026 as sleep duration recovered.

---

## Technical & Methodological Highlights (For Reviewers)

### Vendor Timestamp Migration Bug Discovery (`+05:30` Double-Shift)
Auditing raw Takeout exports across Google's mid-2025 schema migration uncovered a systemic vendor bug: pre-July 2025 sleep sessions serialized local wall-clock timestamps with a `Z` (UTC) suffix, shifting **227 nights** and **62,510 sleep-stage segments** forward by the user's local UTC offset (`+05:30` in IST). Notebooks `02` and `03` dynamically compute `MIGRATION_OFFSET` from `LOCAL_TZ` and realign affected records prior to circadian nadir extraction.

### Head-to-Head Autonomic Benchmark ($n = 361$ Consecutive Days)
| Next-Day Autonomic Outcome | Google / Fitbit Score ($r$) | Clinical `phys_sleep_score` ($r$) | Statistical Interpretation |
| :--- | :---: | :---: | :--- |
| **Next-Day Resting Heart Rate** | `-0.384` | `-0.368` | Overlapping 95% CIs (`[-0.469, -0.292]` vs. `[-0.454, -0.275]`) |
| **Next-Night HRV (RMSSD)** | `+0.172` | `+0.125` | Both significantly positive ($p < 0.02$) |
| **Next-Day Readiness Score** | `+0.168` | `+0.149` | Google Readiness directly ingests Fitbit Sleep Score as an input |

### Methodological Limitations & Scope
- **Single-Subject Longitudinal Design ($N = 1$):** Quantitative thresholds reflect one young adult athlete (`835` days); the pipeline is designed for per-individual calibration rather than population-wide normative inference.
- **Consumer Optical PPG Constraints:** Wrist-worn PPG sensors are susceptible to motion artifacts and lack electroencephalography (EEG) electrodes; $C^{-1}$ matrix inversion corrects expected group-level stage bias but cannot recover single-epoch micro-architecture.
- **Observational Confounding in Long Sleep (`>8.5 h`):** In free-living telemetry, unusually long sleep bouts occasionally reflect acute illness or heavy physical exhaustion rather than causal oversleeping.

---

## Repository Layout

```text
├── notebooks/
│   ├── 01_counting_files.ipynb         # Takeout directory crawl & raw CSV schema audit
│   ├── 02_build_master_daily.ipynb     # Timezone-portable ETL, migration bug fix & 7d/28d ACWR
│   ├── 03_build_raw_parquet.ipynb      # High-frequency stage & 26.67M-row pulse Parquet compiler
│   ├── 04_explore_and_plot.ipynb       # Longitudinal baselines & lag-1 training strain audit
│   ├── 06_sleep_score_audit.ipynb      # Piece-wise linear least-squares audit (R² = 0.9266)
│   ├── 07_custom_sleepAlg.ipynb        # C⁻¹ EEG stage debiasing & phys_sleep_score validation
│   └── 08_circadian_and_hr_dip.ipynb   # 30m HR nadir search, nocturnal dipping & circadian phase
│   └── 09_sleep_sweet_spot.ipynb     # Dose-response sleep duration vs. next-day RHR & HRV
├── data/
│   └── anonymized_daily_cohort.csv     # Date-stripped 835-day dataset for instant reproduction
├── figures/                            # Publication-grade 300 DPI visualizations
├── run_audit.py                        # One-command CLI verification & summary script
├── requirements.txt
└── .gitignore
```
