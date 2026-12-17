"""Firefly Pointillism (जुगनू बिंदुवाद) — Procedural Shader & Particle Demo."""
from movipy import Film, cam, ui, fx, seg, eio, eo

STYLE = "firefly-pointillism"
DUR = 14.0
BG, GOLD, MINT, IVORY = "#060b14", "#f5e076", "#5adbb5", "#f8f6e8"

film = Film(title_hi="प्रकाश के कण", title_en="Firefly Pointillism", style=STYLE, dur=DUR)
film.cue(0.3, 4.7, "अंधकार में जुगनुओं की पहली चमक जागती है।", "In darkness, the first firefly swarm awakens.")
film.cue(4.9, 9.3, "कण हवा की धाराओं में लयबद्ध तैरते हैं।", "Luminous particles drift along wind currents.")
film.cue(9.5, 13.7, "सैकड़ों बिंदुओं से एक प्रकाश-चित्र उभरता है।", "Hundreds of points gather into one living picture.")

for idx, p in enumerate(("D4", "F4", "A4", "C5", "A4", "G4", "E4", "D4")):
    film.note(0.3 + idx * 1.65, "santoor", p, dur=1.2, vel=0.72, pan=(-0.3 if idx % 2 else 0.3))
    if idx % 2 == 0:
        film.note(0.3 + idx * 1.65, "tanpura", "D3", dur=2.2, vel=0.45)
film.hit("ding", at=0.4, gain=0.45)
film.hit("whoosh", at=4.8, gain=0.50)
film.hit("ding", at=9.6, gain=0.65)


def draw_swarm(c, lt, sd):
    fx.bg_gradient(c, BG, "#0d1a2d")
    fx.particles(c, lt, count=110, color=GOLD, glow=1.15)
    fx.particles(c, lt * 0.8 + 2.0, count=45, color=MINT, glow=0.85)
    ui.title_card(c, "प्रकाश के कण", "Firefly Pointillism", lt, t0=0.0, t1=4.2, accent=GOLD, bg=BG, ink=IVORY)


def draw_currents(c, lt, sd):
    t = 4.7 + lt
    fx.bg_gradient(c, BG, "#0b2030")
    fx.flow_lines(c, t, count=24, color=MINT, speed=0.65, amp=75.0)
    fx.particles(c, t, count=95, color=GOLD, glow=1.25)
    u = eo(seg(lt, 0.2, 1.4))
    ui.badge(c, "सदिश प्रवाह", "Vector Swarm", c.w * 0.22, c.h * 0.20, accent=MINT, bg=BG, alpha=u, track_id="sw")


def draw_gather(c, lt, sd):
    t = 9.4 + lt
    fx.bg_gradient(c, BG, "#102438")
    fx.particles(c, t, count=130, color=GOLD, glow=1.35)
    u = eio(seg(lt, 0.1, 1.4))
    z = cam.dolly(lt, 0.0, sd, 0.96, 1.06)
    c.circle(c.w * 0.5, c.h * 0.43, 120 * z * c.scale, stroke=GOLD, width=2.5 * c.scale)
    ui.stat_callout(c, "130+", "दीप्त कण सक्रिय", "Active Glow Particles", c.w * 0.5, c.h * 0.43, color=GOLD, alpha=u, track_id="pt")


film.scene("swarm", 4.7, draw_swarm)
film.scene("currents", 4.7, draw_currents)
film.scene("gather", 4.6, draw_gather)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
