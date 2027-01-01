"""Remplit la réserve d'énigmes : python -m chesstok.generer --nombre 30

Ajoute 30 énigmes par format à enigmes.json (30 jours à trois vidéos par jour). Chaque réponse est vérifiée par
`controler` avant d'être gardée, et rien de déjà présent n'est repris.
"""
import argparse
import itertools
import json
import random

from . import enigmes as en

ACCROCHES_SUITE = (
    "You think you've got it. Nope.", "The last one is pure evil", "Stare at it. It stares back.",
    "There's a rule. Find it.", "Don't overthink it. Or do.", "I needed a snack for this one",
    "Numbers with trust issues", "It's not what you think", "Your first idea is wrong",
    "My math teacher lied to me", "Okay, this one's rude", "No calculator. Just vibes.",
    "Who hurt this sequence?", "Brain on, phone up", "Take your time. Not too much.", "Pattern hunters, this is yours",
)
CHUTES_SUITE = (
    "And there it is", "Told you it was rude", "So simple it hurts", "You can breathe now", "Obvious now, right?",
    "I'll see myself out", "Number crimes, solved", "Did you get it?", "Your brain did a lap", "Okay, that was mean",
    "Worth the headache?",
)
ACCROCHES_FIGURE = (
    "Your eyes are lying to you", "Count twice. Trust me.", "You missed one. At least.", "Looks easy. It's not.",
    "Grab a pen. Seriously.", "I counted this four times", "Small ones, big ones, sneaky ones",
    "This drawing ruined my evening", "First answer? Probably wrong.", "Zoom in. Then zoom out.",
    "Fingers on the screen, go", "One of them is hiding", "Your friends will all disagree", "Say a number. Any number.",
)
CHUTES_FIGURE = (
    "{n}. Not one less", "{n}. Were you close?", "{n}. I checked twice", "{n}. Told you", "{n}. Count again",
    "{n}. Nice try though", "{n}. Yep, all of them", "{n}. Screenshot it", "{n}. No refunds",
)
# identifiant: (question, accroche, chute)
AFFAIRES = {
    "biscuit": ("Who took the last cookie?", "The cookie jar is empty", "{n}, crumbs don't lie"),
    "wifi": ("Who changed the wifi password?", "No wifi. Nobody's confessing.", "{n}, type it in. Now"),
    "telecommande": ("Who hid the TV remote?", "The remote is gone. Again.", "{n}, we missed the show"),
    "cafe": ("Who finished the coffee?", "No coffee. Things get ugly.", "{n}, go make some more"),
    "spoiler": ("Who spoiled the ending?", "Spoilers in the group chat", "{n}, you're muted"),
    "plante": ("Who forgot to water the plant?", "The plant didn't make it", "{n}, say sorry to the fern"),
    "chaussette": ("Who stole my left sock?", "One sock. Four suspects.", "{n}, my foot is cold"),
    "gateau": ("Who licked the cake frosting?", "Someone licked the cake", "{n}, we saw the spoon"),
    "selfie": ("Who cut me out of the photo?", "I got cropped. By family.", "{n}, that's cold"),
    "glace": ("Who put the empty tub back?", "Empty ice cream. Still in there.", "{n}, straight to jail"),
    "alarme": ("Who set an alarm for 4 AM?", "4 AM. On a Sunday.", "{n}, sleep outside"),
    "playlist": ("Who put the kazoo song on?", "The party died at track 4", "{n}, hand over the phone"),
    "parapluie": ("Who took my umbrella?", "It's raining. I'm soaked.", "{n}, hope you're dry"),
    "sandwich": ("Who ate my labeled sandwich?", "It had my name on it", "{n}, can you even read?"),
    "chat": ("Who fed the cat twice?", "The cat is suspiciously happy", "{n}, the cat says thanks"),
    "puzzle": ("Who hid the last puzzle piece?", "999 pieces. Not 1,000.", "{n}, check your pocket"),
    "douche": ("Who used all the hot water?", "Cold shower. Hot anger.", "{n}, enjoy the bill"),
    "ballon": ("Who kicked the ball over the fence?", "The neighbor is not happy", "{n}, go ring the bell"),
    "chips": ("Who opened my chips?", "Open bag. Zero chips.", "{n}, orange fingers"),
    "message": ("Who replied-all to 300 people?", "300 emails before lunch", "{n}, log off"),
    "lumiere": ("Who left the lights on all night?", "The bill just arrived", "{n}, it's on you"),
    "pull": ("Who shrank my favorite sweater?", "It fits the dog now", "{n}, you owe me a sweater"),
    "monopoly": ("Who robbed the Monopoly bank?", "The bank is missing 500", "{n}, go directly to jail"),
    "sonnette": ("Who rang the bell and ran?", "Ding dong. Nobody there.", "{n}, nice sprint"),
}
PRENOMS = ("Ava Ben Cal Dan", "Ivy Jon Kim Lou", "Gus Hana Ian Joy", "Eli Fay Gil Hope", "Nora Otis Pam Quinn",
           "Rosa Sid Tess Vic", "Abe Cleo Dex Eve", "Kai Lena Milo Nell", "Omar Peg Ray Sue", "Tia Uri Val Wes")
# Départs essayés par règle : nombres, amorces ou rangs.
DEPARTS = {
    **{r: [(n,) for n in range(2, 90)] for r in ("carres", "miroir", "somme", "double", "syracuse", "alterne")},
    "produit": [(n,) for n in range(600, 1000)], "kaprekar": [(n,) for n in range(1000, 9999, 7)],
    "croissant": [(n,) for n in range(1, 8)], "sylvestre": [(2,), (3,)], "lecture": [(n,) for n in (2, 5, 4, 7)],
    "deux": list(itertools.product(range(1, 5), range(2, 6))), "pell": list(itertools.product(range(1, 6), range(2, 8))),
    "trois": list(itertools.product(range(1, 6), repeat=3)), "carremoins": [(1, 2), (1, 3), (2, 3), (5, 3)],
    "envers": [4], "factorielle": [1, 2], "rangpremier": [1, 2], "puissance": [1],
    "cubes": [2, 3], "deuxmoins": [1, 2, 3], "binaire": [2, 5],
}
# Règles neuves d'abord, puis celles des énigmes écrites à la main.
ORDRE = ("syracuse", "rangpremier", "deux", "kaprekar", "factorielle", "pell", "croissant", "binaire", "carremoins",
         "alterne", "sylvestre", "cubes", "trois", "deuxmoins", "puissance", "carres", "miroir", "produit",
         "somme", "envers", "double", "lecture")
CANDIDATES = [  # base, arguments, forme, nombre de traits de bord, traits retirés au plus
    ("eventail", (3, 3), "triangle", 3, 1), ("grille", (4, (1, 1), (5, 5)), "square", 4, 1),
    ("vitrail", (2,), "triangle", 4, 2), ("hexagone", (), "triangle", 6, 3), ("pyramide", (5,), "triangle", 3, 2),
    ("etoile", (), "triangle", 5, 1), ("vitrail", (4,), "square", 4, 1), ("eventail", (4, 2), "triangle", 3, 1),
    ("grille", (5,), "square", 4, 2), ("vitrail", (3,), "triangle", 4, 2), ("pyramide", (4,), "triangle", 3, 1),
    ("grille", (4, (3, 1), (1, 5), (5, 5)), "square", 4, 1), ("eventail", (4, 1), "triangle", 3, 0),
    ("grille", (3, (1, 1), (3, 3)), "square", 4, 0), ("eventail", (2, 2), "triangle", 3, 0),
]


def garder(nouvelles, id_, e):
    """Garde l'énigme si elle passe le contrôle."""
    try:
        en.TOUTES[id_] = en.completer(id_, e)
        en.controler(id_)
    except ValueError:
        en.TOUTES.pop(id_, None)
        return False
    nouvelles[id_] = e
    return True


def suites(nombre, alea):
    nouvelles = {}
    deja = {tuple(e["termes"]) for e in en.TOUTES.values() if "termes" in e}
    utilisees = [e["regle"] for e in en.TOUTES.values() if "termes" in e]
    regles = sorted(ORDRE, key=lambda r: (utilisees.count(r), ORDRE.index(r)))
    departs = {r: alea.sample(d, len(d)) if len(d) > 5 else list(d) for r, d in DEPARTS.items()}
    for r in itertools.cycle(regles):
        if len(nouvelles) == nombre or not any(departs.values()):
            return nouvelles
        while departs[r]:
            d = departs[r].pop(0)
            t = en.derouler(r, d)
            impairs = sum(x % 2 for x in t[:5])
            if (t in deja or len(set(t)) < 6 or max(t) > 10 ** 9 and r != "lecture" or min(t) < (r != "produit")
                    or r in ("miroir", "double") and max(t) > 99999 or r == "syracuse" and not 2 <= impairs <= 3
                    or sum(b == 2 * a for a, b in zip(t, t[1:5])) > 2  # aurait l'air d'un simple doublement
                    or any(len(set(t) & set(x)) > 3 for x in deja)):  # deux suites presque pareilles
                continue
            i = len(utilisees) + len(nouvelles)
            e = {"regle": r, "termes": t, "accroche": ACCROCHES_SUITE[i % len(ACCROCHES_SUITE)],
                 "chute": CHUTES_SUITE[i % len(CHUTES_SUITE)], **({"rang": d} if isinstance(d, int) else {})}
            if garder(nouvelles, f"suite-{r}-{'-'.join(map(str, d if isinstance(d, tuple) else (d,)))}", e):
                deja.add(t)
                break


def phrases(alea):
    """Quatre phrases dont au moins une parle d'une autre."""
    specs = []
    for i in range(4):
        autres = [j for j in range(4) if j != i]
        specs.append(alea.choice((
            ("oui", (alea.choice(autres),)), ("oui", tuple(sorted(alea.sample(range(4), 2), key=lambda j: j != i))),
            ("non", (i,)), ("non", (alea.choice(autres),)),
            ("ment", alea.choice(autres)), ("ment", alea.choice(autres)), ("vrai", alea.choice(autres)))))
    return specs


def problemes_de_suspects(nombre, alea):
    nouvelles, conditions = {}, list(en.CONDITIONS)
    faits = [i for i in en.TOUTES if i.startswith("suspects-")]
    vus = {str(e["dits"]) for e in en.TOUTES.values() if "dits" in e}
    while len(nouvelles) < nombre:
        i = len(faits) + len(nouvelles)
        affaire = list(AFFAIRES)[(i - len(en.SUSPECTS)) % len(AFFAIRES)]
        question, accroche, chute = AFFAIRES[affaire]
        noms, reponse, condition = PRENOMS[i % len(PRENOMS)].split(), alea.randrange(4), conditions[i % len(conditions)]
        specs = phrases(alea)
        genres = [g for g, _ in specs]
        dits = [en.phrase_de(noms, j, s) for j, s in enumerate(specs)]
        renvois = genres.count("ment") + genres.count("vrai")
        # Ni trop direct, ni illisible ; un renvoi mutuel donnerait des phrases en boucle.
        if not 1 <= renvois <= 2 or len(set(dits)) < 4 or genres.count("non") > 1 or str(dits) in vus:
            continue
        try:
            cas = [en.si_coupable(specs, q) for q in range(4)]
        except ValueError:
            continue
        # Aucune phrase inutile (toujours vraie ou toujours fausse).
        if any(len({v[j] for v in cas}) == 1 for j in range(4)):
            continue
        # Si la vérité de deux phrases coïncide toujours, l'une n'apporte rien.
        if len({tuple(v[j] for v in cas) for j in range(4)}) < 4:
            continue
        e = {"noms": noms, "specs": specs, "condition": condition, "reponse": reponse, "question": question,
             "accroche": accroche, "chute": chute.format(n=noms[reponse])}
        if garder(nouvelles, f"suspects-{affaire}-{i}", e):
            vus.add(str(dits))
    return nouvelles


def figures(nombre, alea):
    nouvelles = {}
    deja = {(e.get("base", i.split("-")[1]), e["total"]) for i, e in en.TOUTES.items() if "forme" in e}
    i = sum("forme" in e for e in en.TOUTES.values())
    files = []
    for base, args, forme, bords, retraits in CANDIDATES:
        n = len(en.figure(base, args))
        if base == "grille":  # un petit carré entamé aurait l'air d'un défaut : on ne retire que les grands traits
            n = 2 * (args[0] + 1)
        choix = [s for k in range(retraits + 1) for s in itertools.combinations(range(bords, n), k)]
        files.append((base, args, forme, choix[:1] + alea.sample(choix[1:], min(40, len(choix) - 1))))
    while len(nouvelles) < nombre and any(f[3] for f in files):
        for base, args, forme, choix in files:
            while choix and len(nouvelles) < nombre:
                sans = choix.pop(0)
                total = len(en.formes(en.figure(base, args, sans), forme))
                if not 18 <= total <= 64 or (base, total) in deja:
                    continue
                e = {"forme": forme, "total": total, "base": base, "args": args, "sans": sans,
                     "accroche": ACCROCHES_FIGURE[i % len(ACCROCHES_FIGURE)],
                     "chute": CHUTES_FIGURE[i % len(CHUTES_FIGURE)].format(n=total)}
                if garder(nouvelles, f"figure-{base}-{total}-{i}", e):
                    deja.add((base, total))
                    i += 1
                    break
    return nouvelles


def generer(nombre):
    reserve = json.loads(en.RESERVE.read_text("utf-8")) if en.RESERVE.exists() else {}
    alea = random.Random(len(reserve))
    for produire in (suites, problemes_de_suspects, figures):
        nouvelles = produire(nombre, alea)
        print(f"{produire.__name__} : {len(nouvelles)} ajoutées")
        reserve.update(nouvelles)
    lignes = [f"{json.dumps(i)}: {json.dumps(e, ensure_ascii=False)}" for i, e in reserve.items()]
    en.RESERVE.write_text("{\n" + ",\n".join(lignes) + "\n}\n", "utf-8")


if __name__ == "__main__":
    a = argparse.ArgumentParser()
    a.add_argument("--nombre", type=int, default=30)
    generer(a.parse_args().nombre)
