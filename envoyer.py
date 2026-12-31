"""Envoie une publication sur TikTok par Buffer. Bibliothèque standard uniquement.

python envoyer.py publications/AAAA-MM-JJ-matin
Sans PUBLICATION_ACTIVE=oui, le script contrôle les fichiers et n'envoie rien.
"""
import base64
import json
import os
import sys
import time
import urllib.error
import urllib.request
from pathlib import Path

API = "https://api.buffer.com"
DEPOT = "https://uploads.buffer.com/uploads"


def requete(url, corps, entetes):
    r = urllib.request.Request(url, data=corps, method="POST", headers={
        "Authorization": f"Bearer {os.environ['BUFFER_API_KEY']}", "User-Agent": "chesstok/1.0", **entetes})
    try:
        with urllib.request.urlopen(r, timeout=180) as rep:
            return json.load(rep)
    except urllib.error.HTTPError as e:
        sys.exit(f"Buffer a répondu {e.code} : {e.read().decode(errors='replace')[:500]}")


def graphql(texte):
    rep = requete(API, json.dumps({"query": texte}).encode(), {"Content-Type": "application/json"})
    if rep.get("errors"):
        sys.exit(f"Erreur Buffer : {rep['errors'][0].get('message')}")
    return rep["data"]


def canal_tiktok():
    """Retrouve l'organisation et le compte TikTok ; refuse de deviner s'il y en a plusieurs."""
    trouves = []
    for org in graphql("{ account { organizations { id } } }")["account"]["organizations"]:
        q = "{ channels(input: {organizationId: %s}) { id name service } }" % json.dumps(org["id"])
        trouves += [(org["id"], c) for c in graphql(q)["channels"] if c["service"].lower() == "tiktok"]
    voulu = os.environ.get("BUFFER_CANAL")
    if voulu:
        trouves = [t for t in trouves if voulu in (t[1]["id"], t[1]["name"])]
    if len(trouves) != 1:
        noms = ", ".join(c["name"] for _, c in trouves) or "aucun"
        sys.exit(f"Il faut un seul compte TikTok dans Buffer. Trouvé : {noms}. Précisez la variable BUFFER_CANAL.")
    return trouves[0][0], trouves[0][1]["id"]


def deposer(video, org):
    meta = {"filename": video.name, "organizationId": org}
    donnees = video.read_bytes()
    rep = requete(DEPOT, donnees, {
        "Tus-Resumable": "1.0.0", "Content-Type": "application/offset+octet-stream",
        "Upload-Length": str(len(donnees)),
        "Upload-Metadata": ",".join(f"{k} {base64.b64encode(v.encode()).decode()}" for k, v in meta.items())})
    if rep["status"] != "ready":
        sys.exit(f"Vidéo non prête chez Buffer : {rep['status']}")
    return rep["id"]


def creer_post(texte, canal, video):
    # Les valeurs sont écrites dans la requête, comme dans les exemples de Buffer.
    q = """mutation { createPost(input: {text: %s, channelId: %s, schedulingType: automatic, mode: shareNow,
      assets: [{video: {id: %s}}]}) {
      ... on PostActionSuccess { post { id } } ... on MutationError { message } } }""" % tuple(
        json.dumps(v, ensure_ascii=False) for v in (texte, canal, video))
    rep = graphql(q)["createPost"]
    if "post" not in rep:
        sys.exit(f"Buffer a refusé la publication : {rep.get('message')}")
    return rep["post"]["id"]


def attendre(org, post, essais=20, pause=15):
    """Attend la confirmation de TikTok pour que l'échec soit visible dans GitHub."""
    q = """{ posts(input: {organizationId: %s, sort: [{field: createdAt, direction: desc}]}) {
      edges { node { id status externalLink error { message } } } } }""" % json.dumps(org)
    for _ in range(essais):
        time.sleep(pause)
        noeud = next((e["node"] for e in graphql(q)["posts"]["edges"] if e["node"]["id"] == post), None)
        if noeud and noeud["status"].lower() == "sent":
            print(f"Publié sur TikTok : {noeud.get('externalLink') or 'lien non fourni'}")
            return noeud.get("externalLink")
        if noeud and noeud["status"].lower() == "error":
            sys.exit(f"TikTok a refusé la vidéo : {(noeud.get('error') or {}).get('message')}")
    print("::warning::Vidéo transmise, mais publication pas encore confirmée. À vérifier dans Buffer.")


def main(dossier):
    dossier = Path(dossier)
    video, recu = dossier / "video.mp4", dossier / "envoi.json"
    legende = json.loads((dossier / "publication.json").read_text("utf-8"))["legende"]
    if not legende.strip() or len(legende) > 2200:
        sys.exit("Légende vide ou trop longue.")
    octets = video.stat().st_size
    if video.read_bytes()[4:8] != b"ftyp" or octets > 100_000_000:
        sys.exit("Le fichier n'est pas une vidéo MP4 de moins de 100 Mo.")
    if recu.exists():
        print(f"{dossier.name} a déjà été envoyé, rien à faire.")
        return
    if os.environ.get("PUBLICATION_ACTIVE") != "oui":
        print(f"Essai à blanc : {dossier.name} est prêt ({octets / 1e6:.1f} Mo), rien n'est envoyé.")
        return
    org, canal = canal_tiktok()
    post = creer_post(legende, canal, deposer(video, org))
    # Le reçu est écrit avant toute attente : il empêche un second envoi.
    recu.write_text(json.dumps({"buffer_post_id": post}) + "\n", "utf-8")
    lien = attendre(org, post)
    if lien:
        recu.write_text(json.dumps({"buffer_post_id": post, "tiktok": lien}) + "\n", "utf-8")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        sys.exit(__doc__)
    main(sys.argv[1])
