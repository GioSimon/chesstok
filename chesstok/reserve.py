"""Remplit problemes.json depuis la base Lichess (CC0).

pip install zstandard, puis : python -m chesstok.reserve lichess_db_puzzle.csv.zst --nombre 400
"""
import argparse
import csv
import io
import json

import chess
import zstandard

from .creer import RACINE
from .regles import verifier


def convertir(ligne):
    """Dans la base Lichess, le premier coup est celui de l'adversaire."""
    plateau = chess.Board(ligne["FEN"])
    coups = ligne["Moves"].split()
    plateau.push_uci(coups[0])
    return {"id": ligne["PuzzleId"], "fen": plateau.fen(), "solution": coups[1:], "mat_en": 2,
            "source": f"Problème lichess.org/training/{ligne['PuzzleId']}"}


def retenu(ligne, mini, maxi):
    return ("mateIn2" in ligne["Themes"].split() and mini <= int(ligne["Rating"]) <= maxi
            and int(ligne["Popularity"]) >= 90 and int(ligne["NbPlays"]) >= 1000)


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("base")
    a.add_argument("--nombre", type=int, default=400)
    a.add_argument("--mini", type=int, default=1400)
    a.add_argument("--maxi", type=int, default=1800)
    o = a.parse_args()
    fichier = RACINE / "problemes.json"
    reserve = json.loads(fichier.read_text("utf-8"))
    connus, ajoutes = {p["id"] for p in reserve}, 0
    with open(o.base, "rb") as f:
        flux = io.TextIOWrapper(zstandard.ZstdDecompressor().stream_reader(f), "utf-8")
        for ligne in csv.DictReader(flux):
            if ajoutes == o.nombre:
                break
            if ligne["PuzzleId"] in connus or not retenu(ligne, o.mini, o.maxi):
                continue
            probleme = convertir(ligne)
            try:
                verifier(probleme)
            except ValueError:
                continue
            reserve.append(probleme)
            ajoutes += 1
    fichier.write_text(json.dumps(reserve, ensure_ascii=False, indent=1) + "\n", "utf-8")
    print(f"{ajoutes} problèmes ajoutés, {len(reserve)} au total.")
