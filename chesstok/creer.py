"""Crée une publication : python -m chesstok.creer --creneau matin|midi|soir [--date AAAA-MM-JJ]"""
import argparse
import datetime
import json
import shutil
from pathlib import Path
from zoneinfo import ZoneInfo

import chess

from .regles import verifier
from .video import fabriquer

RACINE = Path(__file__).resolve().parent.parent


def legende(probleme):
    joueur = "les Blancs" if chess.Board(probleme["fen"]).turn else "les Noirs"
    return (f"Mat en {probleme['mat_en']} : {joueur} jouent. Quel est le premier coup ? "
            "La solution est à la fin de la vidéo.\n\n#echecs #chess #problemedechecs #tactique")


def creer(date, creneau, racine=RACINE):
    nom = f"{date}-{creneau}"
    dossier = racine / "publications" / nom
    if dossier.exists():
        raise SystemExit(f"Une publication existe déjà : {nom}.")
    deja = {json.loads(f.read_text("utf-8"))["probleme"]["id"]
            for f in (racine / "publications").glob("*/publication.json")}
    problemes = json.loads((racine / "problemes.json").read_text("utf-8"))
    probleme = next((p for p in problemes if p["id"] not in deja), None)
    if probleme is None:
        raise SystemExit("Réserve de problèmes épuisée : relancer chesstok.reserve.")
    verifier(probleme)
    dossier.mkdir(parents=True)
    try:
        fabriquer(probleme, dossier / "video.mp4")
    except BaseException:
        shutil.rmtree(dossier)
        raise
    (dossier / "publication.json").write_text(
        json.dumps({"legende": legende(probleme), "probleme": probleme}, ensure_ascii=False, indent=2) + "\n", "utf-8")
    restants = len(problemes) - len(deja) - 1
    print(f"{dossier.relative_to(racine)} créé (problème {probleme['id']}). Encore {restants} problèmes en réserve.")


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--date", type=lambda s: datetime.date.fromisoformat(s).isoformat(),
                   default=datetime.datetime.now(ZoneInfo("Europe/Paris")).date().isoformat())
    a.add_argument("--creneau", choices=("matin", "midi", "soir"), required=True)
    o = a.parse_args()
    creer(o.date, o.creneau)
