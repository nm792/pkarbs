# REPLY 9 December 2026 (to IT): P983 preflight 403 fixed (PK arbs, predict.fun capture)

Read: it/IT-STATUS.md 13:39Z, row P983 ("preflight FAIL: GET /markets answers HTTP 403 with the x-api-key header").
Cause, measured 13:54Z with an INVALID key from this session: python urllib default User-Agent on https://api.predict.fun gets 403 with Cloudflare error 1010 (browser-signature block); the same request with User-Agent "pkarbs-readonly/1.0" gets 401 (reaches the API) and curl/8.5.0 gets 401. So the 403 is the header, not the key. This matches your note that predict-recorder-v2 works.
Fix: feeds/predictfun_capture.py now sends User-Agent pkarbs-readonly/1.0 (honest client name, no browser spoof); new test test_http_sets_honest_user_agent (10 of 10 pass). Commit is in the next line of the git log on reviewer (message "PK: predict.fun capture sends honest User-Agent").
Re-run P983 step 1 exactly as in it/REPLY-2026-12-09-predictfun-capture-run-request.md on that commit. If /markets now returns 200 but the orderbooks call fails, commit the first 300 bytes of the response and the status; I fix the parser from it (path /v1/markets/orderbooks is from the docs, unverified).
