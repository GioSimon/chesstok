"""Tire le style d'une vidéo en évitant ce qui a servi récemment."""
import random

from . import textes

PALETTES = {
    # fond, piste, case claire, case foncée, accent, texte, texte doux, roi mat
    "petrole": ("#0F2A2E", "#1C4147", "#EFE4CC", "#5C8B83", "#F2B544", "#FBF6EA", "#A9C2BD", "#D9503F"),
    "violet": ("#1E1638", "#33285A", "#E9E2F5", "#8873C2", "#FFC857", "#F7F3FF", "#B9AEDB", "#E5484D"),
    "brique": ("#3A1412", "#5A2622", "#F6E3D0", "#B8604A", "#FFD166", "#FFF4E8", "#DDB3A3", "#FF8FA3"),
    "craie": ("#F3EEE3", "#DDD5C4", "#FBF8F0", "#8FA9C4", "#C0341A", "#1C1B19", "#5F5A51", "#E5604D"),
    "foret": ("#16281B", "#27432E", "#EDF0D8", "#6F9A57", "#FF9F5A", "#F6F8EA", "#B2C7A9", "#E5484D"),
    "marine": ("#0E1B3A", "#1D3263", "#E6EDF7", "#5179B8", "#FF8A6B", "#F3F7FF", "#A9BCDD", "#E5484D"),
}
TYPES = ("mat2", "gain", "mat1", "mat3")
REBOURS = ("barre", "points", "chiffre")
SONS = ("horloge", "marimba", "coeur")
REFLEXION = {"mat1": (7, 9), "mat2": (11, 13, 15), "mat3": (15, 18), "gain": (10, 12, 14)}


def choisir(cle, options, passe, alea):
    """Au hasard parmi les options, sauf celles vues récemment (la moitié au plus)."""
    options = list(options)
    recents = [p[cle] for p in reversed(passe) if p.get(cle) in options]
    recents = set(recents[: max(1, len(options) // 2)]) if len(options) > 1 else set()
    return alea.choice([o for o in options if o not in recents])


def tirer(type_, passe, graine):
    alea = random.Random(graine)
    pour = lambda table: [k for k, v in table.items() if v[-1] is None or type_ in v[-1]]
    options = {"palette": PALETTES, "accroche": pour(textes.ACCROCHES), "solution": textes.SOLUTIONS,
               "fin": pour(textes.FINS), "abonnement": textes.ABONNEMENTS, "question": textes.QUESTIONS,
               "hashtags": textes.HASHTAGS, "rebours": REBOURS, "son": SONS, "reflexion": REFLEXION[type_]}
    style = {"type": type_, **{k: choisir(k, o, passe, alea) for k, o in options.items()}}
    style["ton"] = textes.ACCROCHES[style["accroche"]][0]
    return style


def type_suivant(passe, disponibles, creneau=None):
    """Fait tourner les 4 types. Avec un créneau, équilibre aussi les types à cet horaire."""
    vus = [p["type"] for p in passe]
    age = {t: next((i for i, v in enumerate(reversed(vus)) if v == t), 10**6 - TYPES.index(t)) for t in TYPES}
    choix = [t for t in TYPES if t in disponibles]
    if creneau is None:
        return max(choix, key=age.get)
    ici = [p["type"] for p in passe if p["publication"].endswith("-" + creneau)]
    # Jamais l'un des deux derniers types d'échecs, sauf s'il ne reste qu'eux.
    recents = [v for v in reversed(vus) if v in TYPES][:2]
    choix = [t for t in choix if t not in recents] or choix
    return max(choix, key=lambda t: (-ici.count(t), age[t]))
