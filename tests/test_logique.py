"""Chaque énigme doit avoir une seule réponse, et le calendrier doit rester équilibré."""
import datetime
import itertools
import shutil
import unittest
from collections import Counter
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import mock

from PIL import Image, ImageDraw

from chesstok import creer as module_creer
from chesstok import enigmes as en
from chesstok import logique as lo
from chesstok import textes
from chesstok.video import COTE, ajuster, police

RACINE = Path(__file__).resolve().parent.parent


class Reponses(unittest.TestCase):
    def test_toutes_controlees(self):
        for id_ in en.TOUTES:
            en.controler(id_)

    def test_controle_refuse_une_erreur(self):
        for id_, faux in (("suite-miroir", {"termes": (12, 33, 66, 132, 363, 727)}), ("suspects-vase", {"reponse": 0}),
                          ("figure-etoile", {"total": 34})):
            with mock.patch.dict(en.TOUTES, {id_: {**en.TOUTES[id_], **faux}}), self.assertRaises(ValueError):
                en.controler(id_)

    def test_triangles_par_un_second_calcul(self):
        """Trois traits qui se coupent deux à deux, au lieu de trois points reliés."""
        for id_, e in en.TOUTES.items():
            if e.get("forme") == "triangle":
                n = 0
                for a, b, c in itertools.combinations(e["traits"], 3):
                    pts = (en.croisement(a, b), en.croisement(b, c), en.croisement(a, c))
                    n += None not in pts and en.aire(pts) > 1e-6
                self.assertEqual(n, e["total"], id_)

    def test_carres_par_un_second_calcul(self):
        # Grille 4x4 : 16+9+4+1 ; plus 5 par petite grille, ou 1 carré incliné.
        self.assertEqual(en.FIGURES["figure-grille"]["total"], 30 + 5 + 5)
        self.assertEqual(en.FIGURES["figure-losange"]["total"], 30 + 1)


class Calendrier(unittest.TestCase):
    def test_un_mois_sans_repetition(self):
        passe = []
        for j in range(31):
            date = (datetime.date(2027, 1, 2) + datetime.timedelta(j)).isoformat()
            for c in lo.CRENEAUX:
                id_, _ = lo.prochaine(passe, date, c)
                passe.append({"publication": f"{date}-{c}", "probleme": id_, "type": en.format_de(id_)})
            self.assertEqual(len({p["type"] for p in passe[-3:]}), 3)
        self.assertEqual(len({p["probleme"] for p in passe}), 93)
        cases = Counter((p["type"], p["publication"][11:]) for p in passe)
        self.assertEqual((len(cases), min(cases.values()), max(cases.values())), (9, 10, 11))

    def test_reserve_epuisee(self):
        with self.assertRaises(SystemExit):
            lo.prochaine([{"probleme": i} for i in en.TOUTES], "2027-01-02", "matin")

    def test_creation_de_trois_videos(self):
        with TemporaryDirectory() as t:
            t = Path(t)
            (t / "publications").mkdir()
            shutil.copy(RACINE / "historique.csv", t)
            # Deux formats sans encodage, un vrai fichier pour le troisième.
            vrai, appels = lo.fabriquer, []

            def rapide(id_, style, sortie):
                appels.append(id_)
                return vrai(id_, style, sortie) if len(appels) == 1 else lo.SCENES[en.format_de(id_)](id_, style)
            avant = len(module_creer.lire_historique(t))
            with mock.patch.object(lo, "fabriquer", rapide):
                for c in lo.CRENEAUX:
                    module_creer.creer("2030-01-01", c, t)
                with self.assertRaises(SystemExit):
                    module_creer.creer("2030-01-01", "matin", t)
            self.assertEqual((t / "publications/2030-01-01-matin/video.mp4").read_bytes()[4:8], b"ftyp")
            lignes = module_creer.lire_historique(t)[avant:]
            self.assertEqual({x["type"] for x in lignes}, {"suite", "suspects", "figure"})
            self.assertEqual([x["probleme"] for x in lignes], appels)


class Textes(unittest.TestCase):
    def test_calculs_sur_deux_lignes_au_plus(self):
        d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
        for e in (e for e in en.TOUTES.values() if "termes" in e):
            for i, note in en.notes(e):
                place = COTE - 120 - d.textlength(str(e["termes"][i]), font=police("ExtraBold", 84))
                self.assertLessEqual(len(lo.lignes(d, note, police("Bold", 40), place)), 2, note)

    def test_tiennent_a_l_ecran(self):
        d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
        tient = lambda x, f: self.assertLessEqual(d.textlength(x, font=f), COTE, x)
        for x in [*textes.ABONNEMENTS_LOGIQUE.values(), *map(lo.question_de, en.TOUTES.values())]:
            tient(x, ajuster(d, x, "Bold", 46, 34))
        for e in (e for e in en.TOUTES.values() if "dits" in e):
            tient(e["regle"], police("SemiBold", 34))
            for texte, *_ in e["etapes"]:
                self.assertLessEqual(len(lo.lignes(d, texte, police("Bold", 38), COTE)), 2, texte)

    def test_accroches_et_chutes_sur_deux_lignes(self):
        d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
        for e in en.TOUTES.values():
            for x in (e["accroche"], e["chute"]):
                self.assertLessEqual(len(lo.lignes(d, x, police("ExtraBold", 64), COTE)), 2, x)

    def test_rien_sur_les_echecs(self):
        for id_ in en.TOUTES:
            style = lo.tirer(id_, [])
            texte = lo.legende(id_, style) + textes.SOLUTIONS[style["solution"]] + en.TOUTES[id_]["chute"]
            self.assertNotRegex(texte.lower(), r"chess|magnus|elo\b|blunder|mate\b|\bking\b")


if __name__ == "__main__":
    unittest.main()
