# Live Basket : classement en direct d'un tournoi de basket (PHP)

Application de départ de l'exercice d'entraînement. Lisez **SUJET.md** : tout y est expliqué.

## Contenu
- `public/` : page web, `app.js`, `health.php`, dossier `api/`.
- `src/` : code PHP (`Classement.php`, `Stockage.php`, `config.php`). `data/` : les matchs.
- `tests/` : `run.php` (tests), `lint.php` (syntaxe), `smoke.php` (test d'une appli en marche).
- `outils/` : `ci.py` (CI locale), `valider_workflow.py`, `verifier_exercice.py` (auto-correction).
- `mission/ci_fautif.yml` : workflow cassé à réparer (phase 5).

## Variables d'environnement
`ADMIN_TOKEN` (obligatoire pour ajouter un match), `APP_TITRE`, `DATA_DIR`, `APP_VERSION`.

## Règles du jeu
Victoire = 2 points, défaite = 1 point. Pas de match nul au basket.
