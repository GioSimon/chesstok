# Chikchok

Trois fois par jour (matin, midi, soir) : une vidéo d'énigme de logique est créée, déposée ici, puis envoyée
sur TikTok par Buffer.

1. `python -m chesstok.creer --creneau matin` (ou `midi`, `soir`) prend la prochaine énigme, vérifie sa réponse et écrit
   `publications/AAAA-MM-JJ-matin/` (`video.mp4` et `publication.json`, qui contient la légende).
2. Le commit sur `main` déclenche `.github/workflows/publier.yml`, qui lance `envoyer.py`.
3. Le reçu `envoi.json` est ajouté au dossier. Il empêche de publier deux fois la même vidéo.

Chaque vidéo a un style différent (accroche, couleurs, compte à rebours, sons, chute) tiré au hasard
sans répéter les plus récents. `historique.csv` garde les paramètres de chaque vidéo. Le lien TikTok est dans `envoi.json`.
Les textes sont en anglais et se modifient dans `chesstok/textes.py`.

## Énigmes

Chaque jour : une suite, une affaire de suspects et une figure à compter. Chaque format change d'horaire d'un jour à
l'autre, pour que la comparaison soit juste.

- `chesstok/enigmes.py` : énigmes écrites à la main, règles, et contrôle des réponses.
- `enigmes.json` : réserve. `python -m chesstok.generer --nombre 30` ajoute 30 énigmes par format, sans reprise.
- Aperçu sans publier : `python -m chesstok.logique apercu suite-miroir`.

Les vidéos d'échecs sont arrêtées depuis le 1er janvier 2027. Leur code (`video.Scene`, `regles.py`, `reserve.py`,
`problemes.json`) reste là mais ne sert plus à la publication.

## Mise en service

1. Relier le compte TikTok (public) à [Buffer](https://buffer.com).
2. Créer une clé dans [Buffer, Settings, API](https://publish.buffer.com/settings/api) avec les droits de lecture
   du compte, de lecture et d'écriture des posts, et de lecture et d'écriture des fichiers (`assets`).
3. Dans GitHub, Settings, Secrets and variables, Actions : ajouter le **secret** `BUFFER_API_KEY`.
   Ne jamais mettre la clé dans un fichier ni dans une conversation.
4. Quand tout est prêt : ajouter la **variable** `PUBLICATION_ACTIVE` avec la valeur `oui`.
   Sans elle, chaque commit fait un essai à blanc. Une vidéo déposée pendant un essai n'est pas renvoyée ensuite.
5. Si Buffer contient plusieurs comptes TikTok : ajouter la variable `BUFFER_CANAL` avec le nom du compte.

Pour tout arrêter, supprimer `PUBLICATION_ACTIVE`.

## Entretien

- Installation : `pip install -r requirements.txt`, plus `ffmpeg` et `libcairo2`.
- Tests : `python -m unittest discover -s tests`
- Si un envoi échoue en cours de route, regarder dans Buffer avant de le relancer.

## Crédits

Anciennes vidéos d'échecs : base Lichess (CC0), pièces de Colin M.L. Burnett via python-chess. Police : Inter (SIL OFL).
