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
