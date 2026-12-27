"""Draft fix checks: time-left fair for WINDOW mention markets (not live; needs Nick's yes)."""
import mm_core as M

D = 86400
assert M.is_window_event('what-will-trump-say-in-november')
assert M.is_window_event('what-will-trump-say-this-week-november-24-30')
assert not M.is_window_event('what-will-jensen-huang-say-during-his-gtc-washington-dc-keynote')
assert not M.is_window_event('what-will-powell-say-at-the-december-press-conference')
q, t0, T = 0.28, 0.0, 30 * D
assert abs(M.time_left_fair(q, t0, T, t0) - q) < 1e-12                     # at listing: frozen q
assert M.time_left_fair(q, t0, T, T) == 0.0                                # at the end: 0
f6h = M.time_left_fair(q, t0, T, T - 6 * 3600)
assert f6h < 0.003, f6h                                                    # 6 h left of 30 days: ~0.27%
assert M.mention_order(f6h, 0.07) is None                                  # the 1 Dec losing take is not made
assert M.mention_order(1 - f6h, 0.85) is not None                          # NO side underpriced at a 0.85 ask (limit 0.897)
mid = M.time_left_fair(q, t0, T, 15 * D)
assert abs(mid - (1 - (1 - q) ** 0.5)) < 1e-12
print('test_mm_timeleft: 9 checks PASS')
