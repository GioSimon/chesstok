"""Crée une publication : python -m chesstok.creer --creneau matin|midi|soir [--date AAAA-MM-JJ]"""
import argparse
import csv
import datetime
import json
import shutil
from pathlib import Path
from zoneinfo import ZoneInfo

from . import logique, textes
from .enigmes import TOUTES, controler

RACINE = Path(__file__).resolve().parent.parent


COLONNES = ("publication", "probleme", "niveau", "type", "ton", "accroche", "texte_accroche", "palette", "rebours",
            "reflexion", "duree", "son", "solution", "fin", "abonnement", "question", "hashtags", "langue")


def lire_historique(racine):
    with open(racine / "historique.csv", encoding="utf-8", newline="") as f:
        return list(csv.DictReader(f))


def creer(date, creneau, racine=RACINE):
    nom = f"{date}-{creneau}"
    dossier = racine / "publications" / nom
    if dossier.exists():
        raise SystemExit(f"Une publication existe déjà : {nom}.")
    passe = lire_historique(racine)
    enigme, jours = logique.prochaine(passe, date, creneau)
    controler(enigme)
    style = logique.tirer(enigme, passe)
    dossier.mkdir(parents=True)
    try:
        scene = logique.fabriquer(enigme, style, dossier / "video.mp4")
    except BaseException:
        shutil.rmtree(dossier)
        raise
    (dossier / "publication.json").write_text(
        json.dumps({"legende": logique.legende(enigme, style), "style": style, "probleme": {"id": enigme}},
                   ensure_ascii=False, indent=2) + "\n", "utf-8")
    ligne = {"publication": nom, "probleme": enigme, "niveau": "", "duree": round(scene.duree, 1),
             "langue": textes.LANGUE, "texte_accroche": TOUTES[enigme]["accroche"], **style}
    with open(racine / "historique.csv", "a", encoding="utf-8", newline="") as f:
        csv.DictWriter(f, COLONNES, lineterminator="\n").writerow(ligne)
    print(f"{nom} créé : {enigme}. Encore {jours} jours d'énigmes en réserve.")


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--date", type=lambda s: datetime.date.fromisoformat(s).isoformat(),
                   default=datetime.datetime.now(ZoneInfo("Europe/Paris")).date().isoformat())
    a.add_argument("--creneau", choices=logique.CRENEAUX, required=True)
    o = a.parse_args()
    creer(o.date, o.creneau)
