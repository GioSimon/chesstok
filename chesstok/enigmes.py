"""Les énigmes de logique et la preuve de leur réponse.

`controler()` lève ValueError si une énigme a plusieurs réponses ou si la solution affichée est fausse.
Ne jamais y mettre de statistique inventée (« 90% of people fail this »).
"""
import itertools
import json
import math
from fractions import Fraction
from pathlib import Path

# --- Suites : chaque terme découle du précédent, ou de son rang (`rang`) ---------------------------


def chiffres(n):
    return [int(c) for c in str(n)]


def retourne(n):
    return int(str(n)[::-1])


def lire(n):
    """Lecture à voix haute : 1113 se lit « three 1s, one 3 »."""
    return [(len(list(g)), c) for c, g in itertools.groupby(str(n))]


NOMBRES = ("zero", "one", "two", "three", "four", "five")
fois = lambda n: " × ".join(str(n))
plus = lambda l: " + ".join(map(str, l))



def premier(k):
    """k-ième nombre premier."""
    n = 1
    while k:
        n += 1
        k -= all(n % d for d in range(2, math.isqrt(n) + 1))
    return n


def trie(n, sens):
    return "".join(sorted(f"{n:04d}", reverse=sens))


# nom: (mode, règle, calcul montré, phrase). Mode « suite » : règle(termes déjà connus) -> terme suivant, à partir
# de `amorce` termes donnés. Mode « rang » : règle(rang) -> terme.
REGLES = {
    "produit": (1, lambda h: math.prod(chiffres(h[-1])), lambda h, s: f"{fois(h[-1])} = {s}",
                "Multiply the digits. Repeat."),
    "lecture": (1, lambda h: int("".join(f"{k}{c}" for k, c in lire(h[-1]))),
                lambda h, s: ", ".join(f"{NOMBRES[k]} {c}{'s' * (k > 1)}" for k, c in lire(h[-1])),
                "Just read each line out loud."),
    "miroir": (1, lambda h: h[-1] + retourne(h[-1]), lambda h, s: f"{h[-1]} + {retourne(h[-1])} = {s}",
               "Add the number to its own reflection."),
    "carres": (1, lambda h: sum(c * c for c in chiffres(h[-1])),
               lambda h, s: " + ".join(f"{c}²" for c in chiffres(h[-1])) + f" = {s}",
               "Square every digit, then add them up."),
    "somme": (1, lambda h: h[-1] + sum(chiffres(h[-1])), lambda h, s: f"{h[-1]} + {plus(chiffres(h[-1]))} = {s}",
              "Add the number's own digits to it."),
    "double": (1, lambda h: retourne(2 * h[-1]), lambda h, s: f"{h[-1]} × 2 = {2 * h[-1]}, flip",
               "Double it, then flip it."),
    "syracuse": (1, lambda h: 3 * h[-1] + 1 if h[-1] % 2 else h[-1] // 2,
                 lambda h, s: f"{h[-1]} × 3 + 1 = {s}" if h[-1] % 2 else f"{h[-1]} ÷ 2 = {s}",
                 "Odd: triple it, add 1. Even: cut it in half."),
    "croissant": (1, lambda h: (h[-1] + 1) * len(h), lambda h, s: f"{h[-1]} × {len(h)} + {len(h)} = {s}",
                  "Times 1 plus 1, times 2 plus 2, and so on."),
    "alterne": (1, lambda h: 2 * h[-1] if len(h) % 2 else h[-1] - 3,
                lambda h, s: f"{h[-1]} × 2 = {s}" if len(h) % 2 else f"{h[-1]} − 3 = {s}",
                "Double it, take away 3, repeat."),
    "kaprekar": (1, lambda h: int(trie(h[-1], True)) - int(trie(h[-1], False)),
                 lambda h, s: f"{trie(h[-1], True)} − {trie(h[-1], False)} = {s}",
                 "Digits sorted down, minus digits sorted up."),
    "sylvestre": (1, lambda h: h[-1] * (h[-1] - 1) + 1, lambda h, s: f"{h[-1]} × {h[-1] - 1} + 1 = {s}",
                  "Times the number just below it, plus 1."),
    "deux": (2, lambda h: h[-1] * h[-2], lambda h, s: f"{h[-2]} × {h[-1]} = {s}", "Multiply the last two."),
    "trois": (3, lambda h: sum(h[-3:]), lambda h, s: f"{plus(h[-3:])} = {s}", "Add the last three numbers."),
    "pell": (2, lambda h: 2 * h[-1] + h[-2], lambda h, s: f"2 × {h[-1]} + {h[-2]} = {s}",
             "Double the last one, add the one before."),
    "carremoins": (2, lambda h: h[-1] ** 2 - h[-2], lambda h, s: f"{h[-1]}² − {h[-2]} = {s}",
                   "Square the last one, minus the one before."),
    "envers": ("rang", lambda r: retourne(r * r), lambda r, s: f"{r}² = {r * r}", "Square numbers, written backwards."),
    "factorielle": ("rang", lambda r: math.factorial(r) + r,
                    lambda r, s: f"{' × '.join(map(str, range(1, r + 1)))} + {r}", "Multiply up to n, then add n."),
    "premiers": ("rang", lambda r: premier(r) ** 2, lambda r, s: f"{premier(r)}²", "Prime numbers, squared."),
    "rangpremier": ("rang", lambda r: r * premier(r), lambda r, s: f"{r} × {premier(r)}",
                    "1, 2, 3... times the prime numbers."),
    "puissance": ("rang", lambda r: r ** r, lambda r, s: f"{r} to the power {r}", "Each number to its own power."),
    "cubes": ("rang", lambda r: r ** 3 - r, lambda r, s: f"{r}³ − {r}", "A cube, minus its own side."),
    "deuxmoins": ("rang", lambda r: 2 ** r - r, lambda r, s: f"{2 ** r} − {r}", "Powers of 2, minus 1, 2, 3, 4..."),
    "binaire": ("rang", lambda r: int(f"{r:b}"), lambda r, s: f"{r} in binary", "Just counting. In binary."),
}


def derouler(regle, depart, n=6):
    """Les n premiers termes ; `depart` est un rang ou la liste des termes donnés."""
    mode, f = REGLES[regle][:2]
    if mode == "rang":
        return tuple(f(depart + i) for i in range(n))
    h = list(depart)
    while len(h) < n:
        h.append(f(h))
    return tuple(h)


SUITES = {
    "suite-produit": {
        "regle": "produit", "termes": (679, 378, 168, 48, 32, 6),
        "accroche": "Looks random. It's not.", "chute": "Sneaky, right?",
        "style": {"palette": "marine", "solution": "spill", "abonnement": "cardio", "son": "marimba", "rebours": "barre"}},
    "suite-miroir": {
        "regle": "miroir", "termes": (12, 33, 66, 132, 363, 726),
        "accroche": "It starts nice. It doesn't last.", "chute": "Mirror, mirror"},
    "suite-carres": {
        "regle": "carres", "termes": (4, 16, 37, 58, 89, 145),
        "accroche": "Your calculator won't save you", "chute": "Digits did this"},
    "suite-envers": {
        "regle": "envers", "rang": 2, "termes": (4, 9, 61, 52, 63, 94),
        "accroche": "Something's off here", "chute": "Backwards. Rude, I know"},
    "suite-lecture": {
        "regle": "lecture", "termes": (3, 13, 1113, 3113, 132113, 1113122113),
        "accroche": "Say it out loud. Trust me.", "chute": "No math. Zero. Sorry"},
    "suite-somme": {
        "regle": "somme", "termes": (47, 58, 71, 79, 95, 109),
        "accroche": "Primes? Nope. Keep looking.", "chute": "It was feeding itself"},
    "suite-double": {
        "regle": "double", "termes": (13, 62, 421, 248, 694, 8831),
        "accroche": "This one cooked my brain", "chute": "Double, flip, cry"},
}

# --- Suspects : un seul coupable (ou gagnant), des phrases vraies ou fausses ----------------------
# Chaque phrase est une fonction (coupable, vérités) -> bool ; `condition` est la règle annoncée.

SUSPECTS = {
    "suspects-pizza": {
        "noms": ("Mia", "Zoe", "Leo", "Sam"), "question": "One of them ate the last slice. Who?",
        "regle": "Each statement is either true or false.",
        "dits": (("Zoe did it.", lambda q, v: q == 1), ("Leo did it.", lambda q, v: q == 2),
                 ("Mia is lying.", lambda q, v: not v[0]),
                 ("Exactly one of us is telling the truth.", lambda q, v: sum(v) == 1)),
        "reponse": 2, "verites": "FTTF",
        "etapes": (("Mia and Leo contradict each other, so exactly one of them is right.", (0, 2), ""),
                   ("If Sam were right too, that would make two. So Sam is lying.", (3,), "3"),
                   ("So the number of truths isn't one. Zoe has to be right too.", (1,), "31"),
                   ("Zoe says Leo did it. Case closed.", (2,), "0123")),
        "accroche": "Pizza crime. Four suspects.", "chute": "Guilty, but honest",
        "style": {"palette": "brique", "solution": "tea", "abonnement": "pizza", "son": "coeur", "rebours": "points"}},
    "suspects-chargeur": {
        "noms": ("Ava", "Ben", "Cal", "Dan"), "question": "Who stole the phone charger?",
        "regle": "Only one of them is telling the truth.", "condition": lambda q, v: sum(v) == 1,
        "dits": (("It was Ben.", lambda q, v: q == 1), ("It was Dan.", lambda q, v: q == 3),
                 ("It wasn't me.", lambda q, v: q != 2), ("Ben is lying.", lambda q, v: not v[1])),
        "reponse": 2, "verites": "FFFT",
        "etapes": (("Dan calls Ben a liar, so exactly one of those two is right.", (1, 3), ""),
                   ("Only one truth allowed, and they used it up. Ava and Cal are lying.", (0, 2), "02"),
                   ("Cal says “it wasn't me”. That's a lie. Got you, Cal.", (2,), "0123")),
        "accroche": "At 3% battery, this is serious", "chute": "Cal, give it back"},
    "suspects-frites": {
        "noms": ("Ivy", "Jon", "Kim", "Lou"), "question": "Who ate my fries?",
        "regle": "Only one of them is lying.", "condition": lambda q, v: sum(v) == 3,
        "dits": (("Jon did it.", lambda q, v: q == 1), ("Kim did it.", lambda q, v: q == 2),
                 ("Ivy is telling the truth.", lambda q, v: v[0]), ("It wasn't me.", lambda q, v: q != 3)),
        "reponse": 1, "verites": "TFTT",
        "etapes": (("Ivy and Jon blame different people. They can't both be right.", (0, 1), ""),
                   ("So the only liar is Ivy or Jon. Kim and Lou are honest.", (2, 3), "23"),
                   ("Kim vouches for Ivy, so Ivy is right. Jon ate the fries.", (1,), "0123")),
        "accroche": "I left for two minutes", "chute": "Jon owes me fries"},
    "suspects-compte": {
        "noms": ("Abe", "Bea", "Cleo", "Dex"), "question": "Who's telling the truth?",
        "regle": "Each statement is either true or false.", "sans_coupable": True,
        "dits": (("Exactly one of us is lying.", lambda q, v: sum(v) == 3),
                 ("Exactly two of us are lying.", lambda q, v: sum(v) == 2),
                 ("Exactly three of us are lying.", lambda q, v: sum(v) == 1),
                 ("All four of us are lying.", lambda q, v: sum(v) == 0)),
        "reponse": 2, "verites": "FFTF",
        "etapes": (("Four different counts. At most one of them can be right.", (0, 1, 2, 3), ""),
                   ("If all four lied, Dex would be right. Contradiction, so Dex is lying.", (3,), "3"),
                   ("So exactly one is honest, and three are lying. That's what Cleo said.", (2,), "0123")),
        "accroche": "Nobody here is helping", "chute": "Trust Cleo. Only Cleo"},
    "suspects-honnete": {
        "noms": ("Ada", "Bo", "Cam"), "question": "Only one is honest. Who?",
        "regle": "Each statement is either true or false.", "sans_coupable": True,
        "dits": (("Bo is lying.", lambda q, v: not v[1]), ("Cam is lying.", lambda q, v: not v[2]),
                 ("Ada and Bo are both lying.", lambda q, v: not v[0] and not v[1])),
        "reponse": 1, "verites": "FTF",
        "etapes": (("Say Ada is honest. Then Bo lies, which makes Cam honest.", (0, 1, 2), ""),
                   ("But Cam says Ada is lying. Contradiction, so Ada is the liar.", (0, 2), "0"),
                   ("Ada lies, so Bo is honest. And Bo says Cam is lying too.", (1,), "012")),
        "accroche": "Everybody's calling everybody a liar", "chute": "Bo was right all along"},
    "suspects-course": {
        "noms": ("Max", "Nia", "Omar", "Pia"), "question": "Only the winner is honest. Who won?",
        "regle": "One winner. The other three are lying.",
        "condition": lambda q, v: all(v[i] == (i == q) for i in range(4)),
        "dits": (("Nia won.", lambda q, v: q == 1), ("Omar or I won.", lambda q, v: q in (1, 2)),
                 ("Pia is lying.", lambda q, v: not v[3]), ("Max didn't win.", lambda q, v: q != 0)),
        "reponse": 3, "verites": "FFFT",
        "etapes": (("If Max had won, “Nia won” would be a lie. So Max lost, and lied: Nia lost too.", (0,), "0"),
                   ("Nia lost, so Nia is lying too. Omar didn't win either.", (1,), "01"),
                   ("Only Pia is left, and Pia's line checks out.", (3,), "0123")),
        "accroche": "The losers are all lying", "chute": "Pia, clean win"},
    "suspects-vase": {
        "noms": ("Ruby", "Seth", "Theo", "Uma"), "question": "Who broke grandma's vase?",
        "regle": "Exactly two of them are lying.", "condition": lambda q, v: sum(v) == 2,
        "dits": (("It was Theo or Uma.", lambda q, v: q in (2, 3)), ("It was Uma.", lambda q, v: q == 3),
                 ("It was Ruby.", lambda q, v: q == 0), ("Theo is lying.", lambda q, v: not v[2])),
        "reponse": 2, "verites": "TFFT",
        "etapes": (("Uma calls Theo a liar, so exactly one of them lies.", (2, 3), ""),
                   ("The other lie is Ruby's or Seth's. But if Seth is right, so is Ruby.", (0, 1), ""),
                   ("So Seth lies and Ruby doesn't: it's Theo or Uma, but not Uma.", (0, 1), "01"),
                   ("That leaves Theo. Run, Theo.", (2,), "0123")),
        "accroche": "Grandma wants a name", "chute": "Theo's grounded forever"},
}


def mondes(e):
    """Tous les couples (coupable, vérités) sans contradiction."""
    n = len(e["noms"])
    condition = e.get("condition", lambda q, v: True)
    return [(q, v) for q in ([None] if e.get("sans_coupable") else range(n))
            for v in itertools.product((True, False), repeat=n)
            if condition(q, v) and all(v[i] == f(q, v) for i, (_, f) in enumerate(e["dits"]))]


# --- Figures : compter les triangles ou les carrés ------------------------------------------------

def pentagone(cx=0.5, cy=0.54, r=0.483):
    return [(cx + r * math.sin(2 * math.pi * i / 5), cy - r * math.cos(2 * math.pi * i / 5)) for i in range(5)]


def grille(n, x=0.0, y=0.0, cote=1.0):
    k = [i * cote / n for i in range(n + 1)]
    return [((x, y + i), (x + cote, y + i)) for i in k] + [((x + i, y), (x + i, y + cote)) for i in k]


def entre(p, q, t):
    return p[0] + (q[0] - p[0]) * t, p[1] + (q[1] - p[1]) * t


HAUT = math.sqrt(3) / 2
A, B, C = (0.5, 0.07), (0.0, 0.07 + HAUT), (1.0, 0.07 + HAUT)
LOSANGE = [((0, .5), (.5, 0)), ((.5, 0), (1, .5)), ((1, .5), (.5, 1)), ((.5, 1), (0, .5))]
DIAGONALES = [((0, 0), (1, 1)), ((0, 1), (1, 0))]
HEXA = [(.5 + .5 * math.sin(math.pi * i / 3), .5 - .5 * math.cos(math.pi * i / 3)) for i in range(6)]

FIGURES = {
    "figure-etoile": {
        "forme": "triangle", "total": 35, "traits": list(itertools.combinations(pentagone(), 2)),
        "accroche": "Count them. I dare you.", "chute": "35. Go on, recount",
        "style": {"palette": "violet", "solution": "watch", "abonnement": "pain", "son": "horloge", "rebours": "chiffre"}},
    "figure-grille": {
        "forme": "square", "total": 40,
        "traits": grille(4) + grille(2, .375, .125, .25) + grille(2, .375, .625, .25),
        "accroche": "You'll say 16. Cute.", "chute": "40. Yes, really"},
    "figure-pyramide": {
        "forme": "triangle", "total": 27,
        "traits": [s for t in (.25, .5, .75, 1) for s in
                   ((entre(A, B, t), entre(A, C, t)), (entre(B, A, t), entre(B, C, t)), (entre(C, A, t), entre(C, B, t)))],
        "accroche": "Don't forget the upside-down ones", "chute": "27. Seven upside down"},
    "figure-vitrail": {
        "forme": "triangle", "total": 44, "traits": grille(2) + DIAGONALES + LOSANGE,
        "accroche": "You'll lose count. I did.", "chute": "44. My eyes hurt"},
    "figure-losange": {
        "forme": "square", "total": 31, "traits": grille(4) + LOSANGE,
        "accroche": "Tilt your head for this one", "chute": "31. The tilted one counts"},
    "figure-eventail": {
        "forme": "triangle", "total": 42,
        "traits": [(A, B), (B, C), (C, A)] + [(B, entre(C, A, i / 4)) for i in (1, 2, 3)]
                  + [(C, entre(B, A, i / 3)) for i in (1, 2)],
        "accroche": "Eight lines. That's all.", "chute": "42. Obviously"},
    "figure-hexagone": {
        "forme": "triangle", "total": 32,
        "traits": [(HEXA[i], HEXA[(i + k) % 6]) for k in (1, 2) for i in range(6)],
        "accroche": "Pretty star. Ugly count.", "chute": "32. Who got it?"},
}


def croisement(s, t):
    """Point commun de deux segments non parallèles, ou None."""
    (ax, ay), (bx, by) = s
    (cx, cy), (dx, dy) = t
    det = (bx - ax) * (dy - cy) - (by - ay) * (dx - cx)
    if abs(det) < 1e-9:
        return None
    u = ((cx - ax) * (dy - cy) - (cy - ay) * (dx - cx)) / det
    v = ((cx - ax) * (by - ay) - (cy - ay) * (bx - ax)) / det
    if min(u, v) < -1e-9 or max(u, v) > 1 + 1e-9:
        return None
    return ax + u * (bx - ax), ay + u * (by - ay)


def aire(pts):
    return abs(sum(a[0] * b[1] - b[0] * a[1] for a, b in zip(pts, (*pts[1:], pts[0])))) / 2


def pareil(p, q):
    return math.dist(p, q) < 1e-6


def formes(traits, forme):
    """Tous les triangles ou carrés (même inclinés) dont les côtés suivent les traits, du plus petit au plus grand."""
    points = []
    for a, b in itertools.combinations(traits, 2):
        p = croisement(a, b)
        if p and not any(pareil(p, q) for q in points):
            points.append(p)
    relies = set()
    for a, b in traits:
        sur = [i for i, p in enumerate(points) if abs(math.dist(a, p) + math.dist(p, b) - math.dist(a, b)) < 1e-9]
        relies |= set(itertools.permutations(sur, 2))
    if forme == "triangle":
        trouves = [t for t in itertools.combinations(range(len(points)), 3)
                   if all(c in relies for c in itertools.combinations(t, 2)) and aire([points[i] for i in t]) > 1e-6]
    else:
        vus = {}
        for i, j in relies:
            (x, y), (u, v) = points[i], points[j]
            k, l = (next((n for n, p in enumerate(points) if pareil(p, q)), None)
                    for q in ((u - v + y, v + u - x), (x - v + y, y + u - x)))
            if None not in (k, l) and {(j, k), (k, l), (l, i)} <= relies:
                vus[frozenset((i, j, k, l))] = (i, j, k, l)
        trouves = vus.values()

    def cle(pts):
        gx, gy = (sum(p[i] for p in pts) / len(pts) for i in (0, 1))
        return round(aire(pts), 5), math.atan2(gx - .5, .5 - gy) % (2 * math.pi), round(gy, 5)
    return sorted(([points[i] for i in t] for t in trouves), key=cle)


# --- Contrôle -------------------------------------------------------------------------------------

def notes(e):
    """(ligne, calcul montré), dans l'ordre de la solution."""
    mode, _, note, _ = REGLES[e["regle"]]
    t = e["termes"]
    if mode == "rang":
        return [(i, note(e["rang"] + i, x)) for i, x in enumerate(t)]
    return [(i - 1, note(list(t[:i]), t[i])) for i in range(mode, 6)]


def depart(e):
    mode = REGLES[e["regle"]][0]
    return e["rang"] if mode == "rang" else e["termes"][:mode]


def autres_reponses(termes):
    """Réponses que donnerait une autre règle, connue ou très simple, aux mêmes cinq termes."""
    v, trouvees = [Fraction(x) for x in termes[:5]], set()
    for nom, (mode, *_) in REGLES.items():
        for d in range(1, 13) if mode == "rang" else [termes[:mode]]:
            try:
                t = derouler(nom, d)
            except (ValueError, KeyError, IndexError):  # règle sans objet pour ces nombres
                continue
            if t[:5] == tuple(termes[:5]):
                trouvees.add(t[5])
    d1 = [b - a for a, b in zip(v, v[1:])]
    d2 = [b - a for a, b in zip(d1, d1[1:])]
    if len(set(d2)) == 1:  # polynôme de degré 2 au plus
        trouvees.add(v[4] + d1[3] + d2[0])
    if d1[0] and all(d1[i + 1] * d1[0] == d1[i] * d1[1] for i in range(3)):  # u' = a·u + b
        trouvees.add(v[4] + d1[3] * d1[1] / d1[0])
    det = v[1] * v[1] - v[0] * v[2]
    if det:  # u'' = p·u' + q·u
        p, q = (v[2] * v[1] - v[0] * v[3]) / det, (v[1] * v[3] - v[2] * v[2]) / det
        if v[4] == p * v[3] + q * v[2]:
            trouvees.add(p * v[4] + q * v[3])
    return trouvees - {termes[5]}


def controler(id_):
    e = TOUTES[id_]
    if "termes" in e:
        t = tuple(e["termes"])
        if t != derouler(e["regle"], depart(e)):
            raise ValueError(f"{id_} : la règle donne {derouler(e['regle'], depart(e))}")
        if autres_reponses(t):
            raise ValueError(f"{id_} : une autre règle donne {autres_reponses(t)}")
    elif "dits" in e:
        verites = tuple(c == "T" for c in e["verites"])
        if mondes(e) != [(None if e.get("sans_coupable") else e["reponse"], verites)]:
            raise ValueError(f"{id_} : solutions trouvées {mondes(e)}")
        if e.get("sans_coupable") and [i for i, v in enumerate(verites) if v] != [e["reponse"]]:
            raise ValueError(f"{id_} : plusieurs personnes honnêtes")
        if len(e["etapes"][-1][2]) != len(e["noms"]):
            raise ValueError(f"{id_} : verdicts incomplets")
    else:
        if len(formes(e["traits"], e["forme"])) != e["total"]:
            raise ValueError(f"{id_} : total faux")


# --- Réserve produite par generer.py --------------------------------------------------------------

def figure(base, args, sans=()):
    """Figure d'une famille, dont on retire les traits `sans`."""
    traits = BASES[base](*args)
    return [t for i, t in enumerate(traits) if i not in sans]


def etages(n):
    return [(A, B), (B, C), (C, A)] + [s for t in (i / n for i in range(1, n)) for s in (
        (entre(A, B, t), entre(A, C, t)), (entre(B, A, t), entre(B, C, t)), (entre(C, A, t), entre(C, B, t)))]


# Les bords viennent en premier : generer.py ne les retire jamais.
BASES = {
    "eventail": lambda a, b: [(A, B), (B, C), (C, A)] + [(B, entre(C, A, i / (a + 1))) for i in range(1, a + 1)]
                             + [(C, entre(B, A, i / (b + 1))) for i in range(1, b + 1)],
    "pyramide": etages,
    "etoile": lambda: [(p, q) for k in (1, 2) for p, q in zip(pentagone(), pentagone()[k:] + pentagone()[:k])],
    "vitrail": lambda n: bords_dabord(grille(n)) + DIAGONALES + LOSANGE,
    "hexagone": lambda: [(HEXA[i], HEXA[(i + k) % 6]) for k in (1, 2) for i in range(6)]
                        + [(HEXA[i], HEXA[i + 3]) for i in range(3)],
    "grille": lambda n, *boites: bords_dabord(grille(n))
                                 + [t for x, y in boites for t in grille(2, x / (2 * n), y / (2 * n), 1 / n)],
}


def bords_dabord(traits):
    bord = lambda t: any(t[0][i] == t[1][i] and t[0][i] in (0, 1) for i in (0, 1))
    return sorted(traits, key=lambda t: not bord(t))


def liste(noms, moi, qui):
    mots = ["me" if i == moi else noms[i] for i in qui]
    return " or ".join(mots)


def phrase_de(noms, moi, dit):
    genre, x = dit
    return {"oui": lambda: f"It was {liste(noms, moi, x)}.", "non": lambda: f"It wasn't {liste(noms, moi, x)}.",
            "ment": lambda: f"{noms[x]} is lying.", "vrai": lambda: f"{noms[x]} is telling the truth."}[genre]()


def test_de(dit):
    genre, x = dit
    return {"oui": lambda q, v: q in x, "non": lambda q, v: q not in x,
            "ment": lambda q, v: not v[x], "vrai": lambda q, v: v[x]}[genre]


CONDITIONS = {
    "un_vrai": ("Only one of them is telling the truth.", lambda q, v: sum(v) == 1),
    "deux_vrais": ("Two are telling the truth. Two are lying.", lambda q, v: sum(v) == 2),
    "un_faux": ("Only one of them is lying.", lambda q, v: sum(v) == 3),
    "coupable_honnete": ("The culprit is the only honest one.", lambda q, v: all(x == (i == q) for i, x in enumerate(v))),
    "coupable_menteur": ("The culprit is the only liar.", lambda q, v: all(x != (i == q) for i, x in enumerate(v))),
}


def si_coupable(specs, q):
    """Vérité de chaque phrase si q est coupable ; les renvois d'une phrase à l'autre ne bouclent jamais."""
    v = {}
    while len(v) < len(specs):
        avant = len(v)
        for i, (genre, x) in enumerate(specs):
            if genre in ("oui", "non") or x in v:
                v[i] = test_de((genre, x))(q, v)
        if len(v) == avant:
            raise ValueError("phrases en boucle")
    return tuple(v[i] for i in range(len(specs)))


def suspects(noms, specs, condition, reponse, **reste):
    """Complète un problème de suspects de la réserve ; la solution essaie chaque suspect tour à tour."""
    regle, test = CONDITIONS[condition]
    lettres = lambda v: "".join("FT"[x] for x in v)
    etapes = []
    for q in [i for i in range(len(noms)) if i != reponse]:
        v = si_coupable(specs, q)
        if test(q, v):
            raise ValueError(f"{noms[q]} pourrait aussi être coupable")
        if condition == "coupable_honnete":
            faute = f"{noms[q]} would be lying" if not v[q] else \
                f"{next(n for i, n in enumerate(noms) if v[i] and i != q)} would be honest too"
        elif condition == "coupable_menteur":
            faute = f"{noms[q]} would be honest" if v[q] else \
                f"{next(n for i, n in enumerate(noms) if not v[i] and i != q)} would be lying too"
        else:
            n = sum(v) if condition != "un_faux" else len(v) - sum(v)
            mot = ("truth" if condition != "un_faux" else "lie") + "s" * (n != 1)
            faute = f"we'd get {NOMBRES[n] if n else 'zero'} {mot}"
        etapes.append((f"If {noms[q]} did it, {faute}. Nope.", (q,), "0123", lettres(v)))
    verites = lettres(si_coupable(specs, reponse))
    etapes.append((f"If {noms[reponse]} did it, everything fits. Found you.", (reponse,), "0123", verites))
    return {"noms": noms, "regle": regle, "condition": test, "reponse": reponse, "verites": verites, "etapes": etapes,
            "dits": [(phrase_de(noms, i, s), test_de(s)) for i, s in enumerate(specs)], **reste}


def completer(id_, e):
    if id_.startswith("suspects-"):
        return suspects(**e)
    if id_.startswith("figure-"):
        return {**e, "traits": figure(e["base"], e["args"], e["sans"])}
    return e


RESERVE = Path(__file__).resolve().parent.parent / "enigmes.json"


def charger():
    """Énigmes écrites à la main, puis réserve, dans l'ordre de publication."""
    reserve = json.loads(RESERVE.read_text("utf-8")) if RESERVE.exists() else {}
    return {**SUITES, **SUSPECTS, **FIGURES, **{i: completer(i, e) for i, e in reserve.items()}}


TOUTES = charger()


def format_de(id_):
    return id_.split("-")[0]
