"""Énigmes de logique, sans échecs : python -m chesstok.logique DOSSIER

Écrit les vidéos dans DOSSIER. Ne jamais viser publications/ : un commit sur main y déclenche l'envoi sur TikTok.
"""
import itertools
import math
import sys
from pathlib import Path

from PIL import Image, ImageDraw

from .style import PALETTES
from .video import COTE, ENCRE, GLISSE, H, L, X0, Y0, Scene, ajuster, encoder, police

BAS = Y0 + COTE
VRAI, FAUX = "#4FB477", "#E5604D"

# --- Énigmes et preuves -------------------------------------------------------------------------

SUITE = (679, 378, 168, 48, 32, 6)  # le dernier terme est la réponse


def produit_chiffres(n):
    return math.prod(int(c) for c in str(n))


NOMS = ("Mia", "Zoe", "Leo", "Sam")
PHRASES = ("Zoe did it.", "Leo did it.", "Mia is lying.", "Exactly one of us is telling the truth.")


def coupables():
    """Tous les cas (coupable, vérité de chaque phrase) sans contradiction."""
    cas = []
    for voleur in NOMS:
        for v in itertools.product((True, False), repeat=4):
            if v == (voleur == "Zoe", voleur == "Leo", not v[0], sum(v) == 1):
                cas.append((voleur, v))
    return cas


def pentagone(cx=0.0, cy=0.0, r=1.0):
    return [(cx + r * math.sin(2 * math.pi * i / 5), cy - r * math.cos(2 * math.pi * i / 5)) for i in range(5)]


def croisement(s, t):
    """Point commun de deux segments non parallèles, ou None."""
    (ax, ay), (bx, by) = s
    (cx, cy), (dx, dy) = t
    det = (bx - ax) * (dy - cy) - (by - ay) * (dx - cx)
    if abs(det) < 1e-9:
        return None
    u = ((cx - ax) * (dy - cy) - (cy - ay) * (dx - cx)) / det
    v = ((cx - ax) * (by - ay) - (cy - ay) * (bx - ax)) / det
    if min(u, v) < -1e-9 or max(u, v) > 1 + 1e-9:
        return None
    return ax + u * (bx - ax), ay + u * (by - ay)


def aire(t):
    (a, b), (c, d), (e, f) = t
    return abs((c - a) * (f - b) - (e - a) * (d - b)) / 2


def triangles(sommets):
    """Triangles formés par trois traits qui se coupent deux à deux, des plus petits aux plus grands."""
    traits = list(itertools.combinations(sommets, 2))
    trouves = []
    for a, b, c in itertools.combinations(traits, 3):
        pts = (croisement(a, b), croisement(b, c), croisement(a, c))
        if None not in pts and aire(pts) > 1e-6 * aire(sommets[:3]):
            trouves.append(pts)
    cx, cy = (sum(p[i] for p in sommets) / 5 for i in (0, 1))
    base = aire(sommets[:3])

    def cle(t):
        gx, gy = sum(p[0] for p in t) / 3 - cx, sum(p[1] for p in t) / 3 - cy
        return round(aire(t) / base, 4), math.atan2(gx, -gy) % (2 * math.pi)
    return sorted(trouves, key=cle)


# --- Vidéos -------------------------------------------------------------------------------------

def lignes(d, texte, f, largeur):
    sorties, ligne = [], ""
    for mot in texte.split():
        essai = f"{ligne} {mot}".strip()
        if d.textlength(essai, font=f) > largeur:
            sorties.append(ligne)
            essai = mot
        ligne = essai
    return sorties + [ligne]


class Enigme(Scene):
    """Même mise en page que les vidéos d'échecs ; `etapes` donne l'heure de chaque étape de la solution."""
    accroche = question = solution = chute = abonnement = pied = ""
    palette, compteur, son, reflexion, pas, attente = "petrole", "barre", "horloge", 15, 2.0, 5.5
    nb_etapes = 1

    def __init__(self):
        (self.c_fond, self.c_piste, self.c_clair, self.c_fonce, self.c_accent,
         self.c_texte, self.c_doux, self.c_mat) = PALETTES[self.palette]
        self.style = {"rebours": self.compteur, "son": self.son}
        self.etapes = [self.reflexion + 0.9 + self.pas * i for i in range(self.nb_etapes)]
        self.debuts = [t - GLISSE + 0.04 for t in self.etapes]  # bande_son pose un son à la fin de la glisse
        self.fin = self.etapes[-1] + self.pas
        self.duree = self.fin + self.attente

    def image(self, t):
        img = Image.new("RGB", (L, H), self.c_fond)
        d = ImageDraw.Draw(img)
        k = sum(t >= e for e in self.etapes)
        if t < self.reflexion:
            titre, sous = self.accroche, self.question
        elif t < self.fin:
            titre, sous = self.solution, self.question
        else:
            titre, sous = self.chute, self.abonnement
        self.titre(d, titre)
        d.text((X0, 400), sous, font=ajuster(d, sous, "Bold", 46, 34),
               fill=self.c_doux if self.reflexion <= t < self.fin else self.c_accent, anchor="ls")
        self.dessin(img, d, t, k)
        if t < self.reflexion:
            self.rebours(d, t, BAS + 74)
            d.text((X0, BAS + 150), self.pied, font=police("SemiBold", 34), fill=self.c_doux, anchor="ls")
        else:
            self.explication(d, k)
        return img

    def phrase(self, d, texte):
        for i, ligne in enumerate(lignes(d, texte, police("Bold", 44), COTE)):
            d.text((X0, BAS + 74 + 58 * i), ligne, font=police("Bold", 44), fill=self.c_texte, anchor="ls")


class Suite(Enigme):
    accroche, question = "Looks random. It's not.", "What number comes next?"
    solution, chute = "OK, I'll spill it", "Sneaky, right?"
    abonnement = "Follow me, your brain needs cardio."
    pied = "One rule. It works every single time."
    palette, compteur, son, reflexion, pas, nb_etapes = "marine", "barre", "marimba", 18, 1.9, 5

    def dessin(self, img, d, t, k):
        u = min(1, max(0, (t - self.reflexion) / 0.5))
        u = u * u * (3 - 2 * u)
        f = police("ExtraBold", 84)
        for i, n in enumerate(SUITE):
            y = Y0 + 150 * i
            mystere, trouve = i == 5, k == 5
            d.rounded_rectangle((X0, y, X0 + COTE, y + 130), 26,
                                fill=self.c_accent if mystere and trouve else self.c_piste,
                                outline=self.c_accent if mystere else None, width=5)
            texte = str(n) if not mystere or trouve else "?"
            large = d.textlength(texte, font=f)
            x = X0 + (COTE - large) / 2 * (1 - u) + 40 * u
            encre = ENCRE if mystere and trouve else self.c_accent if mystere else self.c_texte
            d.text((x, y + 65), texte, font=f, fill=encre, anchor="lm")
            if i < k:
                calcul = " × ".join(str(n)) + f" = {SUITE[i + 1]}"
                d.text((X0 + COTE - 40, y + 65), calcul, font=police("Bold", 56),
                       fill=self.c_accent if i == k - 1 else self.c_doux, anchor="rm")

    def explication(self, d, k):
        if k:
            self.phrase(d, "Multiply the digits. Repeat.")


class Pizza(Enigme):
    accroche, question = "Pizza crime. Four suspects.", "One of them ate the last slice. Who?"
    solution, chute = "Here's the tea", "Guilty, but honest"
    abonnement = "Follow me, your pizza is safe here."
    pied = "Each statement is either true or false."
    palette, compteur, son, reflexion, pas, nb_etapes = "brique", "points", "coeur", 25, 4.8, 4
    ETAPES = (
        ("Mia and Leo contradict each other, so exactly one of them is right.", (0, 2), {}),
        ("If Sam were right too, that would make two. So Sam is lying.", (3,), {3: False}),
        ("So the number of truths isn't one. Zoe has to be right too.", (1,), {3: False, 1: True}),
        ("Zoe says Leo did it. Case closed.", (2,), {3: False, 1: True, 0: False, 2: True}),
    )

    def dessin(self, img, d, t, k):
        _, vises, verdicts = self.ETAPES[k - 1] if k else ("", (), {})
        for i, (nom, dit) in enumerate(zip(NOMS, PHRASES)):
            y = Y0 + 225 * i
            coupable = k == 4 and nom == "Leo"
            d.rounded_rectangle((X0, y, X0 + COTE, y + 205), 28, fill=self.c_piste,
                                outline=self.c_accent if i in vises else None, width=6)
            d.ellipse((X0 + 30, y + 47, X0 + 141, y + 158), fill=self.c_accent if coupable else self.c_fonce)
            d.text((X0 + 85, y + 102), nom[0], font=police("ExtraBold", 60),
                   fill=ENCRE if coupable else self.c_texte, anchor="mm")
            x = X0 + 175
            f = police("Bold", 46)
            rangs = lignes(d, f"“{dit}”", f, COTE - 205)
            haut = y + 102 - (44 + 56 * len(rangs)) / 2
            d.text((x, haut + 32), nom, font=police("SemiBold", 36), fill=self.c_doux, anchor="ls")
            for j, rang in enumerate(rangs):
                d.text((x, haut + 86 + 56 * j), rang, font=f, fill=self.c_texte, anchor="ls")
            if i in verdicts:
                mot, teinte = ("TRUE", VRAI) if verdicts[i] else ("FALSE", FAUX)
                d.rounded_rectangle((X0 + COTE - 160, y + 12, X0 + COTE - 22, y + 58), 14, fill=teinte)
                d.text((X0 + COTE - 91, y + 35), mot, font=police("ExtraBold", 32), fill=ENCRE, anchor="mm")

    def explication(self, d, k):
        if k:
            self.phrase(d, self.ETAPES[k - 1][0])


class Triangles(Enigme):
    accroche, question = "Count them. I dare you.", "How many triangles are in here?"
    solution, chute = "Watch this", "35. Go on, recount"
    abonnement = "Follow me, more brain pain coming soon."
    pied = "All sizes count. Overlaps too."
    palette, compteur, son, reflexion, pas = "violet", "chiffre", "horloge", 22, 0.36

    def __init__(self):
        self.sommets = pentagone(X0 + COTE / 2, Y0 + COTE / 2 + 38, 425)
        self.liste = triangles(self.sommets)
        self.nb_etapes = len(self.liste)
        super().__init__()

    def dessin(self, img, d, t, k):
        # Dessin en double taille, puis réduction, pour des traits lisses.
        e = 2
        grand = Image.new("RGB", (COTE * e, COTE * e), self.c_fond)
        g = ImageDraw.Draw(grand)
        g.rounded_rectangle((0, 0, COTE * e - 1, COTE * e - 1), 28 * e, fill=self.c_piste)
        ici = lambda p: ((p[0] - X0) * e, (p[1] - Y0) * e)
        if k and t < self.fin:
            g.polygon([ici(p) for p in self.liste[k - 1]], fill=self.c_accent)
        for a, b in itertools.combinations(self.sommets, 2):
            g.line((ici(a), ici(b)), fill=self.c_clair, width=7 * e)
        for p in self.sommets:
            x, y = ici(p)
            g.ellipse((x - 7, y - 7, x + 7, y + 7), fill=self.c_clair)
        img.paste(grand.resize((COTE, COTE), Image.LANCZOS), (X0, Y0))

    def explication(self, d, k):
        if k:
            d.text((X0, BAS + 130), str(k), font=police("ExtraBold", 130), fill=self.c_accent, anchor="ls")
            x = X0 + d.textlength(str(k), font=police("ExtraBold", 130)) + 24
            d.text((x, BAS + 130), "triangle" if k == 1 else "triangles", font=police("Bold", 56),
                   fill=self.c_texte, anchor="ls")


VIDEOS = {"1-suite": Suite, "2-pizza": Pizza, "3-triangles": Triangles}

if __name__ == "__main__":
    if len(sys.argv) != 2 or "publications" in Path(sys.argv[1]).resolve().parts:
        sys.exit(__doc__)
    dossier = Path(sys.argv[1])
    dossier.mkdir(parents=True, exist_ok=True)
    for nom, classe in VIDEOS.items():
        print(nom, round(encoder(classe(), dossier / f"{nom}.mp4").duree, 1), "s")
