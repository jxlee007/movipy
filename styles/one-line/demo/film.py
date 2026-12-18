"""One-line Drawing (एक-रेखा चित्रण) — The Line That Never Lifted: continuous Euler face reveal."""
from movipy import Film, fx, lerp, seg, eo
from movipy.engines import painting_sketch as ps

STYLE = "one-line"
DUR = 18.0
film = Film(title_hi="अटूट रेखा", title_en="The Line That Never Lifted", style=STYLE, dur=DUR, still_t=15.6)

film.cue(0.5, 4.3, "कोरे कागज़ पर कलम का पहला स्पर्श — जो कभी उठती नहीं।", "The nib touches warm paper and never lifts again.")
film.cue(4.7, 9.0, "बचपन की पतंग से साइकिल, और पहले प्रेम की एक लाल मुस्कान।", "A kite becomes spectacles; two profiles meet in one crimson smile.")
film.cue(9.4, 13.6, "एक पल रेखा रुकती है — सन्नाटे में स्याही की बूँद फैलती है।", "For one silent moment the pen stops, and an ink blot blooms.")
film.cue(14.0, 17.8, "कैमरा पीछे हटता है: पूरी कहानी एक बुज़ुर्ग चेहरे की रेखा थी।", "Pulling back reveals the whole life was one portrait all along.")

# Solo cello unbroken line + pen paper texture -> literal silence at 10.6-12.2s -> final hand chime
for t_n, p, d in ((0.4, "D3", 1.8), (2.2, "F3", 1.6), (3.8, "A3", 1.8), (5.6, "G3", 1.6), (7.2, "E3", 1.8), (9.0, "D3", 1.4), (12.4, "A3", 1.8), (14.2, "F3", 1.6), (15.8, "D3", 2.0)):
    film.note(t_n, "pad", p, dur=d, vel=0.68, pan=-0.12)
for k in range(18):
    t_p = 0.5 + k * 0.85
    if 10.4 <= t_p <= 12.2:
        continue
    film.hit("pencil_scratch", at=t_p, gain=0.45, pitch=1.15 - k * 0.02)
film.hit("bell_chime", at=16.2, gain=0.55, f0=880.0, d=1.8)


def render_frame(c, t, ct):
    ps.paper_ground(c, "ol_paper", (244, 239, 228), amp=0.05)
    # Pause path progress cleanly between 10.5s and 12.2s for the ink blot stop!
    if t < 10.5:
        prog = lerp(0.02, 0.72, t / 10.5)
    elif t < 12.2:
        prog = 0.72
    else:
        prog = lerp(0.72, 1.0, eo(seg(t, 12.2, 16.4)))

    # Continuous camera follow -> pull back reveal at t=13.4..16.2
    if t < 4.5:
        zoom, cx, cy = 2.1, lerp(-190, -10, t / 4.5), lerp(-20, -170, t / 4.5)
    elif t < 10.5:
        zoom, cx, cy = 1.85, lerp(-40, 20, (t - 4.5) / 6.0), lerp(-45, 75, (t - 4.5) / 6.0)
    elif t < 13.2:
        zoom, cx, cy = 2.2, 145, -20
    else:
        u = eo(seg(t, 13.2, 15.8))
        zoom, cx, cy = lerp(2.0, 1.0, u), lerp(110, 0, u), lerp(-10, 0, u)

    nx, ny = ps.oneline_continuous_path(c, prog, t, cam_zoom=zoom, cam_cx=cx, cam_cy=cy)
    # Pooling teardrop ink blot during literal stop (10.5..12.2s)
    if 10.5 <= t <= 13.5:
        blot_u = eo(seg(t, 10.5, 11.8)) * (1.0 - seg(t, 12.4, 13.5))
        c.circle(nx, ny + 8 * c.scale * blot_u, 11 * c.scale * blot_u, fill="#1D1A17")
    ta = eo(seg(t, 0.1, 0.4)) * (1.0 - seg(t, 4.1, 4.45))
    if ta > 0.01:
        c.text("अटूट रेखा", c.w * 0.5, c.h * 0.18, size=48, color="#1D1A17", role="hi_serif", bold=True, alpha=ta, track_id="ol_t1", shadow=None)
        c.text("THE LINE THAT NEVER LIFTED", c.w * 0.5, c.h * 0.27, size=22, color="#B3332B", role="mono", bold=True, alpha=ta, track_id="ol_t2", shadow=None)
    fx.post_pass(c, "paper", t=t, grain=0.0)


film.scene("continuous", DUR, render_frame)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
