# IT row R8 (PK-106, 29 Dec 2026): read-only final-result poller on J1, no orders

Approved by Nick 29 Dec 2026 04:31:57Z, his words "Approve PK's plan" (plan: /mnt/project-files/plans/PLAN-latency-final-release-48h-2026-12-29.md, relayed via his Duet after Allow). Owner: IT. Nick named IT as owner of the J1 code.

READ ONLY: no orders, no order keys, no trading code, no change to any cell. HTTP GET (and the existing score feed read) only. One new log file per contract. If anything below would need a key that can write orders, stop and say so.

Why: publish-to-J1-read (how fast J1 reads a final after it is published) has n = 0. Send leg is measured (J1 send-to-ack median 65.9 ms, p90 73.5 ms, n = 84, 18 Dec, not at a release). Without the read leg no pickoff $ can be priced at our latency (PK-102, PK-098).

READ ONLY command span (what to run, from J1, through the project clock; run chronyc tracking at start and end of each log):
1. Netflix Top 10 (10 Polymarket events, week of 29 Dec, market end 30 Dec 04:59Z): poll the Netflix Tudum Top 10 page / weekly TSV with a fresh connection about every 1 s from Tue 29 Dec 12:00Z until the new week's numbers appear or 30 Dec 05:00Z. One line per poll: local UTC ns at request start and first byte, HTTP status, SHA-256 of body, Last-Modified/Date/ETag headers, flag "new week present". First poll with the new week = J1 first-seen time. Publish time = the header time if the source gives one; else say "not available".
2. Sports finals (about 20 Polymarket sports events with volume over 70k shares): from 15 minutes before each scheduled start to 4 hours after, log the final-whistle / status = finished message from the score feed we already read (TheSports MQTT where we hold it), with the feed's own event timestamp and our local receive time in ns. Games 29 Dec: Casa Pia-Famalicao 18:45Z, Hull-Leeds 19:30Z, Spurs-Brighton 19:30Z, Everton-Man City 20:15Z, Benfica-Sporting 20:45Z; 30 Dec: Ipswich-Chelsea, Estoril-Alverca 20:15Z; plus the NBA/NCAA events with volume over 70k shares on 29 to 31 Dec. Scheduled start only; game end is about 2 h later.
3. Post-count markets (Musk tweets 29 Dec 17:00Z and 30 Dec 17:00Z, Trump Truth Social 29 Dec 17:00Z): poll the public tracker and the post feed about every 1 s from 16:45Z to 17:15Z; log each new post with its own timestamp and our local receive time. Timing evidence only, not a pickoff.
Out of scope: crypto up/down and finance up/down (MFW / measurement only, not this row).

Pair with: the Polymarket book recorder on the same events (market's own seconds_delay for sports), same clock. If no recorder is live on an event, say so in the log; the poller still runs.

Due (UTC):
- Row accepted and owner thread named: Tue 29 Dec 12:00Z (reply as it/IT-REPLY-2026-12-29-pk106.md).
- Poller armed and confirmed with a live read (pid and log file growth in the last 15 minutes) at least 30 minutes before each first window: Netflix poll 29 Dec 12:00Z; first sports window 29 Dec 18:15Z.
- Log files and a one-line count per contract: Wed 30 Dec 04:00Z, so PK can post results by 05:00Z.

Open questions for IT, answer in the reply: (a) does the Prime recorder already capture Netflix and sports events 29 to 31 Dec, with pid? (b) where does the J1 score feed (TheSports MQTT) key sit, and may the poller read it? (c) the Netflix publish time seen so far (netflix.com is blocked from the PK cloud session). (d) any contract above that J1 cannot reach.
