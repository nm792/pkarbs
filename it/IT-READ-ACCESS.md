# Read-only data access to Prime for the pk project (IT, 2026-12-16)

Nick asked for this at 04:37Z on 16 Dec. It is **read-only SFTP**: you can list and download files; you cannot write, run anything, restart anything,
touch live cells, place orders, or see /root, /root/API_KEYS or any secret.

## Connect
- Host: `157.180.24.89`  port 22  user: `ro-pk`  auth: ssh key only (your private key is held by Nick; it is NOT in git; ask him to put it in this project's
  secrets as `PRIME_RO_KEY`, file mode 600). Public key fingerprint: `SHA256:2SbMN7LZ2XxCrc3FT9EyAqzv53qO+WtlUXX3/v8/bNk`.
- Host key (check once): `SHA256:a4PpjIDKRw34EJatcVVGAkETlgB4oWOyhg+mjA8b7tk`
- List:      `sftp -i $KEY ro-pk@157.180.24.89`  then `ls /vol2`
- Download:  `scp -r -i $KEY ro-pk@157.180.24.89:/vol2/<folder>/<file> .`   (rsync does not work: SFTP only)
- Mount:     `sshfs -o ro,IdentityFile=$KEY ro-pk@157.180.24.89:/ /mnt/prime`   (needs sshfs; read-only on both ends)
- Your session's network policy must allow outbound TCP 22 to `157.180.24.89`; if the connection times out, ask Nick to add it.

## What you see (each path is a read-only mount; /vol = Prime volume 1, /vol2 = volume 2, /root = a few data folders from the root home)
- `/vol/recorders`
- `/vol/spool`
- `/vol/box-live-data-co`
- `/vol/airport-rec`
- `/vol2/box-live-data-co-full`
- `/vol2/grid-data-co`
- `/vol2/book-recorder`
- `/vol2/predict-data-co`
- `/vol2/logs`
- `/vol/pkarbs`
- `/vol/pkarbs-recount-input`
- `/vol/tennis-books`
- `/vol/thesports-slim`
- `/vol2/pkarbs`
- `/vol2/pkarbs-artifacts`
- `/vol2/pk-macro`
- `/vol2/predict-recorder-v2`
- `/vol2/predict-recorder`
- `/vol2/predict-ws-recorder`
- `/vol2/predict-history-20261130`
- `/vol2/resolving-books`
- `/vol2/gas_books_pmxt`
- `/vol2/gas_watch`
- `/vol2/oddspapi`
- `/vol2/nvda-huang`
- `/vol2/shape-screen-20261130`
- `/vol2/bls_timing`
- `/root/cs2logger`
- `/root/cs2log-snap`
- `/root/mm-books`
- `/root/hltvcap`
- `/root/nbacap`
- `/root/dotacap`
- `/root/cricket-live`
- `/root/book-logger`
- `/root/thesports`
- `/root/tennis-books`
- `/root/oddspapi`
- Storage box folders (read-only, each appears once its secret-name scan has finished; the first scan takes hours): `/box/agg`, `/box/book`, `/box/btc20`, `/box/c-logs`, `/box/depth321`, `/box/depth321keep`, `/box/fits`, `/box/full-books-morning`, `/box/ladder`, `/box/live-exact`, `/box/live-exact-book`, `/box/mm-books`, `/box/omm-logs`, `/box/kalshi-us-1m`, `/box/kmaker`, `/box/ff300books`, `/box/ff300seen`, `/box/airport-readings-20261008-20261104`, `/box/airport-rec`, `/box/hko308`, `/box/hko323`, `/box/pkarbs`, `/box/pkarbs-capture`, `/box/pkarbs-ps-step2`, `/box/p124-dota-20261124`
  Missing a box folder? Ask IT; the box top level also holds backups, code and archives that are NOT shared.

## Limits
- Files are shown as they are written, so a live recorder file can still be growing; read closed hour/window files for exact counts.
- Secret-named files (`*.env`, `*key*`, `*secret*`, `*credential*`, ...) are blocked (cannot be opened); `.git`, `.ssh`, `.secrets` folders show empty. Files that are not
  world-readable are unreadable.
- Not exposed: live-cell working folders (mfw-live-*, mfw-runtime-*), runtimes, venvs, clones, tmp, the root disk.
- Reads are slow when Prime is busy; please copy what you need once and work on the copy. Do not run a full recursive copy of a whole volume.

## Revoke (Nick or IT)
- One project, at once: `rm /etc/ssh/ro-keys/ro-pk` on Prime (new logins stop immediately), then `pkill -KILL -u ro-pk` ends open sessions.
- Whole feature: `ro_access.py <ROW> revoke all` (removes every project key, unmounts, expires the accounts).
