LINE 1: P275 MECE NO-INPLAY READ 2026-12-07T02:04:27Z: tests NOT all PASS / see report; new argv built; nothing restarted; dialogue/from_agent/pkarbs/IT-REPLY-20261207-P275-mece-no-inplay.md

# P275 MECE --no-inplay restart, read part (steps 1-3; no model, p275_mece.py read) 2026-12-07T02:03:31Z

Approval: decide record cmsg_013Uyk4Z71q532SC6wKjVkyhFfq6rkqqr6QkYVCxstEXMT 2026-12-07T00:47:59Z (reviewer IT-OPS-2026-12-07-0100Z). Nothing stopped, started or edited in this part.

## 2a. unit, timer
```
ActiveState=active
SubState=running
FragmentPath=/run/systemd/transient/pk-mm-paper.service
ActiveEnterTimestamp=Mon 2026-12-07 01:35:48 UTC
MainPID=3163496
NRestarts=13
ExecStart={ path=/usr/bin/nice ; argv[]=/usr/bin/nice -n 5 /root/nautilus/venv/bin/python /mnt/HC_Volume_107257520/pkarbs-wt/7e60ac38f2/reviewer/pkarbs/mentions-mece-paper/mm_live.py --state /mnt/HC_Volume_107257520/pkarbs/mentions/daily/state --logdir /mnt/HC_Volume_107257520/pkarbs/mm/live-20261205 --run-s 86400 --fair-mode time_left --no-mentions ; ignore_errors=no ; start_time=[n/a] ; stop_tim

# /run/systemd/transient/pk-mm-paper.service
# This is a transient unit file, created programmatically via the systemd API. Do not edit.
[Unit]
Description=[systemd-run] /usr/bin/nice -n 5 /root/nautilus/venv/bin/python /mnt/HC_Volume_107257520/pkarbs-wt/7e60ac38f2/reviewer/pkarbs/mentions-mece-paper/mm_live.py --state /mnt/HC_Volume_107257520/pkarbs/mentions/daily/state --logdir /mnt/HC_Volume_107257520/pkarbs/mm/live-20261205 --run-s 86400 --fair-mode time_left --no-mentions

[Service]
MemoryMax=1572864000
CPUWeight=100
OOMScoreAdjust=0
ExecStart=
ExecStart="/usr/bin/nice" "-n" "5" "/root/nautilus/venv/bin/python" "/mnt/HC_Volume_107257520/pkarbs-wt/7e60ac38f2/reviewer/pkarbs/mentions-mece-paper/mm_live.py" "--state" "/mnt/HC_Volume_107257520/pkarbs/mentions/daily/state" "--logdir" "/mnt/HC_Volume_107257520/pkarbs/mm/live-20261205" "--run-s" "86400" "--fair-mode" "time_left" "--no-mentions"

# /run/systemd/transient/pk-mm-paper.service.d/50-CPUWeight.conf
# This is a drop-in unit file extension, created via "systemctl set-property"
# or an equivalent operation. Do not edit.
[Service]
CPUWeight=200

# /etc/systemd/system/pk-mm-paper.service.d/50-cell-restart.conf
[Unit]
StartLimitIntervalSec=900
StartLimitBurst=3

[Service]
Restart=on-failure
RestartSec=30
OOMScoreAdjust=-800
----
Tue 2026-12-08 00:20:00 UTC            22h Mon 2026-12-07 00:20:00 UTC 1h 43min ago pk-mm-paper-daily.timer                pk-mm-paper-daily.service
# /run/systemd/transient/pk-mm-paper-daily.timer
# This is a transient unit file, created programmatically via the systemd API. Do not edit.
[Unit]
Description=[systemd-run] /bin/bash /mnt/HC_Volume_107257520/ops/pk-paper-daily-restart.sh mm

[Timer]
OnCalendar=*-*-* 00:20:00 UTC
RemainAfterElapse=no

# /run/systemd/transient/pk-mm-paper-daily.service
# This is a transient unit file, created programmatically via the systemd API. Do not edit.
[Unit]
Description=[systemd-run] /bin/bash /mnt/HC_Volume_107257520/ops/pk-paper-daily-restart.sh mm

[Service]
Nice=19
MemoryMax=268435456
CPUWeight=200
OOMScoreAdjust=0
Environment="HOME=/root" "PATH=/usr/local/sbin:/usr/local/bin:/usr/sbin:/usr/bin:/sbin:/bin"
ExecStart=
ExecStart="/bin/bash" "/mnt/HC_Volume_107257520/ops/pk-paper-daily-restart.sh" "mm"
```
## 2b. live cmdline (one arg per line)
```
/root/nautilus/venv/bin/python
/mnt/HC_Volume_107257520/pkarbs-wt/7e60ac38f2/reviewer/pkarbs/mentions-mece-paper/mm_live.py
--state
/mnt/HC_Volume_107257520/pkarbs/mentions/daily/state
--logdir
/mnt/HC_Volume_107257520/pkarbs/mm/live-20261205
--run-s
86400
--fair-mode
time_left
--no-mentions
cwd /
```
### script /mnt/HC_Volume_107257520/ops/pk-paper-daily-restart.sh
```
-rw-r--r-- 1 root root 3827 Dec  3 15:25 /mnt/HC_Volume_107257520/ops/pk-paper-daily-restart.sh
#!/usr/bin/env bash
set -euo pipefail
lane=${1:?lane must be mm or late}
W=/mnt/HC_Volume_107257520/q-P2
cd "$W"
case "$lane" in
  mm)
    unit=pk-mm-paper; tag=MM; approval=2026-11-29T14:32:07Z
    rel=pkarbs/mm; prev=live; sha=7e60ac38f2
    py=/root/nautilus/venv/bin/python
    code=/mnt/HC_Volume_107257520/pkarbs-wt/7e60ac38f2/reviewer/pkarbs/mentions-mece-paper/mm_live.py
    args=(--state /mnt/HC_Volume_107257520/pkarbs/mentions/daily/state --no-mentions --fair-mode time_left)
    mem=1500; cpu=100; daily_time=00:05:00
    ;;
  late)
    unit=pk-late-paper; tag=LATE; approval=2026-11-30T03:00:15Z
    rel=pkarbs/late; prev=live; sha=98c475de36
    py=/root/nautilus/venv/bin/python
    code=/mnt/HC_Volume_107257520/pkarbs-wt/98c475de/reviewer/pkarbs/late-leader-paper/ll_live.py
    args=()
    mem=1000; cpu=50; daily_time=00:15:00
    ;;
  *) echo "invalid lane: $lane" >&2; exit 2;;
esac
log=/mnt/HC_Volume_107257520/ops/pk-paper-daily.log
now=$(date -u +%Y-%m-%dT%H:%M:%SZ)
prevdate=$(date -u -d yesterday +%Y%m%d)
prevdir="$rel/live-$prevdate"
outdir="$W/dialogue/from_agent/pkarbs"
mkdir -p "$outdir"
printf '%s start lane=%s unit=%s prior=%s\n' "$now" "$lane" "$unit" "$prevdir" >> "$log"
if ! bash dialogue/ops/mem_gate.sh 1000 >> "$log" 2>&1; then
  printf '%s MEM_REFUSED; leaving %s unchanged\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$unit" >> "$log"
  exit 0
fi
for f in fills.csv decisions.jsonl universe.json; do
  src="$prevdir/$f"
  dest="$outdir/${tag}-${prevdate}-${f}.gz"
  if [[ ! -f "$src" ]]; then
    printf '%s missing source %s; continuing restart\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$src" >> "$log"
    continue
  fi
  bytes=$(stat -c %s "$src")
  if (( bytes > 20971520 )); then
    printf '%s over-20MB source left on volume: %s (%s bytes)\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$src" "$bytes" >> "$log"
    continue
  fi
  gzip -c "$src" > "$dest"
  gunzip -t "$dest"
done
oldpid=$(systemctl show "$unit" -p MainPID --value || true)
bash dialogue/ops/cell_stop.sh Prime "$unit" P225 "$approval" >> "$log" 2>&1 || true
systemctl reset-failed "$unit" >> "$log" 2>&1 || true
newdate=$(date -u +%Y%m%d)
newdir="$rel/live-$newdate"
cmd=(systemd-run --unit="$unit" -p "MemoryMax=${mem}M" -p "CPUWeight=$cpu" -p OOMScoreAdjust=0 nice -n 5 "$py" "$code" "${args[@]}" --logdir "/mnt/HC_Volume_107257520/$newdir" --run-s 86400)
if [[ "$lane" == mm ]]; then
  # The mentions node uses --state before --logdir; arguments are maintained in the exact released order.
  cmd=(systemd-run --unit="$unit" -p "MemoryMax=${mem}M" -p "CPUWeight=$cpu" -p OOMScoreAdjust=0 nice -n 5 "$py" "$code" --state /mnt/HC_Volume_107257520/pkarbs/mentions/daily/state --logdir "/mnt/HC_Volume_107257520/$newdir" --run-s 86400 --fair-mode time_left --no-mentions)
fi
if ! "${cmd[@]}" >> "$log" 2>&1; then
  printf '%s START_FAILED unit=%s oldpid=%s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$unit" "$oldpid" >> "$log"
  exit 1
fi
sleep 2
newpid=$(systemctl show "$unit" -p MainPID --value)
restarts=$(systemctl show "$unit" -p NRestarts --value)
first='pending; check journal'
for ((i=0;i<60;i++)); do
  if [[ -s "/mnt/HC_Volume_107257520/$newdir/decisions.jsonl" ]]; then
    first=$(head -n 1 "/mnt/HC_Volume_107257520/$newdir/decisions.jsonl")
    break
  fi
  sleep 1
done
report="$W/dialogue/from_agent/pkarbs/PK-MM-LATE-DAILY-20261201.md"
printf '\n### Automated daily restart %s — %s\nOld PID: %s; new PID: %s; logdir: `%s`; NRestarts: %s.\nFirst decisions line: `%s`\n' "$(date -u +%Y-%m-%d)" "$unit" "$oldpid" "$newpid" "$newdir" "$restarts" "$first" >> "$report"
python3 dialogue/ops/lane_push.py "automated daily restart $unit $newdate" >> "$log" 2>&1
printf '%s done unit=%s oldpid=%s newpid=%s logdir=%s NRestarts=%s\n' "$(date -u +%Y-%m-%dT%H:%M:%SZ)" "$unit" "$oldpid" "$newpid" "$newdir" "$restarts" >> "$log"
```
## 1. code c57d2c56df into /mnt/HC_Volume_107257520/pkarbs-wt/c57d2c56df: OK
node python: /root/nautilus/venv/bin/python
- test_mm_inplay.py: rc 0; tail:                    Memory peak: 344.4M (swap: 0B)
- test_mm_core.py: rc 0; tail:                    Memory peak: 11M (swap: 0B)
- test_mm_nautilus.py: rc 0; tail:                    Memory peak: 238M (swap: 0B)
- test_mm_flatten.py: rc 0; tail:                    Memory peak: 333.5M (swap: 0B)
- test_mm_timeleft.py: rc 0; tail:                    Memory peak: 10.4M (swap: 0B)
## 2c. new argv (only code path, logdir, + --no-inplay changed)
```
/root/nautilus/venv/bin/python
/mnt/HC_Volume_107257520/pkarbs-wt/c57d2c56df/reviewer/pkarbs/mentions-mece-paper/mm_live.py
--state
/mnt/HC_Volume_107257520/pkarbs/mentions/daily/state
--logdir
/mnt/HC_Volume_107257520/pkarbs/mm/live-20261207-ni
--run-s
86400
--fair-mode
time_left
--no-mentions
--no-inplay
```
