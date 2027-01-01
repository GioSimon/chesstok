"""Vidéos d'énigmes de logique, avec la même mise en page que les vidéos d'échecs.

Aperçu sans publication : python -m chesstok.logique DOSSIER [identifiant ...]
"""
import datetime
import random
import sys
from pathlib import Path

from PIL import Image, ImageDraw

from . import textes
from .enigmes import REGLES, TOUTES, controler, format_de, formes, notes
from .style import PALETTES, REBOURS, SONS, choisir
from .video import COTE, ENCRE, GLISSE, H, L, X0, Y0, Scene, ajuster, encoder, police

BAS = Y0 + COTE
VRAI, FAUX = "#4FB477", "#E5604D"
REFLEXION = {"suite": 18, "suspects": 25, "figure": 22}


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
    """`etapes` donne l'heure de chaque étape de la solution ; les sous-classes dessinent l'état après k étapes."""
    pas, attente = 2.0, 5.5

    def __init__(self, id_, style):
        self.e, self.style = TOUTES[id_], style
        (self.c_fond, self.c_piste, self.c_clair, self.c_fonce, self.c_accent,
         self.c_texte, self.c_doux, self.c_mat) = PALETTES[style["palette"]]
        self.sur_accent = "#FFFFFF" if style["palette"] == "craie" else ENCRE
        self.reflexion = style["reflexion"]
        self.preparer()
        self.etapes = [self.reflexion + 0.9 + self.pas * i for i in range(self.nb_etapes)]
        self.debuts = [t - GLISSE + 0.04 for t in self.etapes]  # bande_son pose un son à la fin de la glisse
        self.fin = self.etapes[-1] + self.pas
        self.duree = self.fin + self.attente

    def image(self, t):
        img = Image.new("RGB", (L, H), self.c_fond)
        d = ImageDraw.Draw(img)
        k = sum(t >= e for e in self.etapes)
        question = question_de(self.e)
        if t < self.reflexion:
            titre, sous = self.e["accroche"], question
        elif t < self.fin:
            titre, sous = textes.SOLUTIONS[self.style["solution"]], question
        else:
            titre, sous = self.e["chute"], textes.ABONNEMENTS_LOGIQUE[self.style["abonnement"]]
        self.titre(d, titre)
        d.text((X0, 400), sous, font=ajuster(d, sous, "Bold", 46, 34),
               fill=self.c_doux if self.reflexion <= t < self.fin else self.c_accent, anchor="ls")
        self.dessin(img, d, t, k)
        if t < self.reflexion:
            self.rebours(d, t, BAS + 74)
            d.text((X0, BAS + 150), self.pied, font=police("SemiBold", 34), fill=self.c_doux, anchor="ls")
        elif k:
            self.explication(d, k)
        return img

    def phrase(self, d, texte):
        f = police("Bold", 44)
        if len(lignes(d, texte, f, COTE)) > 2:
            f = police("Bold", 38)
        for i, ligne in enumerate(lignes(d, texte, f, COTE)):
            d.text((X0, BAS + 74 + 58 * i), ligne, font=f, fill=self.c_texte, anchor="ls")


class Suite(Enigme):
    pas, pied = 1.9, "One rule. It works every single time."

    def preparer(self):
        self.notes = notes(self.e)
        self.nb_etapes = len(self.notes)

    def dessin(self, img, d, t, k):
        u = min(1, max(0, (t - self.reflexion) / 0.5))
        u = u * u * (3 - 2 * u)
        f = police("ExtraBold", 84)
        for i, n in enumerate(self.e["termes"]):
            y = Y0 + 150 * i
            mystere, trouve = i == 5, k == self.nb_etapes
            d.rounded_rectangle((X0, y, X0 + COTE, y + 130), 26,
                                fill=self.c_accent if mystere and trouve else self.c_piste,
                                outline=self.c_accent if mystere else None, width=5)
            texte = str(n) if not mystere or trouve else "?"
            large = d.textlength(texte, font=f)
            x = X0 + (COTE - large) / 2 * (1 - u) + 40 * u
            encre = self.sur_accent if mystere and trouve else self.c_accent if mystere else self.c_texte
            d.text((x, y + 65), texte, font=f, fill=encre, anchor="lm")
            note = dict(self.notes[:k]).get(i)
            if note:
                place, taille = COTE - 120 - large, 56
                while taille > 40 and d.textlength(note, font=police("Bold", taille)) > place:
                    taille -= 2
                fn = police("Bold", taille)
                rangs = lignes(d, note, fn, place)
                for j, rang in enumerate(rangs):
                    d.text((X0 + COTE - 40, y + 65 + 46 * (j - (len(rangs) - 1) / 2)), rang, font=fn,
                           fill=self.sur_accent if mystere else self.c_accent if i == self.notes[k - 1][0] else self.c_doux, anchor="rm")

    def explication(self, d, k):
        self.phrase(d, REGLES[self.e["regle"]][3])


class Suspects(Enigme):
    pas = 4.8

    def preparer(self):
        self.nb_etapes = len(self.e["etapes"])
        self.pied = self.e["regle"]

    def dessin(self, img, d, t, k):
        # Le 4e élément, s'il existe, montre les vérités dans l'hypothèse de cette étape.
        _, vises, juges, *hypothese = self.e["etapes"][k - 1] if k else ("", (), "")
        verites = hypothese[0] if hypothese else self.e["verites"]
        n = len(self.e["noms"])
        haut_carte = (COTE - 20 * (n - 1)) // n
        for i, (nom, (dit, _)) in enumerate(zip(self.e["noms"], self.e["dits"])):
            y = Y0 + (haut_carte + 20) * i
            milieu = y + haut_carte // 2
            elu = k == self.nb_etapes and i == self.e["reponse"]
            d.rounded_rectangle((X0, y, X0 + COTE, y + haut_carte), 28, fill=self.c_piste,
                                outline=self.c_accent if i in vises else None, width=6)
            d.ellipse((X0 + 30, milieu - 55, X0 + 141, milieu + 56), fill=self.c_accent if elu else self.c_fonce)
            d.text((X0 + 85, milieu), nom[0], font=police("ExtraBold", 60),
                   fill=self.sur_accent if elu else "#FFFFFF", anchor="mm")
            x = X0 + 175
            f = police("Bold", 46)
            rangs = lignes(d, f"“{dit}”", f, COTE - 205)
            haut = milieu - (44 + 56 * len(rangs)) / 2
            d.text((x, haut + 32), nom, font=police("SemiBold", 36), fill=self.c_doux, anchor="ls")
            for j, rang in enumerate(rangs):
                d.text((x, haut + 86 + 56 * j), rang, font=f, fill=self.c_texte, anchor="ls")
            if str(i) in juges:
                mot, teinte = ("TRUE", VRAI) if verites[i] == "T" else ("FALSE", FAUX)
                d.rounded_rectangle((X0 + COTE - 160, y + 12, X0 + COTE - 22, y + 58), 14, fill=teinte)
                d.text((X0 + COTE - 91, y + 35), mot, font=police("ExtraBold", 32), fill=ENCRE, anchor="mm")

    def explication(self, d, k):
        self.phrase(d, self.e["etapes"][k - 1][0])


class Figure(Enigme):
    pied = "All sizes count. Overlaps too."

    def preparer(self):
        marge, cote = 40, COTE - 80
        place = lambda p: (marge + p[0] * cote, marge + p[1] * cote)
        self.traits = [(place(a), place(b)) for a, b in self.e["traits"]]
        self.liste = [[place(p) for p in f] for f in formes(self.e["traits"], self.e["forme"])]
        self.nb_etapes = len(self.liste)
        self.pas = 12.6 / self.nb_etapes

    def dessin(self, img, d, t, k):
        # Dessin en double taille, puis réduction, pour des traits lisses.
        e = 2
        grand = Image.new("RGB", (COTE * e, COTE * e), self.c_fond)
        g = ImageDraw.Draw(grand)
        g.rounded_rectangle((0, 0, COTE * e - 1, COTE * e - 1), 28 * e, fill=self.c_piste)
        ici = lambda p: (p[0] * e, p[1] * e)
        if k and t < self.fin:
            g.polygon([ici(p) for p in self.liste[k - 1]], fill=self.c_accent)
        encre = self.c_texte if self.style["palette"] == "craie" else self.c_clair
        for a, b in self.traits:
            g.line((ici(a), ici(b)), fill=encre, width=7 * e)
            for x, y in (ici(a), ici(b)):
                g.ellipse((x - 7, y - 7, x + 7, y + 7), fill=encre)
        img.paste(grand.resize((COTE, COTE), Image.LANCZOS), (X0, Y0))

    def explication(self, d, k):
        gros = police("ExtraBold", 130)
        d.text((X0, BAS + 130), str(k), font=gros, fill=self.c_accent, anchor="ls")
        d.text((X0 + d.textlength(str(k), font=gros) + 24, BAS + 130), self.e["forme"] + "s" * (k > 1),
               font=police("Bold", 56), fill=self.c_texte, anchor="ls")


SCENES = {"suite": Suite, "suspects": Suspects, "figure": Figure}


def question_de(e):
    if "forme" in e:
        return f"How many {e['forme']}s are in here?"
    return e.get("question", "What number comes next?")


def legende(id_, style):
    e = TOUTES[id_]
    return (f"{e['accroche']}\n{question_de(e)}\n{textes.QUESTIONS_LOGIQUE[style['question']]}"
            f"\n\n{textes.HASHTAGS_LOGIQUE[style['hashtags']]}")


def tirer(id_, passe):
    alea = random.Random(id_)
    options = {"palette": PALETTES, "solution": textes.SOLUTIONS, "abonnement": textes.ABONNEMENTS_LOGIQUE,
               "question": textes.QUESTIONS_LOGIQUE, "hashtags": textes.HASHTAGS_LOGIQUE,
               "rebours": REBOURS, "son": SONS}
    style = {k: choisir(k, o, passe, alea) for k, o in options.items()}
    type_ = format_de(id_)
    return {"type": type_, "ton": "logique", "accroche": id_, "fin": id_, "reflexion": REFLEXION[type_],
            **style, **TOUTES[id_].get("style", {})}


def fabriquer(id_, style, sortie):
    return encoder(SCENES[format_de(id_)](id_, style), sortie)


CRENEAUX = ("matin", "midi", "soir")


def prochaine(passe, date, creneau, toutes=TOUTES):
    """Énigme à publier et nombre de jours de réserve restants ensuite.

    Un format par créneau. Le format change d'horaire chaque jour, pour que la comparaison soit juste.
    """
    deja = {p["probleme"] for p in passe}
    restes = {f: [i for i in toutes if format_de(i) == f and i not in deja] for f in SCENES}
    formats = list(SCENES)
    rang = (datetime.date.fromisoformat(date).toordinal() + CRENEAUX.index(creneau)) % 3
    choix = restes[formats[rang]] or max(restes.values(), key=len)
    if not choix:
        raise SystemExit("Réserve d'énigmes épuisée : relancer chesstok.generer.")
    id_ = choix.pop(0)
    return id_, min(map(len, restes.values()))


if __name__ == "__main__":
    if len(sys.argv) < 2 or "publications" in Path(sys.argv[1]).resolve().parts:
        sys.exit(__doc__)
    dossier = Path(sys.argv[1])
    dossier.mkdir(parents=True, exist_ok=True)
    for id_ in sys.argv[2:] or TOUTES:
        controler(id_)
        print(id_, round(fabriquer(id_, tirer(id_, []), dossier / f"{id_}.mp4").duree, 1), "s")
