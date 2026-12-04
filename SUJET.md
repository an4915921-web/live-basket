# SUJET D'ENTRAÎNEMENT — « Live Basket » : du premier commit au déploiement

**UE TED323 · Technologies DevOps** · Durée conseillée : 4 h · **Individuel** · Sans corrigé sous les yeux

Vous êtes le seul développeur d'une petite application PHP qui affiche en direct le classement d'un
tournoi de basket. Vous allez gérer **tout le cycle vous-même** : Git → branches → Pull Requests → CI
(GitHub Actions) → Docker → publication sur GHCR → correctif urgent. C'est exactement l'enchaînement
du TP « Live Score ».

> **Règle du jeu** : ne regardez le dossier `corrige-live-basket` qu'après avoir fini (ou si vous êtes
> bloqué plus de 20 minutes). Cherchez d'abord dans vos recueils de TD/TP.

## Le projet de départ

Décompressez `live-basket-exam.zip`. L'application fonctionne, **mais un test échoue volontairement**.
Règles du basket : victoire = 2 points, défaite = 1 point, **pas de match nul**. Port de l'application : **8080**.

| Dossier / fichier | Rôle |
|---|---|
| `src/Classement.php` | calcul du classement et validation d'un match |
| `public/api/classement.php`, `matchs.php` | l'API JSON |
| `public/index.html`, `app.js` | la page qui s'actualise toute seule |
| `tests/run.php`, `lint.php`, `smoke.php` | tests unitaires, syntaxe, test de fumée |
| `outils/` | `ci.py` (CI locale), `valider_workflow.py`, `verifier_exercice.py` (auto-correction) |
| `mission/ci_fautif.yml` | workflow cassé (phase 5) |
| `CHANGELOG.md` | journal à compléter à chaque branche |

**Il n'y a volontairement ni `.gitignore`, ni `Dockerfile`, ni `compose.yaml`, ni workflow : c'est à vous de les écrire.**

## Les règles Git à respecter tout au long de l'exercice

1. **Jamais de commit direct sur `main`** après la phase 1 : tout passe par une branche puis une Pull Request.
2. Chaque PR est fusionnée avec **« Create a merge commit »** (pas « Squash »), et la branche est supprimée après.
3. Messages de commit clairs et à l'impératif : `Ajoute ...`, `Corrige ...` (pas « test », « modif »).
4. Un commit = une idée. Pas de gros commit « tout d'un coup ».
5. Avant d'ouvrir une PR : `python outils/ci.py` doit être vert (sauf phase 2 où on constate le rouge).

---

## Phase 0 · Préparation (15 min)

1. Créez un dossier `~/projets/live-basket` et copiez-y le contenu du projet (sans dossier parent en trop).
2. Lancez `python outils/verifier_poste.py` puis `python outils/ci.py`.
3. **Notez** quel test échoue et pourquoi (ne corrigez pas encore !).
4. Lancez le site : `php -S localhost:8080 -t public` (ou plus tard via Docker) et ouvrez `http://localhost:8080`.

**Questions** : (a) Quelle équipe est première ? (b) Pourquoi Aigles est-il devant Requins alors que
les deux ont 5 points ?

## Phase 1 · Git de base (20 min)

1. `git init`, configurez `user.name` / `user.email` si ce n'est pas fait, branche par défaut `main`.
2. Écrivez un **`.gitignore`** : au minimum `.env`, `.DS_Store`, `*.log`, `*.tmp`, `vendor/`. Expliquez en une ligne
   pourquoi `.env` doit y figurer.
3. Faites **au moins 3 commits logiques** (par exemple : le code PHP `src/` + `public/` ; les tests et outils ; la doc et le CHANGELOG).
   Utilisez `git status` avant chaque `git add`.
4. Posez le tag annoté **`v0.1.0`** sur le dernier commit.
5. Vérifiez avec `git log --oneline --graph --all` et `git tag`.

**Pour vérifier** : `git status` affiche « working tree clean » et le fichier `.env` créé à la main n'apparaît jamais.

## Phase 2 · GitHub et première Pull Request : la CI (40 min)

1. Créez un dépôt **vide** `live-basket` sur GitHub, ajoutez-le comme `origin` et poussez `main` **et** les tags.
2. Créez la branche **`ci/workflow-initial`**. Écrivez `.github/workflows/ci.yml` qui respecte ce cahier des charges :
   - nom : `CI Live Basket` ;
   - se déclenche sur **push vers `main`**, sur **toute Pull Request** et **à la main** (`workflow_dispatch`) ;
   - **un seul job** nommé `verifier`, sur `ubuntu-latest`, avec une **matrice PHP `"8.2"` et `"8.3"`** (guillemets !) ;
   - étapes : récupérer le code, installer PHP (version de la matrice), **lint** (`php tests/lint.php`), **tests** (`php tests/run.php`) ;
   - une dernière étape qui lit un secret **`MON_SECRET`** via `env:` et affiche seulement « présent » ou « absent » (jamais sa valeur).
3. Validez avec `python outils/valider_workflow.py .github/workflows/ci.yml`, puis poussez la branche et **ouvrez la PR vers `main`**.
4. **Constat attendu : la CI est ROUGE.** Dans l'onglet *Actions*, retrouvez la ligne exacte qui échoue. Notez le nom du test.
5. Créez le secret `MON_SECRET` dans *Settings → Secrets and variables → Actions* et relancez le job : vérifiez le message « présent ».
6. **Ne fusionnez pas encore.** Passez à la phase 3.

**Question** : pourquoi le bouton « Merge » est-il quand même disponible alors que la CI est rouge ? Que faudrait-il activer pour l'empêcher ? (cherchez « branch protection »).

## Phase 3 · Corriger le bug sur une branche (25 min)

1. Depuis `main` (pas depuis la branche CI), créez **`fix/refuser-egalite`**.
2. Faites passer le test « un match nul est refusé » : `erreurs_match` doit renvoyer une erreur quand les deux scores sont égaux
   (et seulement si les scores sont valides, pour ne pas empiler les messages).
3. Ajoutez une ligne sous `## [Non publié]` dans `CHANGELOG.md`, commit, push, **PR**.
4. La CI de cette PR doit être **verte**. Fusionnez-la, puis fusionnez la PR de `ci/workflow-initial`.
5. En local : `git switch main && git pull`, supprimez les branches fusionnées (`git branch -d ...`).

**Pour comprendre** : après ces deux fusions, relancez la CI de `ci/workflow-initial` : que constatez-vous et pourquoi ?

## Phase 4 · Deux fonctionnalités en parallèle et un conflit (50 min)

Créez les **deux branches en même temps, toutes les deux à partir du même commit de `main`** :

**Branche `feature/stats-paniers`**
- `Classement::calculer` ajoute à chaque équipe `pm` (paniers marqués) et `pe` (paniers encaissés), de sorte que `pm - pe = diff`.
- `index.html` et `app.js` affichent deux colonnes **PM** et **PE** entre « V » et « Pts ».
- Ajoutez **2 tests** dans `tests/run.php` (ex. Lions : 227 marqués, 202 encaissés).
- Une ligne dans `CHANGELOG.md` sous `## [Non publié]`.

**Branche `feature/api-top`**
- Nouvelle méthode `Classement::limiter(array $classement, int $n): array` : renvoie les `$n` premières équipes ; si `$n < 1`, tout le classement.
- `GET /api/classement.php?top=2` renvoie seulement les 2 premières équipes ; sans paramètre, tout.
- Ajoutez **2 tests** dans `tests/run.php`.
- Une ligne dans `CHANGELOG.md` sous `## [Non publié]`.

Ouvrez une PR pour chacune. **Fusionnez la première** (celle de votre choix). Sur la seconde, GitHub signale un **conflit** (tests/run.php et CHANGELOG.md ont été modifiés au même endroit).

1. Résolvez-le **en local** : `git switch feature/...`, `git merge main`, ouvrez les fichiers, supprimez les marqueurs `<<<<<<<`, `=======`, `>>>>>>>` en **gardant les deux versions**, `git add`, `git commit`.
2. Relancez `python outils/ci.py` : tout doit être vert **avec les tests des deux branches**.
3. Poussez ; la PR devient fusionnable ; fusionnez-la.
4. Contrôlez à la main : `curl "http://localhost:8080/api/classement.php?top=2"` (après `git pull`) montre 2 équipes avec `pm` et `pe`.

**Question** : citez deux façons d'éviter ce genre de conflit dans une vraie équipe.

## Phase 5 · Dépanner un workflow cassé (20 min)

Branche **`fix/workflow-fautif`**. Le fichier `mission/ci_fautif.yml` contient **3 erreurs**. Trouvez-les avec
`python outils/valider_workflow.py mission/ci_fautif.yml` puis en le lisant ligne à ligne. **Une des erreurs n'est pas détectée
par l'outil** : retrouvez-la seul. Corrigez le fichier, PR, fusion. Écrivez dans le message de la PR la liste des 3 erreurs et leur correction.

Ajoutez aussi le **badge d'état** de `ci.yml` en tête de `README.md` (cherchez « workflow status badge » : l'URL contient
`github.com/VOTRE_COMPTE/live-basket/actions/workflows/ci.yml/badge.svg`).

## Phase 6 · Dockeriser l'application (45 min)

Branche **`feature/docker`**.

1. **`Dockerfile`** : image de base `php:8.3-cli-alpine` ; dossier de travail `/app` ; copier **uniquement** `public`, `src`, `data` ;
   argument `VERSION` (défaut `dev`) transmis à la variable `APP_VERSION` ; variables `APP_TITRE="Tournoi de Basket"` et `DATA_DIR=/app/data` ;
   port **8080** ; un `HEALTHCHECK` qui interroge `http://127.0.0.1:8080/health.php` ; démarrage du serveur PHP intégré sur `0.0.0.0:8080`, racine `public`.
2. **`.dockerignore`** : exclure au moins `.git`, `.github`, `.env`, `tests`, `outils`, `mission`, `*.md`.
3. Construisez : `docker build --build-arg VERSION=local -t live-basket:local .`
4. Lancez **sans volume** : `docker run -d --name basket -p 8080:8080 -e ADMIN_TOKEN=secret123 live-basket:local`
   puis `python outils/tester_url.py http://localhost:8080/health.php` : la réponse doit contenir `"status":"ok"`.
   Test complet (si PHP est installé) : `php tests/smoke.php http://localhost:8080 secret123`.
5. Ajoutez un match par l'API (en-tête `X-Token`), vérifiez qu'il apparaît, **supprimez le conteneur**, relancez-le : **le match a disparu**. Expliquez pourquoi.
6. Écrivez **`compose.yaml`** : un service `web` (build local, image `live-basket:1.0`), port `8080:8080`, `ADMIN_TOKEN` lu depuis l'environnement
   avec valeur par défaut, `APP_TITRE` personnalisé, et un **volume nommé `basket-data`** monté sur `/app/data`.
7. `docker compose up -d --build`, ajoutez un match, `docker compose down` (sans `-v`), `docker compose up -d` : **le match est toujours là**.
8. `docker compose ps` doit afficher `healthy`. Puis `docker compose down -v` pour nettoyer.
9. PR → CI verte → fusion.

**Questions** : (a) Pourquoi ne copie-t-on pas `tests/` dans l'image ? (b) Que se passe-t-il si on met `ADMIN_TOKEN` en dur dans le Dockerfile ? (c) Quelle différence entre `docker compose down` et `down -v` ?

## Phase 7 · Publier l'image sur GHCR : le déploiement (45 min)

Branche **`feature/publication`**. Écrivez `.github/workflows/publier.yml` :

- se déclenche sur **push vers `main`** et sur **tout tag `v*`** ;
- **job `tests`** : lint + tests unitaires (PHP 8.3) ;
- **job `publier`** qui **attend `tests`** (`needs`), avec les permissions `contents: read` et **`packages: write`** ;
- connexion à `ghcr.io` avec `secrets.GITHUB_TOKEN` ;
- construction de l'image avec `--build-arg VERSION=...` ; étiquettes : `latest`, le **SHA** du commit, et **le nom du tag** quand on pousse un tag ;
- **test de fumée avant tout push** : lancer l'image, exécuter `php tests/smoke.php http://localhost:8080 ci-token`, arrêter le conteneur ;
- seulement ensuite, `docker push`.

Rappel : le nom d'image GHCR doit être **en minuscules** (`ghcr.io/utilisateur/live-basket`).

Après fusion :
1. Mettez à jour `CHANGELOG.md` : créez la section `## [1.0.0]` avec les 3 changements précédents, `git switch main && git pull`, tag **`v1.0.0`**, `git push origin v1.0.0`.
2. Observez le pipeline : *tests → publier*. Dans votre profil GitHub → *Packages* : l'image existe. Rendez-la **publique**.
3. Modifiez `compose.yaml` : remplacez `build: .` par `image: ghcr.io/VOTRE_COMPTE/live-basket:v1.0.0`.
4. **Recette finale** : dans un dossier vide (sans le code !), avec seulement ce `compose.yaml`, lancez `docker compose up -d` et ouvrez `http://localhost:8080`. L'application doit fonctionner **sans aucun code source**.
5. Créez une *Release* GitHub `v1.0.0` à partir du tag.

## Phase 8 · Le correctif urgent (hotfix) (30 min)

Le client signale que quelqu'un a saisi un score de **3000** et que l'affichage est ridicule. Il faut un correctif **sans embarquer** les futures
fonctionnalités en cours.

1. Branche **`hotfix/score-aberrant`** depuis `main` : un score **supérieur à 250** est refusé par `erreurs_match` ; **250 reste accepté**. 2 tests, une ligne dans `CHANGELOG.md` (nouvelle section `## [1.0.1]`).
2. PR, CI verte, fusion, tag **`v1.0.1`**, observez la publication de la nouvelle image.
3. Mettez `compose.yaml` sur `:v1.0.1`, `docker compose pull && docker compose up -d`, testez : un POST avec `sd = 3000` renvoie **422**.
4. **Retour en arrière** : repassez `compose.yaml` sur `:v1.0.0`, relancez : le score 3000 est de nouveau accepté. Conclusion à écrire en 2 lignes : pourquoi les tags d'image permettent un *rollback* ?

---

## Livrables (à garder dans votre dépôt GitHub)

- Dépôt public avec `main` propre, **au moins 5 PR fusionnées** (ci, fix, 2 features, docker, publication, hotfix, workflow-fautif = 8 prévues) ;
- tags `v0.1.0`, `v1.0.0`, `v1.0.1` ;
- badge vert dans le README ; image publique sur GHCR ;
- un fichier `REPONSES.md` avec vos réponses aux questions du sujet.

## Barème indicatif (20 points)

| Phase | Points |
|---|---|
| 1 · Git de base, `.gitignore`, tag | 3 |
| 2–3 · CI, PR, correctif | 4 |
| 4 · Branches parallèles + résolution de conflit | 4 |
| 5 · Workflow dépanné + badge | 2 |
| 6 · Docker (Dockerfile, volume, compose, healthcheck) | 3 |
| 7–8 · Publication GHCR, hotfix, rollback | 3 |
| `REPONSES.md` et qualité des commits | 1 |

Estimation automatique (partielle) : `python outils/verifier_exercice.py` depuis la racine du dépôt.

## Pièges classiques à éviter

- Lancer `git commit -a` sans lire `git status` → on embarque des fichiers non voulus.
- Oublier les guillemets sur `"8.3"` dans la matrice.
- Mauvaise indentation YAML (2 espaces, jamais de tabulation).
- Pousser le tag **avant** d'avoir fusionné la PR : l'image publiée ne contient pas le correctif.
- Image GHCR laissée **privée** : `docker compose up` échoue chez les autres avec « denied ».
- Squasher une PR : le script d'auto-correction ne retrouvera plus le nom de branche.
