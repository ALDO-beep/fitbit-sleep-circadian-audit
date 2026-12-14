# Sleep timestamp correction

Notebook `02_build_master_daily.ipynb` checks UserSleeps rows whose recorded wake time, converted to the configured `LOCAL_TZ`, falls before July 1, 2025. It compares the exported UTC interval with an interval obtained by interpreting each exported clock time as local. This applies the timezone offset in effect at each endpoint, including daylight saving time. Use the IANA timezone where the sleep was recorded. A single configured timezone can misalign records from travel across timezones.

## Server sync time

`sleep_last_updated` is treated as true UTC. If the raw wake time is more than five minutes after the server update, the notebook uses the corrected interval when its wake time falls within that tolerance. The buffer allows for minor clock drift.

This check can catch the error in positive-offset timezones because the bug moves the recorded wake time forward. A delayed sync can hide that error. In negative-offset timezones, the bug moves the recorded wake time backward, so the error cannot trigger this check. At a zero UTC offset, reinterpreting a timestamp leaves it unchanged.

## Steps and heart rate

When both intervals are plausible, the notebook compares intraday Steps and raw HeartRate CSVs using their recorded UTC timestamps. Either stream can be used on its own. The notebook skips missing streams and preserves the exported timestamps when the available data cannot distinguish the intervals. This comparison applies to daytime and nighttime sleep in positive- and negative-offset timezones.

- The notebook compares complete minutes inside each interval. It requires data in at least half of those minutes in both intervals, with a minimum of three sampled minutes per interval. It also requires data in at least half of the minutes unique to each interval.
- Steps favor the quieter interval if it averages at most one step per ten sampled minutes and the two averages differ by at least one step per ten sampled minutes. Heart rate favors the interval whose average of per-minute medians is at least three beats per minute lower. These thresholds are heuristics.
- Conflicting signals, sparse or missing samples, and ambiguous or nonexistent local times at daylight saving transitions can leave rows unresolved. Quiet waking periods can resemble sleep in both signals. The comparison cannot establish the true interval for every session.

## Daily metrics

- **Overnight HRV, respiratory rate, and skin temperature.** When a metric timestamp matches a unique sleep onset or wake timestamp, the notebook uses that session's wake date. For unmatched clock times, it assigns local timestamps from 18:00 onward to the following date. This fallback assumes an evening timestamp represents the start or middle of an overnight session.
- **Daily date labels.** Resting heart rate and recognized overnight summaries that use UTC midnight throughout an input series retain the date printed in the export. Pre-July resting heart rate and daily HRV summaries in this export used UTC midnight. Some intranight HRV samples crossed midnight during conversion to local time, which can also occur with correctly recorded UTC samples. The notebook uses session matching and local-date rules for those samples.
- **Cardio load.** ACWR uses daily cardio load averages from the last 7 and 28 calendar days. It requires at least 4 and 14 observed days respectively. Days with missing load stay missing, and a zero chronic average produces no ratio or risk label.
- **Readiness.** Legacy recent activity scores are exported as `readiness_activity`. The `readiness_rhr` field comes from the resting heart rate component in the newer readiness export and preserves categorical labels when that export supplies them. Dates covered by both exports can have both fields populated.
