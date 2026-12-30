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

from .regles import san_fr

L, H, IPS = 1080, 1920, 30
CASE = 110
# Zone sûre : les boutons de TikTok couvrent la droite, la légende couvre le bas.
X0, Y0 = 60, 470
COTE = 8 * CASE
FOND, CREME, SARCELLE = "#0F2A2E", "#EFE4CC", "#5C8B83"
AMBRE, TEXTE, DOUX, ROUGE = "#F2B544", "#FBF6EA", "#A9C2BD", "#D9503F"

FIN_REFLEXION = 15.0
PREMIER_COUP = 15.9
ECART = 3.2
GLISSE = 0.6
APRES_MAT = 5.5
RACINE = Path(__file__).resolve().parent.parent


@lru_cache(None)
def police(graisse, taille):
    return ImageFont.truetype(str(RACINE / "polices" / f"Inter-{graisse}.otf"), taille)


@lru_cache(None)
def image_piece(symbole):
    svg = chess.svg.piece(chess.Piece.from_symbol(symbole), size=CASE)
    png = cairosvg.svg2png(bytestring=svg.encode(), output_width=CASE, output_height=CASE)
    return Image.open(io.BytesIO(png)).convert("RGBA")


class Scene:
    def __init__(self, probleme):
        self.p = probleme
        plateau = chess.Board(probleme["fen"])
        self.camp = plateau.turn
        self.plateaux, self.coups, self.san = [plateau.copy()], [], []
        for uci in probleme["solution"]:
            coup = chess.Move.from_uci(uci)
            self.san.append(san_fr(plateau, coup))
            self.coups.append(coup)
            plateau.push(coup)
            self.plateaux.append(plateau.copy())
        self.debuts = [PREMIER_COUP + ECART * i for i in range(len(self.coups))]
        self.mat = self.debuts[-1] + GLISSE
        self.duree = self.mat + APRES_MAT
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
        img = Image.new("RGB", (L, H), FOND)
        d = ImageDraw.Draw(img)
        d.rounded_rectangle((X0 - 10, Y0 - 10, X0 + COTE + 9, Y0 + COTE + 9), 14, fill="#1C4147")
        surligne = set()
        if k:
            surligne = {self.coups[k - 1].from_square, self.coups[k - 1].to_square}
        plateau = self.plateaux[k]
        roi_mat = plateau.king(plateau.turn) if mat else None
        for case in chess.SQUARES:
            x, y = self.xy(case)
            clair = (chess.square_file(case) + chess.square_rank(case)) % 2
            teinte = CREME if clair else SARCELLE
            if case in surligne:
                teinte = "#F4CE7E" if clair else "#CF9C3C"
            if case == roi_mat:
                teinte = ROUGE
            d.rectangle((x, y, x + CASE - 1, y + CASE - 1), fill=teinte)
            encre = SARCELLE if clair else CREME
            if case in surligne or case == roi_mat:
                encre = FOND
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
            img = self.fond(joues, mat=joues == len(self.coups)).copy()
        self.textes(ImageDraw.Draw(img), t)
        return img

    def textes(self, d, t):
        joueur = "Les Blancs" if self.camp == chess.WHITE else "Les Noirs"
        if t < FIN_REFLEXION:
            titre, sous = f"Mat en {self.p['mat_en']}", f"{joueur} jouent. Trouvez le premier coup."
        elif t < self.mat:
            titre, sous = "La solution", f"{joueur} forcent le mat."
        else:
            titre, sous = "Échec et mat", "Vous aviez trouvé ?"
        d.text((X0, 300), titre, font=police("ExtraBold", 124), fill=TEXTE, anchor="ls")
        d.text((X0, 390), sous, font=police("SemiBold", 42), fill=DOUX, anchor="ls")
        bas = Y0 + COTE
        if t < FIN_REFLEXION:
            reste = 1 - t / FIN_REFLEXION
            d.rounded_rectangle((X0, bas + 64, X0 + 760, bas + 84), 10, fill="#1C4147")
            if reste > 0.02:
                d.rounded_rectangle((X0, bas + 64, X0 + 760 * reste, bas + 84), 10, fill=AMBRE)
            d.text((X0 + COTE, bas + 74), str(int(np.ceil(FIN_REFLEXION - t))),
                   font=police("Bold", 64), fill=AMBRE, anchor="rm")
        else:
            x = X0
            for i, (s, texte) in enumerate(zip(self.debuts, self.san)):
                if t < s:
                    break
                blanc = (i % 2 == 0) == (self.camp == chess.WHITE)
                if i == 0 and not blanc:
                    texte = "1... " + texte
                elif blanc:
                    texte = f"{(i + (self.camp == chess.BLACK)) // 2 + 1}. {texte}"
                f = police("Bold", 56 if len(self.san) <= 3 else 42)
                d.text((x, bas + 94), texte, font=f, fill=AMBRE if i % 2 == 0 else TEXTE, anchor="ls")
                x += d.textlength(texte + "  ", font=f)
        d.text((X0, bas + 150), self.p["source"], font=police("SemiBold", 28), fill=DOUX, anchor="ls")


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

    for s in range(int(FIN_REFLEXION)):
        final = s >= FIN_REFLEXION - 5
        poser(s, note(1250 if final else 900, 0.05, 90, 0.28 if final else 0.12))
    for s in scene.debuts:
        poser(s + GLISSE - 0.04, bois())
    for i, hz in enumerate((392, 493.9, 587.3, 784)):
        poser(scene.mat + 0.15 + i * 0.09, note(hz, 1.8, 2.8, 0.16))
    piste = np.clip(piste, -0.95, 0.95)
    with wave.open(str(chemin), "wb") as w:
        w.setnchannels(1)
        w.setsampwidth(2)
        w.setframerate(f)
        w.writeframes((piste * 32767).astype("<i2").tobytes())


def fabriquer(probleme, sortie):
    scene = Scene(probleme)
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
