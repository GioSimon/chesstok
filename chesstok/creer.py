"""Crée une publication : python -m chesstok.creer --creneau matin|midi|soir [--date AAAA-MM-JJ]"""
import argparse
import csv
import datetime
import json
import shutil
from pathlib import Path
from zoneinfo import ZoneInfo

import chess

from . import textes
from .regles import verifier
from .style import tirer, type_suivant
from .video import fabriquer

RACINE = Path(__file__).resolve().parent.parent


COLONNES = ("publication", "probleme", "niveau", "type", "ton", "accroche", "texte_accroche", "palette", "rebours",
            "reflexion", "duree", "son", "solution", "fin", "abonnement", "question", "hashtags", "langue")


def legende(probleme, style):
    joueur = textes.camp(chess.Board(probleme["fen"]).turn)
    accroche = textes.ACCROCHES[style["accroche"]][1].format(s=style["reflexion"])
    return (f"{accroche}\n{textes.objectif(style['type'], joueur)}\n{textes.QUESTIONS[style['question']]}"
            f"\n\n{textes.HASHTAGS[style['hashtags']]}")


def lire_historique(racine):
    with open(racine / "historique.csv", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def creer(date, creneau, racine=RACINE):
    nom = f"{date}-{creneau}"
    dossier = racine / "publications" / nom
    if dossier.exists():
        raise SystemExit(f"Une publication existe déjà : {nom}.")
    passe = lire_historique(racine)
    for p in passe:
        p["reflexion"] = int(p["reflexion"])
    deja = {p["probleme"] for p in passe}
    libres = [p for p in json.loads((racine / "problemes.json").read_text("utf-8")) if p["id"] not in deja]
    if not libres:
        raise SystemExit("Réserve de problèmes épuisée : relancer chesstok.reserve.")
    type_ = type_suivant(passe, {p["type"] for p in libres})
    probleme = next(p for p in libres if p["type"] == type_)
    verifier(probleme)
    style = tirer(type_, passe, nom)
    dossier.mkdir(parents=True)
    try:
        scene = fabriquer(probleme, style, dossier / "video.mp4")
    except BaseException:
        shutil.rmtree(dossier)
        raise
    (dossier / "publication.json").write_text(
        json.dumps({"legende": legende(probleme, style), "style": style, "probleme": probleme},
                   ensure_ascii=False, indent=2) + "\n", "utf-8")
    ligne = {"publication": nom, "probleme": probleme["id"], "niveau": probleme["niveau"], "duree": round(scene.duree, 1), "langue": textes.LANGUE,
             "texte_accroche": textes.ACCROCHES[style["accroche"]][1].format(s=style["reflexion"]), **style}
    with open(racine / "historique.csv", "a", encoding="utf-8", newline="") as f:
        csv.DictWriter(f, COLONNES, lineterminator="\n").writerow(ligne)
    print(f"{nom} créé : {style}. Encore {len(libres) - 1} problèmes en réserve.")


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--date", type=lambda s: datetime.date.fromisoformat(s).isoformat(),
                   default=datetime.datetime.now(ZoneInfo("Europe/Paris")).date().isoformat())
    a.add_argument("--creneau", choices=("matin", "midi", "soir"), required=True)
    o = a.parse_args()
    creer(o.date, o.creneau)
