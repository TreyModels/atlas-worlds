# Overnight launch failure

The local scheduler dispatched the Luna turn. The launch failed before any simulation process started.

The Codex session at ~/.codex/sessions/2026/12/22/rollout-2026-12-22T23-30-25-01a29e60-1100-78b1-8f5a-9a6a72ad6713.jsonl records the launcher traceback at 23:30:44 Asia/Shanghai. Opening runtime/overnight-launch.log returned PermissionError, errno 1, Operation not permitted. The launcher opens this log before calling Popen. The automation's memory.md records the same failure and exit code 1. Codex logs_2.sqlite also records a gpt-6-luna turn at 23:30:40 and later that minute.

The automation configuration specified local execution, a projectless target, and an RRULE with COUNT=1 at 23:30. It was active before the missed launch and was paused the following morning. No overnight job record or simulation output existed before the manual launch. The failure therefore occurred in the dispatched worker's filesystem access.

The worker reported that the repository was outside its writable sandbox roots. The traceback establishes the denied file open. The available evidence does not establish the precise sandbox policy or why this projectless worker lacked write access. It does not establish an RRULE failure.

The morning manual launch is separate from the missed scheduled launch. Only completed histories qualify for measurement.
