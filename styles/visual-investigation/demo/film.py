"""Visual Investigation (विज़ुअल इन्वेस्टिगेशन) — Declarative movipy Python demo (vector_print)."""
from movipy import Film, cam, ui, fx, seg, eio, eo
from movipy.presets import get_preset
from movipy.presets.families import render_style_frame

STYLE = "visual-investigation"
P = get_preset(STYLE)
DUR = 18.0

film = Film(title_hi='चार मिनट बत्तीस सेकंड', title_en='The Hindenburg: Four Minutes, 32 Seconds', style=STYLE, dur=DUR)
film.cue(0.4, 5.8, 'विज़ुअल इन्वेस्टिगेशन: संपादन और वृत्तचित्र शैली।', 'Visual Investigation: Edit & Documentary grammar.')
film.cue(6.2, 11.8, 'समाचार, साक्ष्य और मानचित्र एक ही घड़ी पर: पांच स्रोतों से सत्य की खोज।', 'Newsreel, photos, testimony and the 1937 inquiry on one clock: five sources')
film.cue(12.2, 17.6, 'सटीक लय, कैमरा और हिंदी-अंग्रेज़ी शिल्प।', 'Deterministic motion, sound, and bilingual type.')

for idx, pitch in enumerate(("D4", "F#4", "A4", "D5", "A4", "F#4", "E4", "D4")):
    film.note(0.4 + idx * 2.1, P.sound_role, pitch, dur=1.1, vel=0.78, pan=(-0.25 if idx % 2 == 0 else 0.25))
    if idx % 2 == 0:
        film.note(0.4 + idx * 2.1, "bass", "D2", dur=2.0, vel=0.65, pan=0.0)
film.hit("whoosh", at=5.9, gain=0.65)
film.hit("ding", at=12.1, gain=0.60)
film.hit("click", at=17.0, gain=0.55)


def draw_open(c, lt, sd):
    render_style_frame(c, P, lt, DUR)
    z = cam.dolly(lt, 0.0, sd, 1.0, 1.08)
    px, py = cam.pan(lt, 0.0, sd, (-40, 0), (0, 0))
    c.circle(c.w * 0.5 + px * c.scale, c.h * 0.44 + py * c.scale, 18 * z * c.scale, fill=P.accent)
    ui.title_card(c, 'चार मिनट बत्तीस सेकंड', 'The Hindenburg: Four Minutes, 32 Seconds', lt, t0=0.0, t1=sd, accent=P.accent, bg=P.bg, ink=P.fg)


def draw_mid(c, lt, sd):
    render_style_frame(c, P, 6.0 + lt, DUR)
    u = eo(seg(lt, 0.0, 1.0))
    ui.badge(c, P.category_hi, P.category_en, c.w * 0.24, c.h * 0.22, accent=P.accent, bg=P.bg, alpha=u, track_id="cat")
    ui.dial(c, c.w * 0.78, c.h * 0.24, 62 * c.scale, seg(lt, 0.0, sd), f"{int(seg(lt, 0.0, sd) * 100)}%", color=P.accent, bg=P.bg)
    fx.doors_wipe(c, max(0.0, 1.0 - seg(lt, 0.0, 0.45) * 1.4), color=P.bg, border=P.accent)


def draw_end(c, lt, sd):
    render_style_frame(c, P, 12.0 + lt, DUR)
    u = eio(seg(lt, 0.0, 0.9))
    ui.stat_callout(c, f"#{P.num}", P.hi, P.en, c.w * 0.5, c.h * 0.40, color=P.accent, alpha=u, track_id="fin")
    if lt > sd - 0.8:
        fx.doors_wipe(c, seg(lt, sd - 0.8, sd), color=P.bg, border=P.accent)


film.scene("open", 6.0, draw_open)
film.scene("mid", 6.0, draw_mid)
film.scene("end", 6.0, draw_end)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
