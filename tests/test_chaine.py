import json
import os
import shutil
import sys
import threading
import unittest
from http.server import BaseHTTPRequestHandler, HTTPServer
from pathlib import Path
from tempfile import TemporaryDirectory
from unittest import mock

RACINE = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(RACINE))
import envoyer
from collections import Counter
from chesstok import textes
from chesstok.creer import COLONNES, creer, lire_historique
from chesstok.style import REFLEXION, tirer, type_suivant
from chesstok.video import COTE, ajuster
from chesstok.regles import verifier
from chesstok.reserve import convertir

OPERA = json.loads((RACINE / "problemes.json").read_text("utf-8"))[0]


class FauxBuffer(BaseHTTPRequestHandler):
    recus, statut, canaux = [], "sent", 1

    def log_message(self, *a):
        pass

    def do_POST(self):
        corps = self.rfile.read(int(self.headers["Content-Length"]))
        self.recus.append((self.path, dict(self.headers), corps))
        if self.path == "/uploads":
            rep = {"id": "v1", "status": "ready"}
        else:
            q = json.loads(corps)["query"]
            if "account" in q:
                d = {"account": {"organizations": [{"id": "o1"}]}}
            elif "channels" in q:
                d = {"channels": [{"id": f"c{i}", "name": f"n{i}", "service": "tiktok"} for i in range(self.canaux)]
                     + [{"id": "x", "name": "x", "service": "twitter"}]}
            elif "createPost" in q:
                d = {"createPost": {"post": {"id": "p1"}}}
            else:
                d = {"posts": {"edges": [{"node": {"id": "p1", "status": self.statut, "externalLink": "u",
                                                   "error": {"message": "non"}}}]}}
            rep = {"data": d}
        self.send_response(201)
        self.end_headers()
        self.wfile.write(json.dumps(rep).encode())


class Envoi(unittest.TestCase):
    def setUp(self):
        self.tmp = TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        self.d = Path(self.tmp.name) / "2026-01-01"
        self.d.mkdir()
        (self.d / "video.mp4").write_bytes(b"\0\0\0\x20ftypisom")
        (self.d / "publication.json").write_text(json.dumps({"legende": 'Mat "en" 2\n#echecs'}), "utf-8")
        s = HTTPServer(("127.0.0.1", 0), FauxBuffer)
        threading.Thread(target=s.serve_forever, daemon=True).start()
        self.addCleanup(s.server_close)
        self.addCleanup(s.shutdown)
        base = f"http://127.0.0.1:{s.server_port}"
        FauxBuffer.recus, FauxBuffer.statut, FauxBuffer.canaux = [], "sent", 1
        for p in (mock.patch.object(envoyer, "API", base + "/"), mock.patch.object(envoyer, "DEPOT", base + "/uploads"),
                  mock.patch.object(envoyer.time, "sleep"),
                  mock.patch.dict(os.environ, {"BUFFER_API_KEY": "k", "PUBLICATION_ACTIVE": "oui",
                                               "no_proxy": "127.0.0.1", "BUFFER_CANAL": ""})):
            p.start()
            self.addCleanup(p.stop)

    def test_envoi_complet_puis_pas_de_doublon(self):
        envoyer.main(self.d)
        depot = next(r for r in FauxBuffer.recus if r[0] == "/uploads")
        self.assertEqual(depot[2], (self.d / "video.mp4").read_bytes())
        q = next(json.loads(r[2])["query"] for r in FauxBuffer.recus if b"createPost" in r[2])
        self.assertIn(r'text: "Mat \"en\" 2\n#echecs"', q)
        self.assertIn('channelId: "c0"', q)
        n = len(FauxBuffer.recus)
        envoyer.main(self.d)
        self.assertEqual(len(FauxBuffer.recus), n)

    def test_a_blanc_par_defaut(self):
        os.environ["PUBLICATION_ACTIVE"] = ""
        envoyer.main(self.d)
        self.assertEqual(FauxBuffer.recus, [])
        self.assertFalse((self.d / "envoi.json").exists())

    def test_refus_tiktok_visible_et_recu_conserve(self):
        FauxBuffer.statut = "error"
        with self.assertRaises(SystemExit) as e:
            envoyer.main(self.d)
        self.assertIn("non", str(e.exception))
        self.assertTrue((self.d / "envoi.json").exists())

    def test_plusieurs_comptes_refuses(self):
        FauxBuffer.canaux = 2
        with self.assertRaises(SystemExit):
            envoyer.main(self.d)
        self.assertFalse(any(b"createPost" in r[2] for r in FauxBuffer.recus))


class Generation(unittest.TestCase):
    def test_creation_sans_repetition(self):
        with TemporaryDirectory() as t:
            t = Path(t)
            (t / "publications").mkdir()
            (t / "historique.csv").write_text(",".join(COLONNES) + "\n", "utf-8")
            shutil.copy(RACINE / "problemes.json", t)
            (t / "problemes.json").write_text(json.dumps([OPERA]), "utf-8")
            creer("2026-01-01", "matin", t)
            self.assertEqual((t / "publications/2026-01-01-matin/video.mp4").read_bytes()[4:8], b"ftyp")
            self.assertEqual(lire_historique(t)[0]["probleme"], OPERA["id"])
            with self.assertRaises(SystemExit):
                creer("2026-01-01", "matin", t)
            with self.assertRaises(SystemExit):
                creer("2026-01-01", "midi", t)
            self.assertFalse((t / "publications/2026-01-01-midi").exists())

    def test_mauvaise_solution_refusee(self):
        with self.assertRaises(ValueError):
            verifier({**OPERA, "solution": ["d1d7", "e6d7", "b3b8"]})

    def test_format_lichess(self):
        # Même position, un demi-coup plus tôt : 15... Cxd7.
        p = convertir({"PuzzleId": "abc", "FEN": "4kb1r/p2B1ppp/4qn2/4p1B1/4P3/1Q6/PPP2PPP/2KR4 b k - 0 15",
                       "Moves": "f6d7 b3b8 d7b8 d1d8", "Rating": "1500"}, "mat2")
        self.assertEqual(p["fen"], OPERA["fen"])
        verifier(p)


class Variete(unittest.TestCase):
    def test_rotation_et_absence_de_repetition(self):
        passe = []
        for i in range(120):
            t = type_suivant(passe, set(REFLEXION))
            passe.append(tirer(t, passe, str(i)))
        self.assertEqual(set(Counter(p["type"] for p in passe).values()), {30})
        # Chaque type passe à chaque créneau.
        self.assertEqual(len({(i % 3, p["type"]) for i, p in enumerate(passe)}), 12)
        for cle in ("palette", "accroche", "solution", "abonnement", "question"):
            self.assertTrue(all(a[cle] != b[cle] for a, b in zip(passe, passe[1:])), cle)
        self.assertEqual({p["accroche"] for p in passe}, set(textes.ACCROCHES))

    def test_textes_tiennent_dans_la_largeur(self):
        from PIL import Image, ImageDraw
        d = ImageDraw.Draw(Image.new("RGB", (10, 10)))
        sous = list(textes.ABONNEMENTS.values()) + [textes.objectif(t, "Les Blancs") for t in REFLEXION]
        for x in sous:
            self.assertLessEqual(d.textlength(x, font=ajuster(d, x, "Bold", 46, 34)), COTE, x)


if __name__ == "__main__":
    unittest.main()
