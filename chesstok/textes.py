"""Tous les textes des vidéos. Chaque entrée a un identifiant, repris dans historique.csv.

Ne jamais y mettre de statistique inventée (« 90 % des joueurs ratent ce coup »).
"""

# identifiant: (ton, texte, types de problème concernés ou None pour tous)
ACCROCHES = {
    "chaud": ("défi", "T'es chaud ou pas ?", None),
    "kebab": ("humour", "Pose ton kebab et réfléchis", None),
    "daron": ("humour", "Même ton daron l'a vu", None),
    "pls": ("argot", "Cerveau en PLS ?", None),
    "neurones": ("humour", "Allez, on réveille les neurones", None),
    "patate": ("humour", "Attention, c'est chaud patate", None),
    "ouf": ("argot", "Y'a un coup de ouf", None),
    "captes": ("argot", "Tu captes le truc ?", None),
    "galere": ("défi", "Easy ou grosse galère ?", None),
    "pique": ("défi", "Attention, ça pique", None),
    "cafe": ("humour", "Un café, et au taf", None),
    "sauce": ("argot", "Vas-y, envoie la sauce", None),
    "genre": ("défi", "Fais pas genre t'as trouvé", None),
    "chrono": ("défi", "{s} secondes, chef", None),
    "belle_mere": ("humour", "Plus tendu qu'un repas de famille", None),
    "wifi": ("humour", "Ton cerveau capte la 5G ?", None),
    "roi_cuit": ("argot", "Le roi est cuit, mais comment ?", ("mat1", "mat2", "mat3")),
    "ou_mat": ("argot", "Wesh, il est où le mat ?", ("mat1", "mat2", "mat3")),
    "basta": ("défi", "Un coup et basta", ("mat1",)),
    "sous_nez": ("humour", "Il est juste sous ton nez", ("mat1",)),
    "costaud": ("défi", "Accroche-toi, c'est du costaud", ("mat3",)),
    "matos": ("argot", "Y'a du matos à gratter", ("gain",)),
    "pigeon": ("argot", "Qui va se faire pigeonner ?", ("gain",)),
    "soldes": ("humour", "C'est les soldes, sers-toi", ("gain",)),
}

SOLUTIONS = {
    "bim": "Et là, bim",
    "soluce": "Allez, la soluce",
    "balance": "OK, je balance tout",
    "regarde": "Mate-moi ça",
    "tranquille": "Tranquille, regarde",
    "cadeau": "Tiens, c'est cadeau",
    "magie": "Abracadabra",
}

FINS = {
    "ciao": ("Et c'est ciao", ("mat1", "mat2", "mat3")),
    "plie": ("Plié, emballé", ("mat1", "mat2", "mat3")),
    "rideau": ("Rideau, merci bonsoir", ("mat1", "mat2", "mat3")),
    "ko": ("Le roi est KO", ("mat1", "mat2", "mat3")),
    "sieste": ("Le roi part à la sieste", ("mat1", "mat2", "mat3")),
    "poche": ("Et hop, dans la poche", ("gain",)),
    "monnaie": ("Par ici la monnaie", ("gain",)),
    "merci": ("Merci pour le cadeau", ("gain",)),
    "carotte": ("Carotte, ça fait mal", ("gain",)),
}

ABONNEMENTS = {
    "coach": "Abonne-toi, c'est moins cher qu'un coach.",
    "elo": "Abonne-toi, ton Elo te dira merci.",
    "seche": "T'as séché ? Abonne-toi, on bosse ça.",
    "suite": "Abonne-toi, la suite arrive vite.",
    "mord": "Abonne-toi, promis on mord pas.",
    "echec": "T'abonner, c'est jamais un échec.",
    "potes": "Abonne-toi et mets la misère à tes potes.",
}

QUESTIONS = {
    "temps": "T'as mis combien de temps ? Balance en commentaire 👇",
    "honnete": "Sois honnête : t'as trouvé ou t'as attendu la fin ? 😏",
    "pote": "Envoie ça au pote qui se prend pour Kasparov ♟️",
    "premier": "C'était quoi ton premier réflexe ? Dis tout, on juge pas (trop) 😅",
    "note": "Facile ou relou ? Mets une note sur 10 👇",
    "sauve": "Garde la vidéo sous le coude pour frimer au club 😎",
}

HASHTAGS = {
    "large": "#echecs #chess #pourtoi #jeu",
    "tactique": "#echecs #tactique #chesspuzzle #apprendresurtiktok",
    "francais": "#echecs #echecsfrancais #jeudechecs #humour",
    "defi": "#echecs #defi #casse_tete #chesstok",
}


def objectif(type_, joueur):
    if type_ == "gain":
        return f"{joueur} jouent et gagnent du matériel."
    return f"{joueur} jouent. Mat en {type_[-1]}."
