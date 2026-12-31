"""Chaque énigme doit avoir une seule réponse."""
import itertools
import unittest
from fractions import Fraction

from chesstok import logique as lo


class Reponses(unittest.TestCase):
    def test_suite(self):
        s = lo.SUITE
        self.assertTrue(all(lo.produit_chiffres(a) == b for a, b in zip(s, s[1:])))
        # Aucune règle courante ne donne une autre réponse à partir des cinq termes affichés.
        v = [Fraction(x) for x in s[:5]]
        a = (v[2] - v[1]) / (v[1] - v[0])
        self.assertNotEqual(v[3], a * v[2] + v[1] - a * v[0])  # u' = a·u + b
        d2 = [v[i + 2] - 2 * v[i + 1] + v[i] for i in range(3)]
        self.assertNotEqual(d2[0], d2[1])  # polynôme de degré 2
        self.assertNotEqual(d2[1] - d2[0], d2[2] - d2[1])  # degré 3
        det = v[1] * v[1] - v[0] * v[2]
        p, q = (v[2] * v[1] - v[0] * v[3]) / det, (v[1] * v[3] - v[2] * v[2]) / det
        self.assertEqual((v[2], v[3]), (p * v[1] + q * v[0], p * v[2] + q * v[1]))
        self.assertNotEqual(v[4], p * v[3] + q * v[2])  # u'' = p·u' + q·u

    def test_pizza(self):
        self.assertEqual(lo.coupables(), [("Leo", (False, True, True, False))])
        self.assertEqual(lo.Pizza.ETAPES[-1][2], dict(enumerate(lo.coupables()[0][1])))

    def test_triangles(self):
        sommets = lo.pentagone()
        self.assertEqual(len(lo.triangles(sommets)), 35)
        # Second calcul, par les points : trois points non alignés, reliés deux à deux par un trait.
        traits = list(itertools.combinations(sommets, 2))
        points = []
        for a, b in itertools.combinations(traits, 2):
            p = lo.croisement(a, b)
            if p and all(abs(p[0] - q[0]) + abs(p[1] - q[1]) > 1e-6 for q in points):
                points.append(p)
        self.assertEqual(len(points), 10)
        relies = lambda p, q: any(lo.aire((*s, p)) < 1e-9 and lo.aire((*s, q)) < 1e-9 for s in traits)
        n = sum(lo.aire(t) > 1e-6 and all(relies(*c) for c in itertools.combinations(t, 2))
                for t in itertools.combinations(points, 3))
        self.assertEqual(n, 35)


if __name__ == "__main__":
    unittest.main()
