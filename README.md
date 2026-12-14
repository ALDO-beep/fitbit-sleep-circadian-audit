# Fitbit Sleep and Circadian Audit

I started this project in my spare time as a student because I wanted to get more out of my Fitbit data. The app gives me a Sleep Score for each night. The export lets me ask what changed alongside that score, how my sleep timing varied, and how sleep duration related to my resting heart rate the following day.

I’m sharing the notebooks and a daily dataset so other Fitbit users can explore those questions. I’ve included the data preparation and analysis so students, instructors, and researchers can review how I arrived at the results. The project is an exploratory case study based on my own records.

## Run the audit

You can run the summary without a Fitbit account or a personal export.

```bash
git clone https://github.com/ALDO-beep/fitbit-sleep-circadian-audit.git
cd fitbit-sleep-circadian-audit
python -m pip install -r requirements.txt
python run_audit.py
```

On a fresh clone, the script reads the [public daily dataset](data/anonymized_daily_cohort.csv) and reports summary statistics, the Sleep Score model fit, and a comparison of sleep-duration groups. The dataset contains **835 daily rows**, including **741 nights with sleep logs**, from August 2024 through December 2026. It retains day order and calendar month while omitting exact dates. The underlying export contained about 26.7 million heart-rate readings and 62,510 sleep-stage intervals. The repository includes daily summaries of those records and selected figures.

## Research questions and findings

| Question | Analysis and result |
| --- | --- |
| How closely can exported measurements explain the Fitbit Sleep Score? | I fit a piecewise linear model on 718 nights with complete inputs. The fitted scores had an in-sample $R^2$ of 0.9266 and a mean absolute error of 1.37 points. I set the breakpoint at eight hours, and the fitted association between duration and score was weaker above that point. [Model notebook](notebooks/06_sleep_score_audit.ipynb) |
| How sensitive are nightly sleep-stage totals to classification error? | I adjusted the Fitbit stage totals by inverting the $4 \times 4$ confusion matrix that Dr. Rob ter Horst reported in his Fitbit Inspire 3 comparison with the Dreem 2 EEG headband. I also built an experimental score (`phys_sleep_score`) combining duration and continuity, adjusted stage proportions, heart-rate and HRV measures, and sleep-midpoint regularity. [Stage and score notebook](notebooks/07_custom_sleepAlg.ipynb) |
| How did sleep duration relate to heart-rate measures in my records? | I grouped nights by duration and compared next-day resting heart rate (RHR) and overnight heart-rate variability (HRV, measured as RMSSD). In the public-data run, the 6.5–7.0-hour group ranked highest on a combined measure favoring lower RHR and higher HRV (204 nights in that group). [Duration notebook](notebooks/09_sleep_sweet_spot.ipynb) |
| How did overnight heart-rate timing vary with my sleep schedule? | I estimated the timing of the lowest rolling 30-minute heart-rate average during sleep and compared it with the midpoint between bedtime and wake time. [Timing notebook](notebooks/08_circadian_and_hr_dip.ipynb) |

![Scatter plot comparing Fitbit Sleep Scores with scores fitted from exported measurements](figures/fig2_fitbit_score_audit.png)

Additional figures show [longitudinal trends](figures/fig1_longitudinal_baselines.png), [stage estimates and the experimental score](figures/fig3_debiasing_and_phys_score.png), ![sleep timing and overnight heart rate](figures/fig4_circadian_and_hr_nadir.png), and ![heart-rate measures grouped by sleep duration](figures/fig5_personal_sleep_sweet_spot.png).

### Comparing the two scores

I compared the Fitbit Sleep Score and my experimental score with the following day’s RHR and the following night’s HRV. Using the notebook’s complete-case filter, 684 daily rows from the public dataset entered the comparison. These are descriptive Pearson correlations from the same person’s time series. [Score comparison notebook](notebooks/07_custom_sleepAlg.ipynb)

| Outcome | Fitbit Sleep Score | Experimental score |
| --- | ---: | ---: |
| Next-day resting heart rate | −0.279 | −0.306 |
| Next-night HRV (RMSSD) | +0.126 | +0.190 |

## Working with your own export

1. Download your Fitbit export from [Google Takeout](https://takeout.google.com/). Put sleep CSVs directly in `sleep_data/` and cardiovascular CSVs under `heart_rate_data/`. The raw heart-rate notebook expects `heart_rate_data/hr_raw/heart_rate_*.csv`.
2. Set `LOCAL_TZ` in the [daily build notebook](notebooks/02_build_master_daily.ipynb). Several notebooks expect the checkout at `~/sleep_project`. If you use another location, update those paths. The [raw Parquet notebook](notebooks/03_build_raw_parquet.ipynb) also hard-codes `Asia/Kolkata` and a timestamp correction specific to my export. Review both against your timestamps before processing your data.
3. Start `jupyter lab` from the repository root and run notebooks `02` and `03` to build the daily and raw Parquet files. Run analysis notebooks `04`, `06`, `07`, `08`, and `09` in that order. Run only the first four cells in notebook `08`. Its final cell generates release files, including this README and the public CSV. Notebook `01` contains optional checks I used when inspecting my export.

In my export, some sleep-session timestamps before July 2025 appeared to store local time with a UTC suffix. Notebook `02` checks the server's sync time and compares candidate sleep windows using Steps or raw HeartRate CSVs when available. Place optional Steps CSVs under `heart_rate_data/` alongside your other intraday data. [Timestamp correction methodology](METHODOLOGY.md)

## Scope and limitations

- This is a single-person observational study. Training, illness, schedule changes, and missing measurements can all affect the associations. The duration comparison describes my records and cannot establish an individual sleep requirement.
- The Fitbit score model describes the fit on the nights used to build it. Its performance does not establish the vendor’s formula or show how well it would predict scores from other people or devices.
- The stage adjustment assumes that the reference confusion matrix applies to my records. The corrected values are estimates of nightly totals. The experimental score has no clinical validation, and I use the overnight heart-rate minimum as a descriptive timing measure.
- The public CSV can reproduce the script’s summary and includes derived fields for further analysis. Rebuilding those fields from the original heart-rate readings and sleep-stage intervals requires the raw export.

## Acknowledgments

I thank Dr. Rob ter Horst (*The Quantified Scientist*) for making his Fitbit Inspire 3 sleep-stage comparison publicly available. In the stage-adjustment notebook, I use Fitbit classifications as rows and Dreem 2 reference classifications as columns, then normalize the columns before inverting the matrix.

## References

- **ter Horst, R. (2022).** *Fitbit Inspire 3: Full Scientific Review*. The Quantified Scientist, YouTube. The sleep-stage test shows the Fitbit Inspire 3 versus Dreem 2 confusion matrix used in the [stage and score notebook](notebooks/07_custom_sleepAlg.ipynb). [Video at 12:10](https://www.youtube.com/watch?v=vGPV8CYGwrI&t=730s)
- **Arnal, P. J., et al. (2020).** The Dreem Headband compared to polysomnography for electroencephalographic signal acquisition and sleep staging. *Sleep*, 43(11), zsaa097. This laboratory study compared Dreem headband recordings and sleep staging with polysomnography. [doi:10.1093/sleep/zsaa097](https://doi.org/10.1093/sleep/zsaa097)
- **Hulin, B. T., Gabbett, T. J., Lawson, D. W., Caputi, P., & Sampson, J. A. (2016).** The acute:chronic workload ratio predicts injury: high chronic workload may decrease injury risk in elite rugby league players. *British Journal of Sports Medicine*, 50(4), 231–236. This study used one-week and four-week workloads. I adapted those windows to rolling Fitbit cardio-load averages in the [daily build notebook](notebooks/02_build_master_daily.ipynb). [doi:10.1136/bjsports-2015-094817](https://doi.org/10.1136/bjsports-2015-094817)
- **Gabbett, T. J. (2016).** The training–injury prevention paradox: should athletes be training smarter and harder? *British Journal of Sports Medicine*, 50(5), 273–280. This paper gives the 0.8–1.3 acute-to-chronic workload ratio band that I use as a descriptive label for my data. [doi:10.1136/bjsports-2015-095788](https://doi.org/10.1136/bjsports-2015-095788)
- **Task Force of the European Society of Cardiology and the North American Society of Pacing and Electrophysiology (1996).** Heart rate variability: standards of measurement, physiological interpretation, and clinical use. *Circulation*, 93(5), 1043–1065. The task force defines RMSSD, the root mean square of successive differences between normal beat intervals, as a time-domain HRV measure. [doi:10.1161/01.CIR.93.5.1043](https://doi.org/10.1161/01.CIR.93.5.1043)
- **Shaffer, F., & Ginsberg, J. P. (2017).** An Overview of Heart Rate Variability Metrics and Norms. *Frontiers in Public Health*, 5, 258. This review provides the basis for interpreting the overnight RMSSD values in this project as an indirect measure of cardiac vagal modulation. [doi:10.3389/fpubh.2017.00258](https://doi.org/10.3389/fpubh.2017.00258)
