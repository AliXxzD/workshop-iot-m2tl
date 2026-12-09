# Tōrō de pierre (type Kasuga), dessin HD cartoon - contenu généré à l'aide de l'IA
from ink import Ink, P

def toro(lit=True, seed=3):
    W, H = 400, 700
    v = Ink(W, H, seed)
    cx, B = 200, 676
    # ombre portée
    v.overlay_ell(40, B - 18, 380, B + 18, "shadow")

    # ---- socle (kiso) : dalle basse + dalle haute + pétales de lotus ----
    v.shape([(50, B - 6), (62, B - 52), (338, B - 52), (350, B - 6)], "st2")
    v.fill([(250, B - 50), (338, B - 50), (348, B - 8), (262, B - 8)], "st1")
    v.stroke([(70, B - 46), (240, B - 46)], 5, "st3")
    v.shape([(80, B - 50), (92, B - 86), (308, B - 86), (320, B - 50)], "st2")
    v.fill([(240, B - 84), (306, B - 84), (316, B - 52), (246, B - 52)], "st1")
    for px in range(98, 302, 34):                           # lotus sculpté : pétales arrondis
        col = "st3" if px < 190 else ("st2" if px < 250 else "st1")
        v.shape([(px, B - 86), (px + 2, B - 100), (px + 9, B - 110), (px + 17, B - 114), (px + 25, B - 110), (px + 32, B - 100), (px + 34, B - 86)], col, 8, 0)
        v.curve((px + 10, B - 92), (px + 17, B - 110), (px + 24, B - 92), 3)
    # fissures et grain
    v.stroke([(120, B - 40), (132, B - 28), (128, B - 16)], 4)
    v.stroke([(290, B - 76), (282, B - 64)], 3)
    for x, y in ((100, B - 30), (180, B - 20), (215, B - 38), (300, B - 26), (150, B - 64), (270, B - 70)):
        v.ell(x, y, x + 5, y + 4, "st0", 0)

    # ---- fût (sao) avec anneau (fushi) ----
    top, bot = 400, B - 110
    v.shape([(166, bot), (172, top), (228, top), (234, bot)], "st2")
    v.fill([(210, top + 4), (228, top + 4), (232, bot - 2), (212, bot - 2)], "st1")
    v.stroke([(180, top + 10), (178, bot - 10)], 5, "st3")
    v.shape([(156, 478), (160, 456), (240, 456), (244, 478), (240, 500), (160, 500)], "st2")
    v.fill([(214, 458), (240, 458), (242, 498), (216, 498)], "st1")
    v.stroke([(166, 468), (200, 468)], 4, "st3")
    v.stroke([(204, 520), (196, 538), (206, 552), (200, 566)], 3)          # fissure
    v.stroke([(186, 420), (190, 436)], 3)

    # ---- plateau (chūdai) avec collerette de lotus ----
    v.shape([(112, 404), (128, 376), (272, 376), (288, 404), (270, 412), (130, 412)], "st2")
    v.fill([(232, 378), (270, 378), (284, 404), (240, 406)], "st1")
    for px in range(124, 276, 25):                          # pétales tombants arrondis
        col = "st3" if px < 190 else ("st2" if px < 230 else "st1")
        v.shape([(px, 406), (px + 1, 418), (px + 6, 428), (px + 12.5, 432), (px + 19, 428), (px + 24, 418), (px + 25, 406)], col, 7, 0)
        v.stroke([(px + 12.5, 412), (px + 12.5, 424)], 3)
    v.shape([(104, 380), (104, 360), (296, 360), (296, 380)], "st2")
    v.fill([(246, 362), (296, 362), (296, 378), (248, 378)], "st1")
    v.stroke([(112, 366), (230, 366)], 4, "st3")

    # ---- cage à lumière (hibukuro) ----
    v.shape([(122, 362), (126, 246), (274, 246), (278, 362)], "st2")
    v.fill([(240, 250), (272, 250), (276, 358), (244, 358)], "st1")
    # ouverture et flamme
    if lit:
        v.shape([(160, 344), (160, 268), (240, 268), (240, 344)], "glow0", 9, 0)
        v.fill([(166, 338), (166, 274), (234, 274), (234, 338)], "glow1", 0)
        v.shape([(200, 282), (214, 306), (214, 326), (200, 336), (186, 326), (186, 306)], "glow2", 0, 0)
        v.ell(193, 304, 207, 330, "glow3", 0)
        v.stroke([(166, 332), (234, 332)], 4, "glow0")
    else:
        v.shape([(160, 344), (160, 268), (240, 268), (240, 344)], (34, 24, 48), 9, 0)
    v.stroke([(200, 268), (200, 284)], 6)
    # soleil (cercle) et lune (croissant) ajourés
    hole = "glow1" if lit else (34, 24, 48)
    v.ell(132, 288, 152, 308, hole, 7)
    v.ell(248, 288, 268, 308, hole, 7)
    v.ell(255, 284, 275, 304, "st1", 0)
    v.stroke([(130, 256), (130, 352)], 5, "st3")
    v.shape([(114, 254), (114, 236), (286, 236), (286, 254)], "st2")
    v.fill([(246, 238), (286, 238), (286, 252), (248, 252)], "st1")

    # ---- chapeau (kasa) : coins relevés (warabite) ----
    roof = [(22, 222), (38, 238), (92, 236), (308, 236), (362, 238), (378, 222), (366, 218), (300, 168), (232, 132), (168, 132), (100, 168), (34, 218)]
    v.shape(roof, "st2", 11)
    v.fill([(200, 134), (232, 134), (300, 170), (362, 220), (356, 232), (300, 232), (200, 232)], "st1")
    v.fill([(40, 232), (360, 232), (362, 238), (38, 238)], "st0", 0)
    v.stroke([(36, 230), (364, 230)], 5)
    for a, b in (((168, 134), (70, 228)), ((200, 132), (200, 230)), ((232, 134), (330, 228))):
        v.stroke([a, b], 5)
    v.curve((50, 220), (100, 178), (164, 142), 6, "st3")
    for sd in (-1, 1):                                      # crochets relevés en volute
        x = cx + sd * 178
        v.shape([(x - sd * 22, 236), (x - sd * 4, 238), (x + sd * 10, 226), (x + sd * 12, 208), (x + sd * 2, 196), (x - sd * 10, 200), (x - sd * 12, 214), (x - sd * 2, 220), (x + sd * 2, 212), (x - sd * 4, 208), (x - sd * 24, 222)],
                "st2" if sd < 0 else "st1", 9, 0)
        v.curve((x - sd * 6, 214), (x + sd * 4, 204), (x + sd * 4, 216), 3)
    # hachures d'ombre côté droit (comme les sprites de Kevin)
    for i in range(5):
        v.stroke([(250 + i * 9, 170 + i * 6), (262 + i * 9, 160 + i * 6)], 3, "st0")
    for i in range(4):
        v.stroke([(250 + i * 8, 300 + i * 12), (262 + i * 8, 290 + i * 12)], 3, "st0")
    for i in range(4):
        v.stroke([(214, 530 + i * 12), (226, 522 + i * 12)], 3, "st0")
    for i in range(4):
        v.stroke([(270 + i * 14, B - 36), (282 + i * 14, B - 46)], 3, "st0")
    # ---- joyau (hōju) sur coussin de lotus ----
    v.shape([(150, 140), (158, 122), (242, 122), (250, 140), (240, 146), (160, 146)], "st2", 9)
    v.fill([(214, 124), (242, 124), (248, 140), (218, 142)], "st1")
    for px in (160, 184, 208, 232):
        v.stroke([(px + 8, 124), (px + 4, 142)], 3)
    jewel = [(200, 44), (214, 68), (232, 88), (236, 104), (228, 118), (200, 126), (172, 118), (164, 104), (168, 88), (186, 68)]
    v.shape(jewel, "st2", 10)
    v.fill([(204, 52), (214, 70), (232, 90), (234, 106), (226, 116), (206, 122)], "st1")
    v.curve((182, 108), (176, 88), (196, 64), 6, "st4")

    # ---- mousse (touffes + coulures) ----
    for (x, y, rx, ry) in ((96, 196, 30, 12), (156, 160, 22, 9), (280, 190, 24, 10), (118, B - 52, 34, 11), (292, B - 52, 26, 10), (180, 362, 22, 8)):
        v.blob(x, y, rx, ry, "moss1", 7, 7, 0.22)
        v.blob(x - rx * 0.25, y - ry * 0.25, rx * 0.55, ry * 0.5, "moss2", 0, 6, 0.2)
        v.ell(x - rx * 0.5, y - ry * 0.55, x - rx * 0.2, y - ry * 0.2, "moss3", 0)
    for x, y0, L in ((84, 206, 22), (110, 206, 14), (290, 198, 18), (104, B - 44, 16)):
        v.shape([(x - 5, y0), (x + 5, y0), (x + 3, y0 + L), (x, y0 + L + 5), (x - 3, y0 + L)], "moss0", 5, 0)
    return v

if __name__ == "__main__":
    import sys
    v = toro()
    v.hd().save(sys.argv[1] if len(sys.argv) > 1 else "toro_hd.png")
