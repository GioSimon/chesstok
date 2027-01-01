"""Chaque énigme doit avoir une seule réponse, et le calendrier doit rester équilibré."""
import datetime
import itertools
import json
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
from chesstok.style import type_suivant
from chesstok.video import COTE, ajuster, police

RACINE = Path(__file__).resolve().parent.parent
ORDRE = json.loads((RACINE / "logique.json").read_text("utf-8"))


class Reponses(unittest.TestCase):
    def test_toutes_controlees(self):
        for id_ in en.TOUTES:
            en.controler(id_)

    def test_controle_refuse_une_erreur(self):
        for id_, faux in (("suite-miroir", {"termes": (12, 33, 66, 132, 363, 727)}), ("suspects-vase", {"reponse": 0}),
                          ("figure-etoile", {"total": 34})):
            table = next(t for t in (en.SUITES, en.SUSPECTS, en.FIGURES) if id_ in t)
            with mock.patch.dict(table, {id_: {**table[id_], **faux}}), self.assertRaises(ValueError):
                en.controler(id_)

    def test_triangles_par_un_second_calcul(self):
        """Trois traits qui se coupent deux à deux, au lieu de trois points reliés."""
        for id_, e in en.FIGURES.items():
            if e["forme"] == "triangle":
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
    def test_trois_semaines(self):
        self.assertEqual(sorted(ORDRE), sorted(en.TOUTES))
        passe = []
        for j in range(25):
            date = (datetime.date(2027, 1, 1) + datetime.timedelta(j)).isoformat()
            for c in ("matin", "midi", "soir"):
                id_ = lo.prochaine(ORDRE, passe, date, c)
                type_ = lo.format_de(id_) if id_ else type_suivant(passe, {"mat1", "mat2", "mat3", "gain"}, c)
                passe.append({"publication": f"{date}-{c}", "probleme": id_ or "x", "type": type_})
        logique = [p for p in passe if p["probleme"] != "x"]
        self.assertEqual([p["probleme"] for p in logique], ORDRE)
        self.assertEqual(len({p["publication"][:10] for p in logique}), 21)
        self.assertEqual(logique[-1]["publication"][:10], "2027-01-21")
        cases = Counter((p["type"], p["publication"][11:]) for p in logique)
        self.assertEqual((len(cases), min(cases.values()), max(cases.values())), (9, 2, 3))
        cases = Counter((p["type"], p["publication"][11:]) for p in passe[:63] if p["probleme"] == "x")
        self.assertEqual(len(cases), 12)
        self.assertLessEqual(max(cases.values()) - min(cases.values()), 2)

    def test_creation(self):
        """creer() choisit l'énigme au bon créneau, et note la vidéo dans l'historique."""
        with TemporaryDirectory() as t:
            t = Path(t)
            (t / "publications").mkdir()
            for f in ("historique.csv", "problemes.json", "logique.json"):
                shutil.copy(RACINE / f, t)
            (t / "historique.csv").write_text(",".join(module_creer.COLONNES) + "\n", "utf-8")
            vus = []

            def faux(id_, style, sortie):
                vus.append(id_)
                return lo.SCENES[lo.format_de(id_)](id_, style)
            with mock.patch.object(lo, "fabriquer", faux), \
                    mock.patch.object(module_creer, "fabriquer", lambda p, s, o: mock.Mock(duree=1.0)):
                for c in ("matin", "midi", "soir"):
                    module_creer.creer("2027-01-01", c, t)
            self.assertEqual(vus, ORDRE[:1])
            self.assertEqual([p["type"] for p in module_creer.lire_historique(t)][0], "suite")
            pub = json.loads((t / "publications/2027-01-01-matin/publication.json").read_text("utf-8"))
            self.assertIn("What number comes next?", pub["legende"])


class Textes(unittest.TestCase):
    def test_calculs_sur_deux_lignes_au_plus(self):
        d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
        for e in en.SUITES.values():
            for n, note in zip(e["termes"], en.notes(e)):
                place = COTE - 120 - d.textlength(str(n), font=police("ExtraBold", 84))
                self.assertLessEqual(len(lo.lignes(d, note, police("Bold", 40), place)), 2, note)

    def test_tiennent_a_l_ecran(self):
        d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
        tient = lambda x, f: self.assertLessEqual(d.textlength(x, font=f), COTE, x)
        for x in [*textes.ABONNEMENTS_LOGIQUE.values(), *map(lo.question_de, en.TOUTES.values())]:
            tient(x, ajuster(d, x, "Bold", 46, 34))
        for e in en.SUSPECTS.values():
            tient(e["regle"], police("SemiBold", 34))
            for texte, _, _ in e["etapes"]:
                self.assertLessEqual(len(lo.lignes(d, texte, police("Bold", 38), COTE)), 2, texte)


if __name__ == "__main__":
    unittest.main()
