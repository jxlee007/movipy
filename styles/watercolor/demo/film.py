"""Watercolor Brush (वॉटरकलर ब्रश) — Follow the Rain: full 113.6s continuous painted field-journal opus."""
from __future__ import annotations

import math

import numpy as np
from PIL import Image, ImageDraw, ImageFilter

from movipy import Film, clamp, eio, eo, hash1, lerp, seg
from movipy.canvas import Canvas
from movipy.engines.watercolor_wash import (
    INK2_RGB,
    INK_RGB,
    _blend_rgba_nb,
    draw_rising_mist_erase,
    draw_wc_stroke,
    get_fibrous_paper,
    paint_paper_ground_buf,
    soft_paper_halo_rect,
    stamp_rgba_sprite,
    wash_blob,
    wash_poly,
    wavy_edge_x_reveal,
)
try:
    from .world import (
        FAR_GROUND_Y,
        MAIN_GROUND_Y,
        MID_GROUND_Y,
        build_flora_spec,
        draw_flora_spec,
        get_flora_sprite,
        render_australia_map,
        sample_zone_at_x,
    )
except ImportError:
    from world import (
        FAR_GROUND_Y,
        MAIN_GROUND_Y,
        MID_GROUND_Y,
        build_flora_spec,
        draw_flora_spec,
        get_flora_sprite,
        render_australia_map,
        sample_zone_at_x,
    )

STYLE = "watercolor"
DUR = 113.6

# Beat grid shared by score and beat-locked kangaroo hops (103.36 BPM -> BEAT = 0.5805s)
BEAT0 = 11.865
BEAT = 0.5805

film = Film(
    title_hi="बारिश के संग",
    title_en="Follow the Rain",
    style=STYLE,
    dur=DUR,
    still_t=68.0,
)

# ---------------------------------------------------------------------------
# 13 STORY CUES (bilingual burned-in paper subtitles + watercolor.srt)
# ---------------------------------------------------------------------------
CUES = (
    (2.3, 6.2, "कोरे कागज़ पर क्षितिज उभरता है — और सिंदूरी सूरज की मुहर लगती है।", "Across cold cotton paper, a horizon brushes in and a vermilion sun stamps the page."),
    (11.4, 16.4, "लाल रेगिस्तान में स्पिनिफ़ेक्स उगता है — सालाना बारिश २५० मिमी से कम।", "In the red ochre desert, spinifex hummocks paint in — annual rain below 250 mm."),
    (17.2, 21.8, "संगीत की हर दूसरी ताल पर कंगारू तपते रेतीले मैदान पार करता है।", "Locked to every second beat, a kangaroo bounds across the arid spinifex dunes."),
    (23.8, 30.8, "मुल्गा की भूरी डालियों पर बूँदें फिसलती हैं — जड़ों तक नमी पहुँचाती हुई।", "Raindrops slip down gnarled mulga bark toward a dashed tap root as 46 budgies chatter."),
    (36.2, 41.8, "बॉक्स वुडलैंड में सालाना वर्षा ६८० मिमी तक चढ़ती है।", "Through the straw-olive Box Woodland, annual rainfall climbs past 680 mm."),
    (42.4, 50.6, "दावानल की लपटें तनों को झुलसाती हैं — और राख से फिर हरी कोपलें फूटती हैं।", "A bushfire front chars trunks to charcoal; from burnt bark, green epicormic shoots regrow."),
    (52.4, 61.6, "धुंध भरी घाटी में १०० मीटर ऊँचा माउंटेन ऐश बादलों तक उठता है।", "Up a mist-veiled gorge, a 100 m Mountain Ash climbs past a perched koala into the canopy."),
    (63.4, 70.0, "उष्णकटिबंधीय वर्षावन अचानक फूट पड़ता है — वर्षा २४०० मिमी के पार।", "Tropical rainforest bursts into leaf in under a second as rainfall crests 2,400 mm."),
    (70.5, 74.2, "तूलिका उठती है — कागज़ी धुंध पूरे परिदृश्य को वापस कोरे पन्ने में धो देती है।", "The brush lifts: double paper mist erases the landscape back to bare cotton sheet."),
    (74.8, 84.8, "तटरेखा उभरती है, पाँच रंग-पट्टियाँ भरती हैं, और हमारी यात्रा का तीर खिंचता है।", "The coastline inks in, five pigment rainfall bands flood the continent, and our walk is traced."),
    (86.2, 92.5, "पचास करोड़ वर्ष पहले नहीं — पाँच करोड़ वर्ष पहले यह पूरा महाद्वीप हरा वन था।", "Rewinding 50 million years ago, Gondwanan rainforest blankets the entire continent in green."),
    (93.5, 102.8, "धीरे-धीरे भीतरी हृदय सूखता है, जंगल किनारे सिमटते हैं — आज का ऑस्ट्रेलिया।", "Time drifts forward to today: forests retreat to the rim while dry fire-belts wake the heart."),
    (104.8, 111.5, "हर तूलिका में जल का माप है — बारिश के संग एक अटूट चित्र-यात्रा।", "Every pigment band remembers the rain — Follow the Rain."),
)
for c_t0, c_t1, c_hi, c_en in CUES:
    film.cue(c_t0, c_t1, c_hi, c_en)


# ---------------------------------------------------------------------------
# ACOUSTIC SCORE (~103.36 BPM, BEAT0=11.865) + SYNCHRONIZED NATURE FOLEY
# ---------------------------------------------------------------------------
def _build_audio_events() -> None:
    for tn, inst, p, dur_n, vel, pan in (
        (0.45, "felt_piano", "D4", 2.4, 0.42, -0.15),
        (1.60, "harp", "A4", 2.8, 0.56, 0.12),
        (3.10, "felt_piano", "F#4", 2.2, 0.48, -0.1),
        (4.80, "woodwind", "E5", 2.8, 0.36, 0.2),
        (6.80, "harp", "D4", 2.4, 0.50, -0.1),
        (8.60, "kalimba", "A4", 1.8, 0.44, 0.15),
        (9.90, "felt_piano", "G4", 2.2, 0.52, 0.0),
    ):
        film.note(tn, inst, p, dur=dur_n, vel=vel, pan=pan)

    chords = (
        ("D3", "A3", "D4", "F#4", "A4"),
        ("B2", "F#3", "B3", "D4", "F#4"),
        ("G2", "D3", "G3", "B3", "D4"),
        ("A2", "E3", "A3", "C#4", "E4"),
    )
    mel_notes = ("F#5", "E5", "D5", "A4", "B4", "D5", "E5", "F#5", "A5", "F#5", "E5", "D5", "B4", "A4", "F#4", "A4")

    b_idx = 0
    while True:
        tb = BEAT0 + b_idx * BEAT
        if tb > 111.5:
            break
        if 70.6 <= tb <= 73.9:
            b_idx += 1
            continue

        bar = (b_idx // 4) % len(chords)
        sub = b_idx % 4
        ch = chords[bar]

        if tb < 23.0:
            if sub == 0:
                film.note(tb, "acoustic_guitar", ch[0], dur=1.9, vel=0.58, pan=-0.2)
            if sub in (0, 2):
                film.note(tb, "kalimba", ch[2 + (sub // 2)], dur=0.85, vel=0.46, pan=0.22)
        elif tb < 37.0:
            film.note(tb, "acoustic_guitar", ch[sub % 4], dur=1.1, vel=0.54, pan=-0.18 if sub % 2 == 0 else 0.16)
            if sub == 0:
                film.note(tb, "woodwind", mel_notes[b_idx % len(mel_notes)], dur=1.5, vel=0.34, pan=0.24)
        elif tb < 51.0:
            if 42.0 <= tb <= 46.5:
                if sub in (0, 2):
                    film.note(tb, "pad", ch[1], dur=1.4, vel=0.48, pan=-0.25)
                    film.note(tb + 0.1, "upright_bass_pizz", ch[0], dur=0.9, vel=0.62, pan=0.0)
            else:
                film.note(tb, "felt_piano", ch[sub % 5], dur=1.35, vel=0.56, pan=-0.12)
                if sub in (1, 3):
                    film.note(tb, "harp", mel_notes[(b_idx + 2) % len(mel_notes)], dur=1.1, vel=0.48, pan=0.22)
        elif tb < 70.6:
            if sub == 0:
                film.note(tb, "pad", ch[0], dur=2.2, vel=0.45, pan=0.0)
                film.note(tb, "harp", ch[1], dur=2.0, vel=0.60, pan=-0.2)
            film.note(tb, "felt_piano", ch[(sub + 1) % 5], dur=1.2, vel=0.52, pan=0.14)
            if tb > 63.0 or sub == 2:
                film.note(tb, "glockenspiel", mel_notes[b_idx % len(mel_notes)], dur=0.75, vel=0.40, pan=-0.24 if sub % 2 else 0.24)
        else:
            if sub == 0:
                film.note(tb, "harp", ch[0], dur=2.3, vel=0.55, pan=-0.15)
                film.note(tb, "felt_piano", ch[3], dur=2.1, vel=0.52, pan=0.18)
            if sub in (0, 2):
                film.note(tb, "kalimba", mel_notes[b_idx % len(mel_notes)], dur=1.1, vel=0.44, pan=0.20 if sub else -0.20)
            if sub == 0 and b_idx % 8 == 0:
                film.note(tb, "woodwind", ch[4], dur=2.2, vel=0.38, pan=-0.1)
        b_idx += 1

    for p, pan_v in (("D3", -0.2), ("A3", 0.1), ("F#4", -0.1), ("D5", 0.2)):
        film.note(109.8, "harp", p, dur=3.5, vel=0.54, pan=pan_v)

    film.hit("brush_rustle", at=0.42, d=1.35, pitch=0.95, gain=0.62, pan=-0.15)
    film.hit("thump", at=1.60, f=78.0, gain=0.72, pan=0.25)
    film.hit("brush_rustle", at=10.2, d=1.6, pitch=1.05, gain=0.65, pan=0.0)
    film.hit("desert_wind", at=11.5, d=7.5, gain=0.36, pan=-0.1)
    film.hit("desert_wind", at=18.2, d=4.5, gain=0.28, pan=0.15)

    for k in range(46):
        ct = 24.5 + k * 0.16 + (hash1(k * 17) - 0.5) * 0.05
        f0 = 2350.0 + (k % 7) * 195.0
        film.hit("budgie_chirp", at=ct, f0=f0, gain=0.22 + (k % 3) * 0.05, pan=lerp(-0.55, 0.55, (k % 9) / 8.0))

    for k in range(14):
        dt = 26.6 + k * 0.36
        film.hit("rain_drop", at=dt, f0=1180.0 + (k % 6) * 165.0, gain=0.52, pan=lerp(-0.2, 0.25, k / 13.0))

    film.hit("fire_crackle", at=42.4, d=4.5, gain=0.68, pan=0.1)
    film.hit("brush_rustle", at=47.0, d=1.2, pitch=1.18, gain=0.45, pan=-0.1)

    film.hit("brush_rustle", at=54.2, d=1.5, pitch=0.88, gain=0.42, pan=0.0)
    film.hit("rain_bed", at=62.5, d=7.8, bright=1.1, gain=0.44, pan=0.0)
    film.hit("whipbird_call", at=64.6, gain=0.72, pan=-0.28)
    film.hit("whipbird_call", at=68.2, gain=0.66, pan=0.32)

    film.hit("mist_swell", at=70.25, d=2.65, gain=0.62, pan=0.0)
    film.silence(72.90, 73.75)

    film.hit("brush_rustle", at=73.9, d=1.8, pitch=1.12, gain=0.50, pan=-0.1)
    film.hit("pencil_scratch", at=83.1, d=1.4, pitch=0.95, gain=0.38, pan=0.15)
    film.hit("fire_crackle", at=95.0, d=4.2, gain=0.22, pan=0.0)


_build_audio_events()


# ---------------------------------------------------------------------------
# CAMERA SPLINE & CENTERED CONTINUOUS BIOME SPECIMENS
# ---------------------------------------------------------------------------

# Note: screen center = cam_x + 960.0 (at 1080p)
_CAM_X_KEYS = (
    (0.0, 400.0),
    (10.3, 400.0),
    (16.5, 1150.0),
    (22.5, 2050.0),
    (31.5, 2650.0),
    (38.0, 4050.0),
    (42.5, 4950.0),
    (47.2, 5580.0),
    (52.0, 6750.0),
    (54.0, 7080.0),
    (61.2, 7160.0),  # Hold during vertical 100m Mountain Ash tilt! (center ~ 8080)
    (65.5, 8380.0),
    (70.5, 9050.0),
    (74.0, 9200.0),
)


def _eval_cam_x(t: float) -> float:
    if t <= _CAM_X_KEYS[0][0]:
        return _CAM_X_KEYS[0][1]
    for i in range(len(_CAM_X_KEYS) - 1):
        t0, x0 = _CAM_X_KEYS[i]
        t1, x1 = _CAM_X_KEYS[i + 1]
        if t <= t1:
            u = (t - t0) / max(1e-5, t1 - t0)
            su = u * u * (3.0 - 2.0 * u)
            return lerp(x0, x1, su)
    return _CAM_X_KEYS[-1][1]


def _eval_cam_y(t: float) -> float:
    """Negative vertical tilt (-960 px at 1080p) up the Mountain Ash trunk (54.2..61.1s)."""
    if t < 54.2 or t > 61.1:
        return 0.0
    if t <= 57.8:
        return -960.0 * eio((t - 54.2) / 3.6)
    if t <= 58.5:
        return -960.0
    return -960.0 * (1.0 - eio((t - 58.5) / 2.4))


def _parallax_sx(wx: float, cam_x: float, par: float, s: float) -> float:
    """Center-anchored parallax so mid-layer flora stays biome-aligned and leaves frame cleanly."""
    return ((wx - cam_x - 960.0) * par + 960.0) * s


def _build_world_flora() -> list[tuple[float, int, str, float, float, int]]:
    items: list[tuple[float, int, str, float, float, int]] = []
    # Zone 1 Red Desert (wx 200..2650): keep kangaroo runway (2150..2720) open spinifex dunes!
    for k in range(16):
        wx = 260.0 + k * 155.0 + (hash1(k * 23) - 0.5) * 60.0
        items.append((wx, 1, "spinifex", 54.0 + (k % 3) * 14.0, 0.022, 10 + k))
    items.append((1360.0, 0, "spinifex", 46.0, 0.015, 45))
    items.append((1920.0, 0, "mulga", 148.0, 0.007, 48))

    # Zone 2 Mulga Scrub (wx 2760..4400)
    for k in range(9):
        wx = 2780.0 + k * 195.0 + (hash1(k * 31 + 9) - 0.5) * 55.0
        if abs(wx - 3420.0) > 130.0:
            items.append((wx, 1 if k % 3 != 1 else 0, "mulga", 172.0 + (k % 4) * 24.0, 0.008, 100 + k))
        if k % 2 == 0:
            items.append((wx + 75.0, 1, "spinifex", 56.0, 0.020, 140 + k))
    # HERO Mulga centered cleanly at wx = 3420!
    items.append((3420.0, 1, "mulga", 275.0, 0.005, 199))

    # Zone 3 Box Woodland & Fire Zone (wx 4400..7000)
    for k in range(13):
        wx = 4460.0 + k * 205.0 + (hash1(k * 17 + 3) - 0.5) * 55.0
        items.append((wx, 1 if k % 3 else 0, "gum", 245.0 + (k % 4) * 40.0, 0.007, 200 + k))
        if k % 3 == 0:
            items.append((wx + 80.0, 1, "fern", 64.0, 0.024, 240 + k))

    # Zone 4 Wet Sclerophyll & Hero 100 m Mountain Ash (wx 7050..8550)
    for k in range(8):
        wx = 7100.0 + k * 180.0
        if abs(wx - 8020.0) > 180.0:
            items.append((wx, 0 if k % 2 else 1, "gum", 300.0 + (k % 3) * 45.0, 0.006, 300 + k))
        items.append((wx + 60.0, 1, "fern", 80.0, 0.024, 330 + k))
    # HERO 100 m Mountain Ash centered at wx = 8020!
    items.append((8020.0, 1, "ash", 1140.0, 0.004, 399))

    # Zone 5 Rainforest Burst (wx 8550..10800)
    for k in range(18):
        wx = 8580.0 + k * 125.0 + (hash1(k * 13 + 7) - 0.5) * 35.0
        kind = ("palm", "fern", "gum")[k % 3]
        ht = 295.0 if kind == "palm" else (98.0 if kind == "fern" else 340.0)
        items.append((wx, 1 if k % 3 else 0, kind, ht, 0.016 if kind == "fern" else 0.007, 500 + k))
    return sorted(items, key=lambda x: (x[1], x[0]))


WORLD_FLORA = _build_world_flora()


# ---------------------------------------------------------------------------
# WET-ON-WET HALF-RES BACKDROP WASHES + HAND-PAINTED FAUNA
# ---------------------------------------------------------------------------

def _paint_world_washes_halfres(
    dst_rgb: np.ndarray,
    cam_x: float,
    cam_y: float,
    t: float,
    z: dict,
    fire_front_wx: float,
) -> None:
    """Paint sky, soft clouds, hills, mist, and sloping ground at 0.5x + soft blur for authentic wet bleed + 4x speed."""
    h, w, _ = dst_rgb.shape
    hw, hh = max(160, w // 2), max(90, h // 2)
    hs = min(hw / 1920.0, hh / 1080.0)
    # Note hs is 0.5 * s (so coordinates in half-res use hs = s * 0.5!)
    im = Image.new("RGBA", (hw, hh), (0, 0, 0, 0))
    dr = ImageDraw.Draw(im)

    # 1. Soft Sky Wash
    sky_bot_y = hh * 0.65 - cam_y * 0.25 * hs
    wash_poly(dr, [(-20, -600 * hs), (hw + 20, -600 * hs), (hw + 20, sky_bot_y), (-20, sky_bot_y)], z["sky"], alpha=0.58, jitter=6.0, scale=hs, seed=11, edge_pool=False)

    # Drifting soft scalloped cumulus clouds
    for ck in range(9):
        cx = ((ck * 460.0 - cam_x * 0.20 - t * 6.0) % (w / (hs * 2.0) + 640.0) - 240.0) * hs
        cy = (145.0 + (ck % 3) * 85.0 - 440.0 * (ck % 2) * 0.65) * hs - cam_y * 0.22 * hs
        if -180 * hs < cx < hw + 180 * hs and -160 * hs < cy < hh * 0.65:
            wash_blob(dr, cx, cy, 140 * hs, 44 * hs, (251, 247, 238), alpha=0.50, lobes=11, scale=hs, seed=30 + ck, edge_pool=False)

    # 2. Far Ridge Hills (parallax 0.25)
    far_y = FAR_GROUND_Y * hs - cam_y * 0.35 * hs
    far_pts: list[tuple[float, float]] = [(-20, far_y + 720 * hs)]
    for k in range(15):
        sx = (k / 14.0) * (hw + 40) - 20
        wx_far = sx / max(0.1, hs) + cam_x * 0.25
        ridge = math.sin(wx_far * 0.0028) * 65.0 + math.cos(wx_far * 0.0061 + 1.2) * 32.0
        far_pts.append((sx, far_y - (45.0 + ridge) * hs))
    far_pts.append((hw + 20, far_y + 720 * hs))
    wash_poly(dr, far_pts, z["hill"], alpha=0.62, jitter=7.0, scale=hs, seed=51)

    # Wet Zone Floating Mist Band 1
    mist_w = clamp((cam_x - 5800.0) / 1400.0)
    if mist_w > 0.04:
        my = far_y + 18 * hs
        m_pts = [(-15, my + 85 * hs)] + [((k / 8.0) * (hw + 30) - 15, my + math.sin(k + t * 0.45) * 18 * hs) for k in range(9)] + [(hw + 15, my + 85 * hs)]
        wash_poly(dr, m_pts, (241, 233, 218), alpha=0.48 * mist_w, jitter=6.0, scale=hs, seed=65, edge_pool=False)

    # 3. Mid Hills (parallax 0.55)
    mid_y = MID_GROUND_Y * hs - cam_y * 0.60 * hs
    mid_pts: list[tuple[float, float]] = [(-20, mid_y + 680 * hs)]
    for k in range(17):
        sx = (k / 16.0) * (hw + 40) - 20
        wx_mid = sx / max(0.1, hs) + cam_x * 0.55
        ridge = math.sin(wx_mid * 0.0042 + 0.7) * 42.0 + math.cos(wx_mid * 0.0095) * 18.0
        mid_pts.append((sx, mid_y - (25.0 + ridge) * hs))
    mid_pts.append((hw + 20, mid_y + 680 * hs))
    wash_poly(dr, mid_pts, z["mid"], alpha=0.70, jitter=5.5, scale=hs, seed=71)

    # 4. Main Sloping Foreground Ground Wash (parallax 1.0)
    gnd_y = MAIN_GROUND_Y * hs - cam_y * 1.0 * hs
    if gnd_y < hh + 120 * hs:
        g_pts: list[tuple[float, float]] = [(-20, hh + 120 * hs)]
        for k in range(17):
            sx = (k / 16.0) * (hw + 40) - 20
            wx_g = sx / max(0.1, hs) + cam_x
            und = math.sin(wx_g * 0.0052) * 14.0 + math.cos(wx_g * 0.014) * 6.0
            g_pts.append((sx, gnd_y + und * hs))
        g_pts.append((hw + 20, hh + 120 * hs))
        wash_poly(dr, g_pts, z["gnd"], alpha=0.74, jitter=4.0, scale=hs, seed=81)

        # Organic wavy scorched-earth wash behind active/passed fire front (no hard vertical box!)
        if fire_front_wx > 5300.0:
            x_ash0 = (5300.0 - cam_x) * hs
            x_ash1 = (min(6900.0, fire_front_wx) - cam_x) * hs
            if x_ash1 > 0 and x_ash0 < hw:
                ash_a = clamp(1.0 - seg(t, 47.2, 51.5) * 0.35)
                xa0 = max(-20.0, x_ash0)
                xa1 = min(hw + 20.0, x_ash1)
                ash_pts: list[tuple[float, float]] = []
                # Undulating ground crest left -> right
                for k in range(9):
                    ux = lerp(xa0, xa1, k / 8.0)
                    wx_a = ux / max(0.1, hs) + cam_x
                    und = math.sin(wx_a * 0.0052) * 14.0 + math.cos(wx_a * 0.014) * 6.0
                    ash_pts.append((ux, gnd_y + (und - 4.0) * hs))
                # Wavy ragged right fire-front edge down to bottom
                for rk in range(6):
                    vy = lerp(gnd_y, hh + 30.0 * hs, rk / 5.0)
                    rag = math.sin(rk * 1.9 + t * 2.5) * 32.0 * hs if x_ash1 < hw + 10 else 0.0
                    ash_pts.append((xa1 + rag, vy))
                ash_pts.append((xa0, hh + 30.0 * hs))
                wash_poly(dr, ash_pts, (46, 39, 34), alpha=0.58 * ash_a, jitter=6.0, scale=hs, seed=88, edge_pool=False)

    # Gentle wet-in-wet bleed blur and upsample 2x to canvas!
    im_soft = im.filter(ImageFilter.GaussianBlur(radius=1.3)).resize((w, h), Image.Resampling.BILINEAR)
    _blend_rgba_nb(dst_rgb[:, :, :3], np.asarray(im_soft, dtype=np.uint8), 0, 0, 1.0)


def _draw_flora_layer(
    dst_rgb: np.ndarray,
    ov_dr: ImageDraw.ImageDraw,
    layer_id: int,
    cam_x: float,
    cam_y: float,
    t: float,
    rev_x: float,
    fire_front_wx: float,
) -> bool:
    """Draw flora layer; returns True if ov_dr received live unpainted brush strokes."""
    h, w, _ = dst_rgb.shape
    s = min(w / 1920.0, h / 1080.0)
    par = 0.55 if layer_id == 0 else 1.00
    lscale = (0.64 if layer_id == 0 else 1.00) * s
    base_gy = MID_GROUND_Y if layer_id == 0 else MAIN_GROUND_Y
    burst_p = eo(seg(t, 64.2, 65.1))
    drew_live = False

    for wx, lyr, kind, ht, sway_amp, seed in WORLD_FLORA:
        if lyr != layer_id:
            continue
        sx = _parallax_sx(wx, cam_x, par, s)
        if sx < -440 * s or sx > w + 440 * s:
            continue

        if t < 13.6:
            p_prog = clamp((rev_x - sx) / (360.0 * s * max(0.55, par)))
        elif wx >= 8550.0:
            delay = (seed % 7) * 0.04
            p_prog = clamp((burst_p - delay) / max(0.35, 1.0 - delay))
        else:
            p_prog = clamp((w - sx + 120.0 * s) / (380.0 * s))
            if kind == "ash":
                p_prog = clamp((w - sx + 260.0 * s) / (320.0 * s))

        if p_prog <= 0.02:
            continue

        und = math.sin(wx * 0.0052) * 14.0 if layer_id == 1 else math.sin(wx * 0.0042) * 20.0
        sy_root = (base_gy + und) * s - cam_y * par * s

        burnt_mix = 0.0
        if 5300.0 <= wx <= 6900.0 and kind == "gum":
            burnt_mix = clamp((fire_front_wx - wx + 60.0) / 140.0)

        sway = sway_amp * (math.sin(1.15 * t + seed) + 0.4 * math.sin(2.7 * t + 2.0 * seed)) if p_prog >= 0.98 else 0.0

        if p_prog < 0.985:
            strokes, blobs, lw, lh, ax_f = build_flora_spec(kind, ht, seed=seed % 13 + 1, burnt=False)
            ox = sx - lw * ax_f * lscale
            oy = sy_root - (lh - 14.0) * lscale
            draw_flora_spec(ov_dr, strokes, blobs, progress=p_prog, scale=lscale, offset_x=ox, offset_y=oy)
            drew_live = True
        else:
            if burnt_mix < 0.98:
                sp, pw, ph = get_flora_sprite(kind, ht, seed, burnt=False, scale=lscale)
                stamp_rgba_sprite(dst_rgb, sp, int(round(sx - pw * 0.5)), int(round(sy_root - ph + 16.0 * lscale)), alpha=1.0 - burnt_mix, skew_x=sway)
            if burnt_mix > 0.02:
                sp_b, pw_b, ph_b = get_flora_sprite(kind, ht, seed, burnt=True, scale=lscale)
                stamp_rgba_sprite(dst_rgb, sp_b, int(round(sx - pw_b * 0.5)), int(round(sy_root - ph_b + 16.0 * lscale)), alpha=burnt_mix, skew_x=sway * 0.4)

                # Green epicormic shoots sprouting back out of charred bark (46.8..50.8s)!
                shoot_p = eo(seg(t, 46.8, 50.6))
                if shoot_p > 0.02:
                    drew_live = True
                    for ek in range(5):
                        ex = sx + (ek - 2) * 16 * lscale
                        ey = sy_root - ht * (0.34 + 0.10 * ek) * lscale
                        wash_blob(
                            ov_dr,
                            ex + (ek % 2 * 2 - 1) * 14 * lscale,
                            ey - 6 * lscale,
                            16 * lscale * shoot_p,
                            10 * lscale * shoot_p,
                            (118, 158, 86),
                            alpha=0.78 * shoot_p,
                            lobes=8,
                            scale=lscale,
                            seed=910 + seed + ek,
                        )
    return drew_live


def _draw_fauna_and_events(
    ov_dr: ImageDraw.ImageDraw,
    w: int,
    h: int,
    s: float,
    cam_x: float,
    cam_y: float,
    t: float,
    fire_front_wx: float,
) -> bool:
    """Fauna sprites & painted events; returns True if ov_dr received anything."""
    drew = False

    # 1. BEAT-LOCKED KANGAROO HOPPING (14.2 .. 22.0s, centered near x~48% at 18.5s!)
    if 14.0 <= t <= 22.2:
        drew = True
        wx_k = lerp(1880.0, 3080.0, clamp((t - 14.2) / 7.8))
        sx = (wx_k - cam_x) * s
        hop_u = max(0.0, (t - BEAT0) / (2.0 * BEAT)) % 1.0
        arc = math.sin(hop_u * math.pi)
        sy = (MAIN_GROUND_Y + 4.0) * s - arc * 72.0 * s - cam_y * s
        if -160 * s < sx < w + 160 * s:
            # Ground shadow wash beneath arc
            sh_a = clamp(0.28 * (1.0 - arc * 0.65))
            wash_blob(ov_dr, sx, MAIN_GROUND_Y * s + 8 * s - cam_y * s, 46 * s, 10 * s, (90, 56, 42), alpha=sh_a, lobes=8, scale=s, seed=699, edge_pool=False)
            # Counterbalanced sweeping tail + muscular body + hind leg + head/ears
            draw_wc_stroke(ov_dr, [(sx - 84 * s, sy + 20 * s), (sx - 38 * s, sy + 10 * s), (sx - 8 * s, sy - 6 * s)], 16.0, (148, 76, 46), alpha=0.86, profile="trunk", bristles=3, scale=s, seed=700)
            draw_wc_stroke(ov_dr, [(sx - 12 * s, sy - 4 * s), (sx + 10 * s, sy - 24 * s), (sx + 28 * s, sy - 44 * s)], 24.0, (162, 86, 52), alpha=0.88, profile="brush", bristles=3, scale=s, seed=701)
            draw_wc_stroke(ov_dr, [(sx + 24 * s, sy - 44 * s), (sx + 44 * s, sy - 58 * s), (sx + 58 * s, sy - 54 * s)], 12.0, (168, 92, 58), alpha=0.88, profile="brush", bristles=2, scale=s, seed=702)
            # Upright alert kangaroo ears
            draw_wc_stroke(ov_dr, [(sx + 34 * s, sy - 56 * s), (sx + 28 * s, sy - 76 * s)], 5.5, INK2_RGB, alpha=0.82, profile="tip", bristles=1, scale=s, seed=703)
            draw_wc_stroke(ov_dr, [(sx + 40 * s, sy - 56 * s), (sx + 38 * s, sy - 74 * s)], 5.0, INK2_RGB, alpha=0.78, profile="tip", bristles=1, scale=s, seed=704)
            # Bent springy hind leg + foot
            kick = (arc - 0.35) * 14.0 * s
            draw_wc_stroke(ov_dr, [(sx - 4 * s, sy - 6 * s), (sx - 14 * s, sy + 18 * s + kick), (sx + 18 * s, sy + 24 * s + kick)], 9.5, (118, 60, 38), alpha=0.84, profile="trunk", bristles=2, scale=s, seed=705)

    # 2. HERO MULGA RAINDROPS + WET ROOT BLOOM + DASHED TAP ROOT (26.0 .. 35.5s at wx = 3420)
    if 26.0 <= t <= 35.5:
        hx = (3420.0 - cam_x) * s
        hy = MAIN_GROUND_Y * s - cam_y * s
        if -240 * s < hx < w + 240 * s:
            drew = True
            for k in range(14):
                dt = t - (26.6 + k * 0.36)
                if 0.0 <= dt <= 1.25:
                    u = dt / 1.25
                    ox = ((k % 5) - 2) * 44.0 * s
                    if u < 0.45:
                        ru = u / 0.45
                        dx = hx + ox
                        dy = lerp(hy - 320.0 * s, hy - 180.0 * s, ru)
                    else:
                        su = (u - 0.45) / 0.55
                        dx = hx + lerp(ox, 0.0, su)
                        dy = lerp(hy - 180.0 * s, hy + 12.0 * s, su)
                    draw_wc_stroke(ov_dr, [(dx, dy - 22 * s), (dx, dy)], 5.5, (54, 122, 174), alpha=0.90, profile="tip", bristles=1, scale=s, seed=820 + k)
            root_p = eo(seg(t, 27.6, 32.5))
            if root_p > 0.02:
                wash_blob(ov_dr, hx, hy + 22 * s, 72 * s * root_p, 22 * s * root_p, (63, 127, 168), alpha=0.40 * root_p, lobes=10, scale=s, seed=840, edge_pool=False)
                n_dashes = int(11 * root_p)
                for rk in range(n_dashes):
                    ry0 = hy + (16.0 + rk * 15.0) * s
                    rx0 = hx + math.sin(rk * 1.1) * 12.0 * s
                    draw_wc_stroke(ov_dr, [(rx0, ry0), (rx0 + math.cos(rk) * 6 * s, ry0 + 10 * s)], 4.5, (52, 114, 162), alpha=0.82, profile="even", bristles=1, scale=s, seed=850 + rk)

    # 3. BUDGIE FLOCK FLUTTERING OVER CREEK (24.4 .. 32.4s)
    if 24.4 <= t <= 32.4:
        drew = True
        for bk in range(8):
            bx = ((2650.0 + bk * 88.0 + (t - 24.4) * 135.0) - cam_x) * s
            by = (390.0 + math.sin(t * 5.2 + bk * 1.3) * 28.0 + (bk % 3) * 22.0) * s - cam_y * s
            if -60 * s < bx < w + 60 * s:
                wing = math.sin(t * 22.0 + bk * 1.7) * 13.0 * s
                draw_wc_stroke(ov_dr, [(bx - 14 * s, by - wing), (bx, by + 2 * s), (bx + 14 * s, by - wing)], 5.2, (112, 166, 68), alpha=0.86, profile="leaf", bristles=1, scale=s, seed=870 + bk)

    # 4. CURVED BILLOWING BUSHFIRE FLAME FRONT (5300 -> 6820 px over 42.5 .. 46.2s)
    if 42.3 <= t <= 46.8:
        fx = (fire_front_wx - cam_x) * s
        fy = MAIN_GROUND_Y * s - cam_y * s
        fade = 1.0 - seg(t, 45.8, 46.8)
        if -240 * s < fx < w + 240 * s and fade > 0.02:
            drew = True
            # Soft amber heat halo wash
            wash_blob(ov_dr, fx, fy - 58 * s, 145 * s, 72 * s, (236, 132, 44), alpha=0.34 * fade, lobes=12, scale=s, seed=888, edge_pool=False)
            for fk in range(12):
                lx = fx + (fk - 5.5) * 26.0 * s
                fh = (82.0 + 78.0 * (0.5 + 0.5 * math.sin(t * 14.0 + fk * 1.9))) * s * fade
                sw = math.sin(t * 9.0 + fk * 1.3) * 22.0 * s
                col = (214, 68, 32) if fk % 2 == 0 else (242, 152, 44)
                # S-curved billowing flame tongue (4-point spline!)
                pts = [
                    (lx, fy + 10 * s),
                    (lx - sw * 0.4, fy - fh * 0.34),
                    (lx + sw * 0.7, fy - fh * 0.68),
                    (lx + sw * 0.2, fy - fh),
                ]
                draw_wc_stroke(ov_dr, pts, 24.0, col, alpha=0.72 * fade, profile="tip", bristles=3, scale=s, seed=890 + fk)

    # 5. MOUNTAIN ASH 100m DIMENSION LINE + PERCHED KOALA (52.0 .. 62.5s at wx = 8020)
    if 52.0 <= t <= 62.5:
        drew = True
        ax = (8020.0 - cam_x) * s
        ay_bot = MAIN_GROUND_Y * s - cam_y * s
        # Koala tucked onto mid-trunk bough fork near y_world = MAIN_GROUND_Y - 650 (visible mid-tilt!)
        ky = (MAIN_GROUND_Y - 650.0) * s - cam_y * s
        kx = ax - 48.0 * s
        if -120 * s < kx < w + 120 * s and -100 * s < ky < h + 100 * s:
            wash_blob(ov_dr, kx, ky + 4 * s, 22 * s, 26 * s, (132, 134, 130), alpha=0.88, lobes=10, scale=s, seed=920, edge_pool=True)
            wash_blob(ov_dr, kx - 4 * s, ky - 24 * s, 16 * s, 15 * s, (148, 150, 146), alpha=0.90, lobes=10, scale=s, seed=921, edge_pool=True)
            # Round koala ears + dark nose dot
            wash_blob(ov_dr, kx - 18 * s, ky - 32 * s, 7 * s, 7 * s, (124, 126, 122), alpha=0.86, lobes=8, scale=s, seed=922, edge_pool=False)
            wash_blob(ov_dr, kx + 10 * s, ky - 32 * s, 7 * s, 7 * s, (124, 126, 122), alpha=0.86, lobes=8, scale=s, seed=923, edge_pool=False)
            wash_blob(ov_dr, kx - 6 * s, ky - 22 * s, 3.5 * s, 4.5 * s, INK_RGB, alpha=0.88, lobes=6, scale=s, seed=924, edge_pool=False)

        # Dimension ruler rising during tilt up (54.4..61.2s)
        dim_p = eo(seg(t, 54.4, 57.6)) * (1.0 - seg(t, 60.2, 61.2))
        if dim_p > 0.02:
            rx = ax + 165.0 * s
            y_top_tgt = (MAIN_GROUND_Y - 1060.0) * s - cam_y * s
            y_cur = lerp(ay_bot, y_top_tgt, dim_p)
            draw_wc_stroke(ov_dr, [(rx, ay_bot), (rx, y_cur)], 2.8, INK_RGB, alpha=0.82, profile="even", bristles=1, scale=s, seed=930)
            draw_wc_stroke(ov_dr, [(rx - 14 * s, ay_bot), (rx + 14 * s, ay_bot)], 2.4, INK_RGB, alpha=0.82, profile="even", bristles=1, scale=s, seed=931)
            for tk in range(1, 5):
                ytk = lerp(ay_bot, y_top_tgt, tk / 5.0)
                if ytk >= y_cur and -20 < ytk < h + 20:
                    draw_wc_stroke(ov_dr, [(rx - 8 * s, ytk), (rx + 8 * s, ytk)], 2.0, INK_RGB, alpha=0.65, profile="even", bristles=1, scale=s, seed=933 + tk)
            if dim_p > 0.90:
                draw_wc_stroke(ov_dr, [(rx - 14 * s, y_top_tgt), (rx + 14 * s, y_top_tgt)], 2.4, INK_RGB, alpha=0.82, profile="even", bristles=1, scale=s, seed=932)

    # 6. RAINFOREST CASSOWARY + FALLING RAIN STREAKS (63.2 .. 70.4s)
    if 63.2 <= t <= 70.4:
        drew = True
        cx_c = ((9350.0 + (t - 63.2) * 42.0) - cam_x) * s
        cy_c = MAIN_GROUND_Y * s - cam_y * s
        if -120 * s < cx_c < w + 120 * s:
            wash_blob(ov_dr, cx_c, cy_c - 48 * s, 28 * s, 20 * s, (26, 28, 34), alpha=0.90, lobes=10, scale=s, seed=940, edge_pool=True)
            draw_wc_stroke(ov_dr, [(cx_c + 16 * s, cy_c - 52 * s), (cx_c + 22 * s, cy_c - 84 * s)], 10.5, (42, 92, 168), alpha=0.90, profile="even", bristles=1, scale=s, seed=941)
            draw_wc_stroke(ov_dr, [(cx_c + 20 * s, cy_c - 86 * s), (cx_c + 28 * s, cy_c - 102 * s)], 9.5, (124, 102, 74), alpha=0.88, profile="tip", bristles=1, scale=s, seed=942)
            for lk in (-6.0, 8.0):
                draw_wc_stroke(ov_dr, [(cx_c + lk * s, cy_c - 32 * s), (cx_c + lk * s, cy_c + 4 * s)], 5.0, INK_RGB, alpha=0.84, profile="even", bristles=1, scale=s, seed=945 + int(lk))

        rain_a = eo(seg(t, 63.0, 64.5)) * (1.0 - seg(t, 70.0, 70.5))
        for rk in range(28):
            rx = ((rk * 197.0 + t * 85.0) % (w / s + 60.0) - 30.0) * s
            ry = ((rk * 143.0 + t * 620.0) % (h / s + 60.0) - 30.0) * s
            draw_wc_stroke(ov_dr, [(rx, ry), (rx - 8 * s, ry + 34 * s)], 2.2, (58, 122, 168), alpha=0.52 * rain_a, profile="tip", bristles=1, scale=s, seed=960 + rk)

    return drew


def _draw_hud_and_notes(
    c: Canvas,
    t: float,
    cam_x: float,
    cam_y: float,
    z: dict,
    hud_alpha: float,
) -> None:
    """Draw top-left biome swatch card, top-right log rainfall gauge, growing hand specimen notes, and 100m text."""
    s = c.scale
    if hud_alpha > 0.02:
        bx, by = 52 * s, 44 * s
        soft_paper_halo_rect(c, bx + 148 * s, by + 33 * s, 316 * s, 82 * s, alpha=0.82 * hud_alpha, radius=10.0)
        c.rect(bx, by + 6 * s, 26 * s, 54 * s, fill=z["swatch"], radius=3 * s)
        c.text(f"0{z['idx']} / 05", bx + 38 * s, by + 10 * s, size=15, color="#5C4D40", role="mono", bold=True, alpha=hud_alpha, shadow=None, align="left")
        c.text(z["name"], bx + 38 * s, by + 32 * s, size=29, color="#2B2520", role="en_serif", bold=True, alpha=hud_alpha, shadow=None, align="left")
        c.text(z["sub"], bx + 38 * s, by + 60 * s, size=16, color="#5C4D40", role="en_serif_italic", bold=False, alpha=hud_alpha * 0.9, shadow=None, align="left")

        gx, gy = c.w - 340 * s, 44 * s
        soft_paper_halo_rect(c, gx + 135 * s, gy + 33 * s, 302 * s, 82 * s, alpha=0.82 * hud_alpha, radius=10.0)
        c.text("ANNUAL RAINFALL", gx, gy + 10 * s, size=14, color="#5C4D40", role="mono", bold=True, alpha=hud_alpha, shadow=None, align="left")
        mm_val = int(round(z["mm_f"]))
        lbl = f"< {mm_val} mm" if mm_val < 250 else (f"> {mm_val:,} mm" if mm_val > 2400 else f"≈ {mm_val:,} mm")
        c.text(lbl, gx, gy + 35 * s, size=31, color="#2B2520", role="en_serif", bold=True, alpha=hud_alpha, shadow=None, align="left")
        bar_w = 270 * s
        bar_y = gy + 64 * s
        u_log = clamp((math.log10(max(100.0, float(mm_val))) - 2.0) / (math.log10(4000.0) - 2.0))
        c.rect(gx, bar_y, bar_w, 5 * s, fill=(61, 49, 41, int(65 * hud_alpha)), radius=2.5 * s)
        c.rect(gx, bar_y, max(8 * s, bar_w * u_log), 5 * s, fill=(63, 127, 168, int(220 * hud_alpha)), radius=2.5 * s)
        mx = gx + bar_w * u_log
        c.circle(mx, bar_y + 2.5 * s, 6.5 * s, fill=(63, 127, 168, int(240 * hud_alpha)))

    # Centered specimen notes anchored to hero world specimens!
    specs = (
        (13.2, 17.5, 1450.0, MAIN_GROUND_Y - 35.0, 90.0, -145.0, "spinifex · Triodia"),
        (24.8, 34.5, 3420.0, MAIN_GROUND_Y - 210.0, -145.0, -125.0, "mulga · Acacia aneura"),
        (37.5, 43.0, 4980.0, MAIN_GROUND_Y - 190.0, 105.0, -110.0, "box gum · Eucalyptus"),
        (54.8, 61.2, 8020.0, MAIN_GROUND_Y - 1020.0, -210.0, -28.0, "mountain ash · E. regnans"),
        (65.2, 70.1, 9480.0, MAIN_GROUND_Y - 220.0, -140.0, -135.0, "rainforest · > 2,400 mm"),
    )
    for t0, t1, wx, wy, dx, dy, label in specs:
        if t0 <= t <= t1:
            p_in = eo(seg(t, t0, t0 + 0.85)) * (1.0 - seg(t, t1 - 0.55, t1))
            sx = (wx - cam_x) * s
            sy = wy * s - cam_y * s
            ex = sx + dx * s
            ey = sy + dy * s
            if 180 * s < ex < c.w - 180 * s and 100 * s < ey < c.h - 140 * s and p_in > 0.03:
                lp_u = clamp(p_in * 1.4)
                c.line(sx, sy, lerp(sx, ex, lp_u), lerp(sy, ey, lp_u), color=(43, 37, 32, int(210 * p_in)), width=1.8 * s)
                if p_in > 0.35:
                    ta = clamp((p_in - 0.35) / 0.65)
                    soft_paper_halo_rect(c, ex, ey - 18 * s, 270 * s, 34 * s, alpha=0.76 * ta, radius=12.0)
                    c.text(label, ex, ey - 20 * s, size=24, color="#2B2520", role="en_serif_italic", bold=False, alpha=ta, shadow=None)

    # Dimension label "≈ 100 m" positioned next to top bracket of Mountain Ash ruler!
    if 55.2 <= t <= 61.0:
        ax = (8020.0 - cam_x) * s + 185 * s
        ry_top = (MAIN_GROUND_Y - 1030.0) * s - cam_y * s
        da = eo(seg(t, 55.2, 56.2)) * (1.0 - seg(t, 60.0, 61.0))
        if 80 * s < ax < c.w - 130 * s and 120 * s < ry_top < c.h - 150 * s and da > 0.03:
            soft_paper_halo_rect(c, ax + 55 * s, ry_top, 130 * s, 34 * s, alpha=0.75 * da, radius=10.0)
            c.text("≈ 100 m", ax, ry_top, size=25, color="#2B2520", role="mono", bold=True, alpha=da, shadow=None, align="left")


# ---------------------------------------------------------------------------
# MAIN FRAME ENTRYPOINT (pure function of t)
# ---------------------------------------------------------------------------

def render_watercolor_film(c: Canvas, t: float, dur: float = DUR) -> None:
    s = c.scale
    paper_rgb = get_fibrous_paper(c.w, c.h, seed=101)
    paint_paper_ground_buf(c.buf, seed=101)
    c.buf[:, :, 3] = 255

    # BRANCH A: OPENING ON COLD PAPER -> LANDSCAPE WALK -> MIST ERASE (0.0 .. 73.7s)
    if t < 73.7:
        cam_x = _eval_cam_x(t)
        cam_y = _eval_cam_y(t)
        z = sample_zone_at_x(cam_x + 960.0)
        rev_x = lerp(-300.0 * s, c.w + 260.0 * s, eio(seg(t, 10.1, 13.4))) if t >= 10.1 else -320.0 * s
        fire_front_wx = lerp(5300.0, 6820.0, eo(seg(t, 42.5, 46.2))) if t >= 42.5 else 0.0

        if t >= 10.1:
            _paint_world_washes_halfres(c.buf, cam_x, cam_y, t, z, fire_front_wx)

            ov_mid = Image.new("RGBA", (c.w, c.h), (0, 0, 0, 0))
            if _draw_flora_layer(c.buf, ImageDraw.Draw(ov_mid), 0, cam_x, cam_y, t, rev_x, fire_front_wx):
                _blend_rgba_nb(c.buf[:, :, :3], np.asarray(ov_mid, dtype=np.uint8), 0, 0, 1.0)

            mist2 = clamp((cam_x - 6600.0) / 1200.0)
            if mist2 > 0.04:
                ov_m2 = Image.new("RGBA", (c.w // 2, c.h // 2), (0, 0, 0, 0))
                md2 = ImageDraw.Draw(ov_m2)
                hs = s * 0.5
                my2 = (MID_GROUND_Y + 25.0) * hs - cam_y * 0.78 * hs
                wash_poly(md2, [(-10, my2 + 55 * hs), (c.w * 0.5 + 10, my2 - 12 * hs), (c.w * 0.5 + 10, my2 + 85 * hs), (-10, my2 + 85 * hs)], (241, 233, 218), alpha=0.42 * mist2, jitter=7.0, scale=hs, seed=69, edge_pool=False)
                ov_m2_up = ov_m2.resize((c.w, c.h), Image.Resampling.BILINEAR)
                _blend_rgba_nb(c.buf[:, :, :3], np.asarray(ov_m2_up, dtype=np.uint8), 0, 0, 1.0)

            ov_main = Image.new("RGBA", (c.w, c.h), (0, 0, 0, 0))
            main_dr = ImageDraw.Draw(ov_main)
            drew1 = _draw_flora_layer(c.buf, main_dr, 1, cam_x, cam_y, t, rev_x, fire_front_wx)
            drew2 = _draw_fauna_and_events(main_dr, c.w, c.h, s, cam_x, cam_y, t, fire_front_wx)
            if drew1 or drew2:
                _blend_rgba_nb(c.buf[:, :, :3], np.asarray(ov_main, dtype=np.uint8), 0, 0, 1.0)

            if t < 13.5:
                wavy_edge_x_reveal(c.buf[:, :, :3], paper_rgb, rev_x, t, scale=s)

            if t >= 70.3:
                mist_p = eio(seg(t, 70.3, 73.6))
                draw_rising_mist_erase(c.buf[:, :, :3], paper_rgb, mist_p, t, scale=s)

            c._buf_dirty = True

            hud_a = eo(seg(t, 11.2, 12.6)) * (1.0 - seg(t, 69.8, 71.2))
            if hud_a > 0.01:
                _draw_hud_and_notes(c, t, cam_x, cam_y, z, hud_a)
        else:
            c._buf_dirty = True

        # Opening Title Elements (Horizon brush + Vermilion Seal Sun + Title)
        if t < 11.0:
            open_fade = 1.0 - seg(t, 9.4, 10.9)
            ov_open = Image.new("RGBA", (c.w, c.h), (0, 0, 0, 0))
            odr = ImageDraw.Draw(ov_open)

            hp_u = eo(seg(t, 0.4, 1.8))
            if hp_u > 0.01 and t < 10.8:
                draw_wc_stroke(
                    odr,
                    [(c.w * 0.14, c.h * 0.62), (c.w * 0.50, c.h * 0.612), (c.w * 0.86, c.h * 0.622)],
                    6.0,
                    INK2_RGB,
                    alpha=0.72 * open_fade,
                    profile="brush",
                    bristles=4,
                    progress=hp_u,
                    scale=1.0,
                    seed=21,
                )

            if t >= 1.55:
                sp_u = eo(seg(t, 1.55, 1.82))
                sx, sy = c.w * 0.72, c.h * 0.28
                sr = 58.0 * s * (1.08 - 0.08 * sp_u)
                sun_pts = [(sx + math.cos(a) * sr, sy + math.sin(a) * sr) for a in [k * math.tau / 18.0 for k in range(18)]]
                wash_poly(odr, sun_pts, (207, 79, 44), alpha=0.84 * sp_u * open_fade, jitter=2.2, scale=s, seed=25)
                for b in range(7):
                    by_b = sy - sr * 0.68 + b * (sr * 0.22)
                    bw_b = math.sqrt(max(0.0, sr * sr - (by_b - sy) ** 2)) * 0.92
                    draw_wc_stroke(odr, [(sx - bw_b, by_b), (sx + bw_b, by_b)], 3.8, (184, 64, 31), alpha=0.76 * sp_u * open_fade, profile="even", bristles=2, scale=1.0, seed=30 + b)

            _blend_rgba_nb(c.buf[:, :, :3], np.asarray(ov_open, dtype=np.uint8), 0, 0, 1.0)
            c.sync_from_buf()

            ta = eo(seg(t, 2.2, 3.2)) * open_fade
            if ta > 0.02:
                c.text("Follow the Rain", c.w * 0.50, c.h * 0.39, size=92, color="#2B2520", role="en_serif_italic", bold=False, alpha=ta * 0.92, track_id="wc_open_en", shadow=None)
                c.text("बारिश के संग", c.w * 0.50, c.h * 0.50, size=48, color="#CF4F2C", role="hi_serif", bold=True, alpha=ta * 0.92, track_id="wc_open_hi", shadow=None)
                c.text("A FIELD JOURNAL · AUSTRALIA", c.w * 0.50, c.h * 0.565, size=18, color="#5C4D40", role="mono", bold=True, alpha=ta * 0.85, track_id="wc_open_sub", shadow=None)

    # BRANCH B: EQUIRECTANGULAR AUSTRALIA MAP + 50 Ma -> TODAY REWIND + END CARD (73.7 .. 113.6s)
    else:
        lt = t - 73.7
        coast_p = eio(seg(lt, 0.2, 5.2))
        fill_p = eo(seg(lt, 4.8, 9.2))
        walk_p = eo(seg(lt, 9.4, 12.6))

        if lt < 13.0:
            map_tau = 1.0
        elif lt < 17.5:
            map_tau = 1.0 - eio((lt - 13.0) / 4.5)
        elif lt < 18.8:
            map_tau = 0.0
        else:
            map_tau = eio(clamp((lt - 18.8) / 10.2))

        y_shift = lerp(0.0, 26.0, eio(seg(lt, 13.0, 17.5)))
        end_fade = 1.0 - 0.70 * eo(seg(t, 103.5, 105.5))

        render_australia_map(c.buf[:, :, :3], t, coast_p, fill_p, walk_p, map_tau, y_shift, alpha=end_fade)
        c.sync_from_buf()

        if walk_p > 0.45 and end_fade > 0.35:
            wa = clamp((walk_p - 0.45) / 0.55) * (1.0 - seg(lt, 13.0, 14.5))
            if wa > 0.02:
                c.text("OUR WALK", c.w * 0.56, c.h * 0.52, size=18, color="#CF4F2C", role="mono", bold=True, alpha=wa, shadow=None, pass_check=True)

        if lt >= 13.2 and t < 104.2:
            if lt < 19.5:
                ma_val = int(round(lerp(0, 50, 1.0 - map_tau)))
                lbl_t = "today" if ma_val <= 1 else f"{ma_val} Ma"
            else:
                ma_val = int(round(lerp(50, 0, map_tau)))
                lbl_t = "today" if ma_val <= 1 else f"{ma_val} Ma"
            ya = eo(seg(lt, 13.2, 14.2)) * (1.0 - seg(t, 103.2, 104.2))
            if ya > 0.02:
                role_y = "en_serif_italic" if lbl_t == "today" else "en_serif"
                c.text(lbl_t, c.w * 0.16, c.h * 0.24, size=76, color="#2B2520", role=role_y, bold=False, alpha=ya * 0.88, shadow=None, align="left")
                c.text("CONTINENTAL RAINFALL FIELD", c.w * 0.16, c.h * 0.31, size=14, color="#5C4D40", role="mono", bold=True, alpha=ya * 0.80, shadow=None, align="left")

        if t >= 104.3:
            ea = eo(seg(t, 104.3, 106.0))
            c.text("Follow the Rain", c.w * 0.50, c.h * 0.42, size=88, color="#2B2520", role="en_serif_italic", bold=False, alpha=ea * 0.94, track_id="wc_end_en", shadow=None)
            c.text("बारिश के संग", c.w * 0.50, c.h * 0.53, size=46, color="#CF4F2C", role="hi_serif", bold=True, alpha=ea * 0.92, track_id="wc_end_hi", shadow=None)
            c.text("RAINFALL BANDS ARE SCHEMATIC · ACOUSTIC FIELD STUDY", c.w * 0.50, c.h * 0.945, size=15, color="#5C4D40", role="mono", bold=True, alpha=ea * 0.82, track_id="wc_end_cred", shadow=None, pass_check=True)


film.on_frame(render_watercolor_film)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
