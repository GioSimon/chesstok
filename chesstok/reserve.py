"""Complète problemes.json depuis la base Lichess (CC0).

pip install zstandard, puis : python -m chesstok.reserve lichess_db_puzzle.csv.zst --nombre 130
(--nombre : problèmes à ajouter pour chaque type)
"""
import argparse
import csv
import io
import json

import chess
import zstandard

from .creer import RACINE
from .regles import verifier

# type: (thème Lichess exigé, niveau minimum, niveau maximum)
TYPES = {"mat1": ("mateIn1", 1100, 1700), "mat2": ("mateIn2", 1400, 1800),
         "mat3": ("mateIn3", 1400, 1900), "gain": ("short", 1300, 1800)}
TACTIQUES = {"fork", "skewer", "pin", "discoveredAttack"}


def type_de(ligne):
    themes, niveau = set(ligne["Themes"].split()), int(ligne["Rating"])
    if int(ligne["Popularity"]) < 90 or int(ligne["NbPlays"]) < 1000:
        return None
    for type_, (theme, mini, maxi) in TYPES.items():
        if theme in themes and mini <= niveau <= maxi and (type_ != "gain" or (themes & TACTIQUES and "mate" not in themes)):
            return type_
    return None


def convertir(ligne, type_):
    """Dans la base Lichess, le premier coup est celui de l'adversaire."""
    plateau = chess.Board(ligne["FEN"])
    coups = ligne["Moves"].split()
    plateau.push_uci(coups[0])
    return {"id": ligne["PuzzleId"], "type": type_, "niveau": int(ligne["Rating"]), "fen": plateau.fen(),
            "solution": coups[1:],
            "source": f"lichess.org/training/{ligne['PuzzleId']} · niveau {ligne['Rating']}"}


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("base")
    a.add_argument("--nombre", type=int, default=130)
    o = a.parse_args()
    fichier = RACINE / "problemes.json"
    reserve = json.loads(fichier.read_text("utf-8"))
    connus, ajoutes = {p["id"] for p in reserve}, dict.fromkeys(TYPES, 0)
    with open(o.base, "rb") as f:
        flux = io.TextIOWrapper(zstandard.ZstdDecompressor().stream_reader(f), "utf-8")
        for ligne in csv.DictReader(flux):
            if min(ajoutes.values()) == o.nombre:
                break
            type_ = type_de(ligne)
            if not type_ or ajoutes[type_] == o.nombre or ligne["PuzzleId"] in connus:
                continue
            probleme = convertir(ligne, type_)
            try:
                verifier(probleme)
            except ValueError:
                continue
            reserve.append(probleme)
            ajoutes[type_] += 1
    fichier.write_text("[\n" + ",\n".join(json.dumps(p, ensure_ascii=False) for p in reserve) + "\n]\n", "utf-8")
    print(f"Ajoutés : {ajoutes}. Total : {len(reserve)}.")
