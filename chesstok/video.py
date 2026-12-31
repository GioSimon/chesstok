"""Fabrique la vidéo verticale (1080x1920, 30 i/s) d'un problème."""
import io
import os
import subprocess
import tempfile
import wave
from functools import lru_cache
from pathlib import Path

import cairosvg
import chess
import chess.svg
import numpy as np
from PIL import Image, ImageDraw, ImageFont

from . import textes
from .regles import san_fr
from .style import PALETTES

L, H, IPS = 1080, 1920, 30
CASE = 110
# Zone sûre : les boutons de TikTok couvrent la droite, la légende couvre le bas.
X0, Y0 = 60, 470
COTE = 8 * CASE
ENCRE = "#1B1A17"
ECART = 3.0
GLISSE = 0.6
APRES_FIN = 5.5
RACINE = Path(__file__).resolve().parent.parent


@lru_cache(None)
def police(graisse, taille):
    return ImageFont.truetype(str(RACINE / "polices" / f"Inter-{graisse}.otf"), taille)


@lru_cache(None)
def image_piece(symbole):
    svg = chess.svg.piece(chess.Piece.from_symbol(symbole), size=CASE)
    png = cairosvg.svg2png(bytestring=svg.encode(), output_width=CASE, output_height=CASE)
    return Image.open(io.BytesIO(png)).convert("RGBA")


def ajuster(d, texte, graisse, taille, mini):
    """Plus grande police qui tient dans la largeur du plateau."""
    while taille > mini and d.textlength(texte, font=police(graisse, taille)) > COTE:
        taille -= 2
    return police(graisse, taille)


class Scene:
    def __init__(self, probleme, style):
        self.p, self.style = probleme, style
        (self.c_fond, self.c_piste, self.c_clair, self.c_fonce, self.c_accent,
         self.c_texte, self.c_doux, self.c_mat) = PALETTES[style["palette"]]
        plateau = chess.Board(probleme["fen"])
        self.camp = plateau.turn
        self.reflexion = style["reflexion"]
        self.plateaux, self.coups, self.san = [plateau.copy()], [], []
        for uci in probleme["solution"]:
            coup = chess.Move.from_uci(uci)
            self.san.append(san_fr(plateau, coup))
            self.coups.append(coup)
            plateau.push(coup)
            self.plateaux.append(plateau.copy())
        self.debuts = [self.reflexion + 0.9 + ECART * i for i in range(len(self.coups))]
        self.fin = self.debuts[-1] + GLISSE
        self.duree = self.fin + APRES_FIN
        self.cache = {}

    def xy(self, case):
        c, r = chess.square_file(case), chess.square_rank(case)
        if self.camp == chess.BLACK:
            c, r = 7 - c, 7 - r
        return X0 + c * CASE, Y0 + (7 - r) * CASE

    def fond(self, k, sans=None, mat=False):
        """Plateau après k coups, sans la pièce en mouvement."""
        cle = (k, sans, mat)
        if cle in self.cache:
            return self.cache[cle]
        img = Image.new("RGB", (L, H), self.c_fond)
        d = ImageDraw.Draw(img)
        d.rounded_rectangle((X0 - 10, Y0 - 10, X0 + COTE + 9, Y0 + COTE + 9), 14, fill=self.c_piste)
        surligne = set()
        if k:
            surligne = {self.coups[k - 1].from_square, self.coups[k - 1].to_square}
        plateau = self.plateaux[k]
        roi_mat = plateau.king(plateau.turn) if mat else None
        for case in chess.SQUARES:
            x, y = self.xy(case)
            clair = (chess.square_file(case) + chess.square_rank(case)) % 2
            teinte = self.c_clair if clair else self.c_fonce
            if case in surligne:
                teinte = "#F4CE7E" if clair else "#CF9C3C"
            if case == roi_mat:
                teinte = self.c_mat
            d.rectangle((x, y, x + CASE - 1, y + CASE - 1), fill=teinte)
            encre = self.c_fonce if clair else self.c_clair
            if case in surligne or case == roi_mat:
                encre = ENCRE
            if x == X0:
                d.text((x + 6, y + 4), str(chess.square_rank(case) + 1), font=police("SemiBold", 22), fill=encre)
            if y == Y0 + 7 * CASE:
                d.text((x + CASE - 7, y + CASE - 5), "abcdefgh"[chess.square_file(case)],
                       font=police("SemiBold", 22), fill=encre, anchor="rs")
        for case, piece in plateau.piece_map().items():
            if case != sans:
                im = image_piece(piece.symbol())
                img.paste(im, self.xy(case), im)
        self.cache[cle] = img
        return img

    def image(self, t):
        joues = sum(t >= s + GLISSE for s in self.debuts)
        en_cours = next((i for i, s in enumerate(self.debuts) if s <= t < s + GLISSE), None)
        if en_cours is not None:
            # La case d'arrivée garde la pièce prise jusqu'au contact.
            coup = self.coups[en_cours]
            img = self.fond(en_cours, sans=coup.from_square).copy()
            u = (t - self.debuts[en_cours]) / GLISSE
            u = u * u * (3 - 2 * u)
            a, b = self.xy(coup.from_square), self.xy(coup.to_square)
            im = image_piece(self.plateaux[en_cours].piece_at(coup.from_square).symbol())
            img.paste(im, tuple(round(a[i] + (b[i] - a[i]) * u) for i in (0, 1)), im)
        else:
            img = self.fond(joues, mat=self.plateaux[joues].is_checkmate()).copy()
        self.textes(ImageDraw.Draw(img), t)
        return img

    def titre(self, d, texte):
        une = ajuster(d, texte, "ExtraBold", 124, 84)
        if d.textlength(texte, font=une) <= COTE:
            d.text((X0, 300), texte, font=une, fill=self.c_texte, anchor="ls")
            return
        # Deux lignes aussi équilibrées que possible.
        mots = texte.split()
        coupes = [(" ".join(mots[:i]), " ".join(mots[i:])) for i in range(1, len(mots))]
        haut, bas = min(coupes, key=lambda c: abs(len(c[0]) - len(c[1])))
        f = min((ajuster(d, x, "ExtraBold", 92, 60) for x in (haut, bas)), key=lambda p: p.size)
        d.text((X0, 212), haut, font=f, fill=self.c_texte, anchor="ls")
        d.text((X0, 312), bas, font=f, fill=self.c_texte, anchor="ls")

    def textes(self, d, t):
        joueur = "Les Blancs" if self.camp == chess.WHITE else "Les Noirs"
        s = self.style
        but = textes.objectif(s["type"], joueur)
        if t < self.reflexion:
            titre, sous = textes.ACCROCHES[s["accroche"]][1].format(s=self.reflexion), but
        elif t < self.fin:
            titre, sous = textes.SOLUTIONS[s["solution"]], but
        else:
            titre, sous = textes.FINS[s["fin"]][0], textes.ABONNEMENTS[s["abonnement"]]
        self.titre(d, titre)
        d.text((X0, 400), sous, font=ajuster(d, sous, "Bold", 46, 34),
               fill=self.c_accent if t < self.reflexion or t >= self.fin else self.c_doux, anchor="ls")
        bas = Y0 + COTE
        if t < self.reflexion:
            self.rebours(d, t, bas + 74)
        else:
            morceaux = []
            for i, (debut, texte) in enumerate(zip(self.debuts, self.san)):
                if (i % 2 == 0) == (self.camp == chess.WHITE):
                    texte = f"{(i + (self.camp == chess.BLACK)) // 2 + 1}. {texte}"
                elif i == 0:
                    texte = "1... " + texte
                morceaux.append((debut, texte))
            f = ajuster(d, "  ".join(m for _, m in morceaux), "Bold", 56, 30)
            x = X0
            for i, (debut, texte) in enumerate(morceaux):
                if t >= debut:
                    d.text((x, bas + 94), texte, font=f, fill=self.c_texte if i % 2 else self.c_accent, anchor="ls")
                x += d.textlength(texte + "  ", font=f)
        # Le lien Lichess reste dans problemes.json, jamais à l'image.
        pied = f"Niveau {self.p['niveau']}" if self.p["niveau"] else self.p["source"]
        d.text((X0, bas + 150), pied, font=police("SemiBold", 28), fill=self.c_doux, anchor="ls")

    def rebours(self, d, t, y):
        reste = int(np.ceil(self.reflexion - t))
        genre = self.style["rebours"]
        if genre == "barre":
            part = 1 - t / self.reflexion
            d.rounded_rectangle((X0, y - 10, X0 + 760, y + 10), 10, fill=self.c_piste)
            if part > 0.03:
                d.rounded_rectangle((X0, y - 10, X0 + 760 * part, y + 10), 10, fill=self.c_accent)
            d.text((X0 + COTE, y), str(reste), font=police("Bold", 64), fill=self.c_accent, anchor="rm")
        elif genre == "points":
            pas = COTE / self.reflexion
            for i in range(self.reflexion):
                x = X0 + pas * (i + 0.5)
                d.ellipse((x - 15, y - 15, x + 15, y + 15), fill=self.c_accent if i < reste else self.c_piste)
        else:
            mot = "Dernière seconde" if reste == 1 else f"Encore {reste} secondes"
            d.text((X0, y + 20), mot, font=police("Bold", 60), fill=self.c_accent, anchor="ls")


def bande_son(scene, chemin):
    """Sons synthétisés : aucune musique, donc aucun droit d'auteur."""
    f = 44100
    piste = np.zeros(int(scene.duree * f))
    alea = np.random.default_rng(1)

    def poser(t, son):
        i = int(t * f)
        son = son[: len(piste) - i]
        piste[i:i + len(son)] += son

    def note(hz, duree, declin, vol):
        x = np.arange(int(duree * f)) / f
        return vol * np.sin(2 * np.pi * hz * x) * np.exp(-x * declin) * np.minimum(1, x * 400)

    def bois():
        x = np.arange(int(0.14 * f)) / f
        bruit = np.convolve(alea.normal(size=len(x)), np.ones(12) / 12, "same")
        return 0.9 * bruit * np.exp(-x * 75) + note(190, 0.14, 38, 0.5)

    genre = scene.style["son"]
    for s in range(scene.reflexion):
        final = s >= scene.reflexion - 5
        fort = 1.0 if final else 0.45
        if genre == "horloge":
            poser(s, note(1250 if final else 900, 0.05, 90, 0.28 * fort))
        elif genre == "marimba":
            poser(s, note((523.3, 659.3, 784, 659.3)[s % 4], 0.35, 14, 0.24 * fort))
        else:
            poser(s, note(150, 0.16, 26, 0.6 * fort))
            poser(s + 0.22, note(125, 0.16, 26, 0.45 * fort))
    for s in scene.debuts:
        poser(s + GLISSE - 0.04, bois())
    accord = {"horloge": (392, 493.9, 587.3, 784), "marimba": (523.3, 659.3, 784, 1046.5),
              "coeur": (349.2, 440, 523.3, 698.5)}[genre]
    for i, hz in enumerate(accord):
        poser(scene.fin + 0.15 + i * 0.09, note(hz, 1.8, 2.8, 0.16))
    piste = np.clip(piste, -0.95, 0.95)
    with wave.open(str(chemin), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(f)
        w.writeframes((piste * 32767).astype("<i2").tobytes())


def fabriquer(probleme, style, sortie):
    scene = Scene(probleme, style)
    with tempfile.TemporaryDirectory() as tmp:
        son = Path(tmp) / "son.wav"
        bande_son(scene, son)
        cmd = ["ffmpeg", "-y", "-loglevel", "error",
               "-f", "rawvideo", "-pix_fmt", "rgb24", "-s", f"{L}x{H}", "-r", str(IPS), "-i", "-",
               "-i", str(son), "-c:v", "libx264", "-preset", "medium", "-crf", "19",
               "-pix_fmt", "yuv420p", "-c:a", "aac", "-b:a", "160k",
               "-movflags", "+faststart", "-shortest", os.fspath(sortie)]
        ff = subprocess.Popen(cmd, stdin=subprocess.PIPE)
        for n in range(round(scene.duree * IPS)):
            ff.stdin.write(scene.image(n / IPS).tobytes())
        ff.stdin.close()
        if ff.wait():
            raise RuntimeError("ffmpeg a échoué")
    return scene
