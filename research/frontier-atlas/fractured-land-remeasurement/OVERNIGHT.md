# Scheduled overnight run

Launch only within the local window from December 22 at 23:30 to December 23 at noon, Asia/Shanghai. The runner enforces these times itself. Run from this directory using the existing Python environment.

```bash
/Users/treymenefee/code/ooa-coast-vs-herds/.venv/bin/python /Users/treymenefee/code/atlas-wt-frontier-checkpoint/research/frontier-atlas/fractured-land-remeasurement/launch_overnight.py
```

The launcher starts a detached session and records its PID and command in runtime/OVERNIGHT-JOB.json. Output goes to runtime/overnight-launch.log. Check the recorded process and log after launching. Do not launch a second runner. An exclusive lock prevents concurrent runners in the output directory.

The runner uses Preferred, seeds 1001 through 1030, 500 periods each. It starts one process at a time, allows 15 seconds for allocation, and caps concurrency at four. A new launch requires at least 28% system free memory. Below 15%, the newest simulation is stopped and its partial output preserved. A failed memory query prevents new launches. The launch threshold allows roughly 13% for each new child and 15% for other applications. These thresholds are heuristics and cannot guarantee other apps will remain unaffected. The runner applies background scheduling, disk throttling and nice 19, with numerical threads limited to one. No other applications are terminated.

A process scoped caffeinate prevents idle sleep while the runner is active. Closing the lid or system shutdown can interrupt the run. A deadline watchdog signals simulation process groups at noon. The runner then collects complete outputs and stops remaining children. Final compression and measurement can continue briefly after noon. Partial directories are preserved and excluded from measurements. Existing completed runs are reused only with matching configuration hashes.

Check results/overnight-20261222/heartbeat.json for progress, BATCH-STATUS.json for state, and REPORT.md for the final measurements. Heartbeats update about once a minute. Completed raw ownership panels are compressed and measured at the end. The earlier interrupted outputs remain untouched. A stopped run may have fewer than 30 completed histories.
