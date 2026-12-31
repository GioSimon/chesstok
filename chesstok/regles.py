"""Vérification des problèmes et notation française."""
import chess

LETTRES = str.maketrans("KQRBN", "RDTFC")


def san_fr(plateau, coup):
    return plateau.san(coup).translate(LETTRES)


def coups_gagnants(plateau, n):
    """Coups qui forcent le mat en n coups au plus, quelle que soit la défense."""
    gagnants = []
    for coup in list(plateau.legal_moves):
        plateau.push(coup)
        if plateau.is_checkmate():
            ok = True
        elif n == 1 or plateau.is_game_over():
            ok = False
        else:
            ok = True
            for defense in list(plateau.legal_moves):
                plateau.push(defense)
                ok = bool(coups_gagnants(plateau, n - 1))
                plateau.pop()
                if not ok:
                    break
        plateau.pop()
        if ok:
            gagnants.append(coup)
    return gagnants


VALEURS = {chess.PAWN: 1, chess.KNIGHT: 3, chess.BISHOP: 3, chess.ROOK: 5, chess.QUEEN: 9, chess.KING: 0}


def materiel(plateau, camp):
    return sum(VALEURS[p.piece_type] * (1 if p.color == camp else -1) for p in plateau.piece_map().values())


def verifier(probleme):
    """Lève ValueError si la solution ne tient pas ce que la vidéo annonce."""
    plateau = chess.Board(probleme["fen"])
    if not plateau.is_valid():
        raise ValueError("position illégale")
    camp, type_ = plateau.turn, probleme["type"]
    avant = materiel(plateau, camp)
    solution = [chess.Move.from_uci(u) for u in probleme["solution"]]
    fin = plateau.copy()
    for coup in solution:
        if coup not in fin.legal_moves:
            raise ValueError(f"coup illégal : {coup}")
        fin.push(coup)
    if type_ == "gain":
        # Le meilleur coup vient de l'analyse de Lichess ; on contrôle ici le gain affiché.
        if len(solution) != 3 or fin.is_checkmate() or materiel(fin, camp) - avant < 2:
            raise ValueError("pas de gain de matériel net")
        return
    n = int(type_[-1])
    if len(solution) != 2 * n - 1 or not fin.is_checkmate():
        raise ValueError("la solution ne finit pas par un mat en n")
    if n > 1 and coups_gagnants(plateau, n - 1):
        raise ValueError("un mat plus court existe")
    if n <= 2:
        if coups_gagnants(plateau, n) != [solution[0]]:
            raise ValueError("la clé n'est pas unique ou ne force pas le mat")
        return
    # Mat en 3 : la clé doit être un échec, pour que toutes les défenses soient vérifiables.
    if not plateau.gives_check(solution[0]):
        raise ValueError("clé sans échec")
    plateau.push(solution[0])
    for defense in list(plateau.legal_moves):
        plateau.push(defense)
        if not coups_gagnants(plateau, n - 1):
            raise ValueError("une défense échappe au mat")
        plateau.pop()
