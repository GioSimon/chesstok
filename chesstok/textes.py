"""Tous les textes des vidéos, en anglais. Chaque entrée a un identifiant, repris dans historique.csv.

Ne jamais y mettre de statistique inventée (« 90% of players miss this »).
"""

LANGUE = "en"
MATS = ("mat1", "mat2", "mat3")

# identifiant: (ton, texte, types de problème concernés ou None pour tous)
ACCROCHES = {
    "up_for_it": ("défi", "You up for this?", None),
    "snack": ("humour", "Put the snack down and think", None),
    "grandma": ("humour", "Even my grandma saw it", None),
    "buffering": ("humour", "Brain still buffering?", None),
    "wake_up": ("humour", "Wakey wakey, brain cells", None),
    "spicy": ("argot", "Careful, this one's spicy", None),
    "filthy": ("argot", "There's a filthy move here", None),
    "see_it": ("défi", "Do you see it yet?", None),
    "easy_pain": ("défi", "Easy or pure pain?", None),
    "stings": ("défi", "Heads up, this one stings", None),
    "coffee": ("humour", "Coffee first, then this", None),
    "cook": ("argot", "Hold on, let me cook", None),
    "cap": ("argot", "You found it? No cap?", None),
    "clock": ("défi", "{s} seconds, chief", None),
    "family": ("humour", "Tenser than a family dinner", None),
    "wifi": ("humour", "Is your brain on airplane mode?", None),
    "king_cooked": ("argot", "This king is cooked. But how?", MATS),
    "wheres_mate": ("argot", "Yo, where's the mate?", MATS),
    "one_done": ("défi", "One move and done", ("mat1",)),
    "nose": ("humour", "It's right under your nose", ("mat1",)),
    "buckle": ("défi", "Buckle up, it's a tough one", ("mat3",)),
    "free_stuff": ("argot", "Somebody left free stuff", ("gain",)),
    "robbed": ("argot", "Who's about to get robbed?", ("gain",)),
    "sale": ("humour", "Everything must go, help yourself", ("gain",)),
}

SOLUTIONS = {
    "boom": "And boom",
    "spill": "OK, I'll spill it",
    "watch": "Watch this",
    "easy_now": "Easy now, look",
    "gift": "Here, it's on the house",
    "magic": "Abracadabra",
    "tea": "Here's the tea",
}

FINS = {
    "gg": ("GG, go next", MATS),
    "goodnight": ("And that's goodnight", MATS),
    "curtains": ("Curtains. Thank you, bye", MATS),
    "ko": ("King down", MATS),
    "nap": ("The king is taking a nap", MATS),
    "pocket": ("Straight into the pocket", ("gain",)),
    "kaching": ("Ka-ching", ("gain",)),
    "thanks": ("Thanks for the gift", ("gain",)),
    "ouch": ("Ouch, that's gotta hurt", ("gain",)),
}

ABONNEMENTS = {
    "coach": "Follow me, I'm cheaper than a coach.",
    "elo": "Follow me, your Elo will thank you.",
    "missed": "Missed it? Follow, we'll fix that.",
    "next": "Follow me, next one's coming soon.",
    "bite": "Follow me, I promise I don't bite.",
    "blunder": "Following is never a blunder.",
    "friends": "Follow me and humble your friends.",
}

QUESTIONS = {
    "time": "How long did it take you? Drop it in the comments 👇",
    "honest": "Be honest: did you find it or just wait for the answer? 😏",
    "friend": "Send this to the friend who thinks they're Magnus ♟️",
    "first": "What was your first instinct? No judgment (okay, a little) 😅",
    "rate": "Light work or brutal? Rate it out of 10 👇",
    "save": "Save this one and flex at your next club night 😎",
}

HASHTAGS = {
    "broad": "#chess #chesstok #fyp #puzzle #chikchok",
    "tactics": "#chess #chesspuzzle #chesstactics #learnontiktok #chikchok",
    "community": "#chess #chessplayer #chessgame #chesshumor #chikchok",
    "challenge": "#chess #chesschallenge #brainteaser #chesstok #chikchok",
}


# --- Énigmes de logique (les accroches et les chutes sont dans enigmes.py) ---

ABONNEMENTS_LOGIQUE = {
    "cardio": "Follow me, your brain needs cardio.",
    "pizza": "Follow me, your pizza is safe here.",
    "pain": "Follow me, more brain pain coming soon.",
    "gym": "Follow me, it's cheaper than a gym.",
    "smart": "Follow me, it looks smart on you.",
    "revenge": "Missed it? Follow me for the rematch.",
    "group": "Follow me and ruin the group chat.",
}

QUESTIONS_LOGIQUE = {
    "answer": "Lock in your answer in the comments before the reveal 👇",
    "honest": "Be honest: did you get it or just wait for the answer? 😏",
    "friend": "Send this to the friend who's always right 🙃",
    "time": "How long did it take you? Drop it in the comments 👇",
    "rate": "Light work or brutal? Rate it out of 10 👇",
    "first": "What was your first guess? No judgment (okay, a little) 😅",
}

HASHTAGS_LOGIQUE = {
    "broad": "#brainteaser #riddle #puzzle #fyp #chikchok",
    "logic": "#logic #logicpuzzle #brainteaser #learnontiktok #chikchok",
    "challenge": "#riddles #brainchallenge #canyousolveit #puzzle #chikchok",
}


def camp(blancs):
    return "White" if blancs else "Black"


def objectif(type_, joueur):
    if type_ == "gain":
        return f"{joueur} to move and win material."
    return f"{joueur} to move. Mate in {type_[-1]}."


def compte_a_rebours(reste):
    return "Last second" if reste == 1 else f"{reste} seconds left"


def niveau(valeur):
    return f"Rated {valeur}"
