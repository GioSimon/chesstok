# Chikchok

Trois fois par jour (matin, midi, soir) : une vidéo de problème d'échecs est créée, déposée ici, puis envoyée
sur TikTok par Buffer.

1. `python -m chesstok.creer --creneau matin` (ou `midi`, `soir`) prend le prochain problème de `problemes.json`, le vérifie et écrit
   `publications/AAAA-MM-JJ-matin/` (`video.mp4` et `publication.json`, qui contient la légende).
2. Le commit sur `main` déclenche `.github/workflows/publier.yml`, qui lance `envoyer.py`.
3. Le reçu `envoi.json` est ajouté au dossier. Il empêche de publier deux fois la même vidéo.

Chaque vidéo a un style différent (type de problème, accroche, couleurs, compte à rebours, sons, chute) tiré au hasard
sans répéter les plus récents. `historique.csv` garde les paramètres de chaque vidéo. Le lien TikTok est dans `envoi.json`.
Les textes sont en anglais et se modifient dans `chesstok/textes.py`.

## Énigmes de logique

Pendant 3 semaines, une vidéo sur trois est une énigme sans échecs (suite, suspects ou figure à compter). `logique.json`
donne l'ordre des 21 énigmes. L'horaire change chaque jour pour que la comparaison avec les échecs soit juste. Quand la
liste est finie, les trois vidéos redeviennent des échecs. Pour arrêter avant, supprimer `logique.json`.
Les énigmes sont dans `chesstok/enigmes.py`, qui vérifie que chaque réponse est juste avant de créer la vidéo.
Aperçu sans publier : `python -m chesstok.logique apercu suite-miroir`.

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
- Réserve de problèmes : télécharger la [base Lichess](https://database.lichess.org/), `pip install zstandard`, puis
  `python -m chesstok.reserve lichess_db_puzzle.csv.zst --nombre 130`.
- Si un envoi échoue en cours de route, regarder dans Buffer avant de le relancer.

## Crédits

Problèmes : base Lichess (CC0). Pièces : Colin M.L. Burnett, via python-chess. Police : Inter (SIL OFL).
