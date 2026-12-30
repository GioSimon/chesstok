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


def verifier(probleme):
    """Lève ValueError si le problème n'est pas un mat en n correct, à clé unique."""
    plateau = chess.Board(probleme["fen"])
    if not plateau.is_valid():
        raise ValueError("position illégale")
    n = probleme["mat_en"]
    solution = [chess.Move.from_uci(u) for u in probleme["solution"]]
    if len(solution) != 2 * n - 1:
        raise ValueError("longueur de solution incohérente")
    if n > 1 and coups_gagnants(plateau, n - 1):
        raise ValueError("un mat plus court existe")
    if coups_gagnants(plateau, n) != [solution[0]]:
        raise ValueError("la clé n'est pas unique ou ne force pas le mat")
    for coup in solution:
        if coup not in plateau.legal_moves:
            raise ValueError(f"coup illégal : {coup}")
        plateau.push(coup)
    if not plateau.is_checkmate():
        raise ValueError("la solution ne finit pas par un mat")
