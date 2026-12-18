"""Paper Pop-up Book — Monsoon Greenhouse (hardcover teal/gold book on oak desk, cut-paper #3A2A24 cards, curved page turn)."""
from __future__ import annotations

from movipy import Film, eo, seg
from movipy.engines.three_d_mini import draw_curling_page, draw_cut_paper_piece, draw_popup_stage

STYLE = "paper-popup"

film = Film(
    title_hi="काग़ज़ी हरितगृह · पॉप-अप",
    title_en="MONSOON FOLIO · PAPER POP-UP",
    style=STYLE,
    dur=18.5,
    still_t=10.8,
)

film.cue(0.4, 4.4, "ओक की मेज़ पर सुनहली जिल्द वाली किताब खुलती है — काग़ज़ की पहाड़ियाँ ऊपर उठती हैं।", "Teal cloth cover opens on a sunlit oak desk — cut-paper hills pop up.")
film.cue(4.8, 9.2, "पुल-टैब खींचते ही काँच के हरितगृह का दरवाज़ा खुलता है और पीला सूरज ऊपर आता है।", "Pull-tab slides: hinged greenhouse door swings and paper sun rises on a stick.")
film.cue(9.6, 13.8, "पन्ना मुड़ते ही पुरानी पहाड़ी नीचे झुकती है और नए ऑर्किड फूल एक साथ खिलते हैं।", "A curling page turn folds old cards flat as blooming monsoon orchids spring up.")
film.cue(14.2, 18.2, "किताब के पन्ने पर छोटा संवाद बुलबुला खुलता है — फिर मेज़ के लैंप के नीचे विश्राम।", "A crisp paper speech bubble types on before the camera pulls back to desk height.")

# Whimsical acoustic toy/music-box & celesta score + paper foley
_notes = [69, 72, 76, 81, 79, 76, 74, 72]
for i in range(44):
    t0 = i * 0.42
    if 9.2 <= t0 <= 9.8:
        continue  # Pause for page turn!
    film.note(t0, "celesta", _notes[i % len(_notes)], dur=0.32, vel=0.45, pan=-0.16 if i % 2 == 0 else 0.16)
    if i % 3 == 0:
        film.note(t0, "marimba", _notes[i % len(_notes)] - 12, dur=0.42, vel=0.42)

film.hit("paper_crease", at=0.8, gain=0.62)
film.hit("paper_crease", at=5.2, pitch=1.18, gain=0.58)
film.hit("page_swish", at=9.4, gain=0.72)
film.hit("paper_crease", at=10.3, pitch=0.92, gain=0.60)
film.hit("bell_chime", at=14.6, gain=0.38)


def _draw_cut_character(c, x: float, fy: float, u: float, face_right: bool = True) -> None:
    s = c.scale
    sc = 1.0 if face_right else -1.0
    # Cut-paper botanist character with #FFFDF7 border + #3A2A24 brown ink
    body = [(x - 16 * s, fy), (x + 16 * s, fy), (x + 13 * s, fy - 48 * s), (x - 13 * s, fy - 48 * s)]
    draw_cut_paper_piece(c, body, fy, u, "#E8413A", shade_col="#A82420")
    head = [(x - 15 * s, fy - 48 * s), (x + 15 * s, fy - 48 * s), (x + 14 * s, fy - 78 * s), (x - 14 * s, fy - 78 * s)]
    draw_cut_paper_piece(c, head, fy - 48 * s, u, "#FFE2BD", shade_col="#E0B082")
    if u > 0.7:
        c.circle(x + 4 * sc * s, fy - 64 * s, 2.4 * s, fill="#3A2A24")


def scene_open_book(c, lt: float, sd: float) -> None:
    s = c.scale
    open_u = eo(seg(lt, 0.1, 1.3))
    gx, _, gw, _ = draw_popup_stage(c, open_u=open_u, cloth_col="#1F5566", page_col="#F6F0DF")
    base_y = c.h * 0.66
    # Pop-ups rise back-to-front after cover clears
    h1 = min(1.12, eo(seg(lt, 1.1, 1.9)) * 1.12)
    h2 = min(1.10, eo(seg(lt, 1.4, 2.2)) * 1.10)
    draw_cut_paper_piece(c, [(gx + gw * 0.14, base_y - 30 * s), (gx + gw * 0.50, base_y - 168 * s), (gx + gw * 0.86, base_y - 30 * s)], base_y - 30 * s, h1, "#9FD57A", "#6FB553")
    draw_cut_paper_piece(c, [(gx + gw * 0.24, c.h * 0.74), (gx + gw * 0.48, base_y - 68 * s), (gx + gw * 0.72, c.h * 0.74)], c.h * 0.74, h2, "#B5E39A", "#7CC05B")
    _draw_cut_character(c, gx + gw * 0.36, c.h * 0.75, eo(seg(lt, 1.8, 2.5)))
    ta = eo(seg(lt, 0.25, 0.65)) * (1.0 - seg(lt, sd - 0.12, sd))
    if ta > 0.05:
        c.text("काग़ज़ी हरितगृह", c.w * 0.50, c.h * 0.20, size=42, color="#1F5566", role="hi_sans", bold=True, alpha=ta, shadow=None, track_id="pp_hi")
        c.text("MONSOON FOLIO · POP-UP", c.w * 0.50, c.h * 0.26, size=19, color="#3A2A24", role="en_sans", bold=True, alpha=ta, shadow=None, track_id="pp_en")


def scene_pull_tab(c, lt: float, sd: float) -> None:
    s = c.scale
    gx, _, gw, _ = draw_popup_stage(c, open_u=1.0, cloth_col="#1F5566", page_col="#F6F0DF")
    base_y = c.h * 0.74
    sun_u = eo(seg(lt, 0.2, 1.6))
    # Sun on a paper stick rising behind meadow hills
    c.line(gx + gw * 0.74, c.h * 0.52, gx + gw * 0.74, c.h * 0.52 - 140 * s * sun_u, color="#C89B62", width=6 * s)
    draw_cut_paper_piece(c, [(gx + gw * 0.68, c.h * 0.32 - 90 * s * sun_u), (gx + gw * 0.80, c.h * 0.32 - 90 * s * sun_u), (gx + gw * 0.74, c.h * 0.22 - 90 * s * sun_u)], c.h * 0.38, sun_u, "#FFD766", "#E0A82E")
    # Cut-paper arched conservatory greenhouse + red door
    draw_cut_paper_piece(c, [(gx + gw * 0.28, base_y), (gx + gw * 0.28, base_y - 160 * s), (gx + gw * 0.50, base_y - 215 * s), (gx + gw * 0.72, base_y - 160 * s), (gx + gw * 0.72, base_y)], base_y, 1.0, "#A8E0CF", "#4F9C63")
    door_w = 56 * s * (1.0 - 0.65 * eo(seg(lt, 1.8, 3.0)))
    draw_cut_paper_piece(c, [(gx + gw * 0.46, base_y), (gx + gw * 0.46 + door_w, base_y), (gx + gw * 0.46 + door_w, base_y - 90 * s), (gx + gw * 0.46, base_y - 90 * s)], base_y, 1.0, "#E8413A", "#A82420")
    _draw_cut_character(c, gx + gw * 0.34, base_y + 10 * s, 1.0)


def scene_page_turn(c, lt: float, sd: float) -> None:
    s = c.scale
    turn_u = eo(seg(lt, 0.0, 1.4))
    gx, _, gw, _ = draw_popup_stage(c, open_u=1.0, cloth_col="#1F5566", page_col="#EDE0F7" if turn_u > 0.5 else "#F6F0DF")
    # Cut-paper sky clouds & far hill crest on standing sky board
    draw_cut_paper_piece(c, [(gx + gw * 0.14, c.h * 0.31), (gx + gw * 0.24, c.h * 0.26), (gx + gw * 0.34, c.h * 0.31)], c.h * 0.33, 1.0, "#FFFDF7", "#D8E8E4")
    draw_cut_paper_piece(c, [(gx + gw * 0.68, c.h * 0.29), (gx + gw * 0.77, c.h * 0.25), (gx + gw * 0.86, c.h * 0.29)], c.h * 0.31, 1.0, "#FFFDF7", "#D8E8E4")
    if turn_u < 0.96:
        draw_curling_page(c, turn_u, "#F6F0DF", "#EDE0F7", c.h * 0.52)
    rise = eo(seg(lt, 1.1, 2.2)) * 1.10
    base_y = c.h * 0.74
    # Monsoon orchid spread rising back-to-front
    for idx, (ox, col) in enumerate(((0.32, "#FF7EB3"), (0.50, "#A98BFF"), (0.68, "#FF9C6B"))):
        px = gx + gw * ox
        stem = [(px - 8 * s, base_y), (px + 8 * s, base_y), (px + 12 * s, base_y - 130 * s), (px - 12 * s, base_y - 130 * s)]
        draw_cut_paper_piece(c, stem, base_y, max(0.0, rise - idx * 0.08), "#4F9C63", "#2F6B40")
        petals = [(px - 34 * s, base_y - 140 * s), (px, base_y - 196 * s), (px + 34 * s, base_y - 140 * s), (px, base_y - 115 * s)]
        draw_cut_paper_piece(c, petals, base_y - 115 * s, max(0.0, rise - idx * 0.08), col, "#3A2A24")
    _draw_cut_character(c, gx + gw * 0.22, base_y + 10 * s, min(1.0, rise))


def scene_bubble_desk(c, lt: float, sd: float) -> None:
    s = c.scale
    gx, _, gw, _ = draw_popup_stage(c, open_u=1.0, cloth_col="#1F5566", page_col="#EDE0F7")
    base_y = c.h * 0.74
    for ox, col in ((0.35, "#FF7EB3"), (0.65, "#A98BFF")):
        px = gx + gw * ox
        draw_cut_paper_piece(c, [(px - 32 * s, base_y - 120 * s), (px, base_y - 175 * s), (px + 32 * s, base_y - 120 * s), (px, base_y - 95 * s)], base_y, 1.0, col, "#3A2A24")
    _draw_cut_character(c, gx + gw * 0.50, base_y + 10 * s, 1.0)
    # Typed cut-paper speech bubble above botanist
    bu = eo(seg(lt, 0.3, 0.9))
    if bu > 0.1:
        bw, bh = 250 * s * bu, 62 * s * bu
        c.rect(gx + gw * 0.50 - bw * 0.5, c.h * 0.30, bw, bh, fill="#FFFDF7", stroke="#3A2A24", width=3 * s, radius=18 * s)
        if bu > 0.85:
            c.text("BLOOM! / खिल उठा!", gx + gw * 0.50, c.h * 0.30 + bh * 0.5, size=20, color="#3A2A24", role="hi_sans", bold=True, shadow=None, pass_check=True)


film.scene("open", 4.5, scene_open_book)
film.scene("pulltab", 4.5, scene_pull_tab)
film.scene("turn", 4.5, scene_page_turn)
film.scene("bubble", 5.0, scene_bubble_desk)

if __name__ == "__main__":
    film.cli(default_out=f"out/{STYLE}.mp4")
