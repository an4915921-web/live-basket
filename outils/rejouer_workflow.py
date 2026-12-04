#!/usr/bin/env python3
"""Rejoue EN LOCAL les commandes 'run:' d'un workflow GitHub Actions (plan B hors-ligne).

    python  outils/rejouer_workflow.py .github/workflows/ci.yml      (PowerShell)
    python3 outils/rejouer_workflow.py .github/workflows/ci.yml      (Ubuntu / Linux)

Pour chaque job, l'outil execute les etapes 'run:' dans l'ordre, une fois par valeur de la matrice.
- Les commandes `php ...` s'executent dans un conteneur Docker `php:<version>-cli-alpine` si Docker repond
  (la version vient de la matrice `php-version`, 8.3 sinon), sinon avec le PHP installe chez vous.
- Les etapes 'uses:' (checkout, setup-php...) et les commandes qui parlent a GitHub ou construisent
  une image (docker login/build/push) sont ignorees.
Ce n'est PAS GitHub Actions : il sert a trouver tout de suite les fautes de frappe et les fichiers
introuvables. A lancer depuis le dossier du projet.
"""
import itertools
import os
import re
import shutil
import subprocess
import sys

try:
    import yaml
except ImportError:
    sys.exit("PyYAML absent : python -m pip install pyyaml   (Ubuntu : sudo apt install python3-yaml)")

IGNORER = ("docker ", "echo \"${{ secrets", "git push")
MARQUEURS = ("docker login", "docker build", "docker push", "docker run", "docker rm", "GITHUB_ENV", "tr '[:upper:]'")
CONTEXTE = {"github.event_name": "local", "github.ref_name": "local", "github.sha": "local", "github.actor": "local",
            "github.repository": "local/depot"}


def docker_pret():
    if not shutil.which("docker"):
        return False
    try:
        return subprocess.run(["docker", "info"], capture_output=True, timeout=25).returncode == 0
    except Exception:
        return False


def substituer(texte, contexte):
    def rep(m):
        cle = m.group(1).strip()
        if cle.startswith("secrets."):
            return ""
        return str(contexte.get(cle, ""))
    return re.sub(r"\$\{\{(.*?)\}\}", rep, texte)


def combinaisons(job):
    mat = (job.get("strategy") or {}).get("matrix") or {}
    cles = [k for k, v in mat.items() if isinstance(v, list)]
    if not cles:
        return [{}]
    return [{f"matrix.{c}": v for c, v in zip(cles, combo)} for combo in itertools.product(*[mat[c] for c in cles])]


def habiller(cmd, ctx, env_etape, avec_docker):
    """Envoie les commandes `php` dans un conteneur si Docker repond ; sinon utilise le PHP local."""
    if not re.match(r"^\s*php\s", cmd):
        return cmd
    if avec_docker:
        version = str(ctx.get("matrix.php-version", "8.3"))
        env = "".join(f" -e {k}" for k in env_etape)
        return f'docker run --rm{env} -v "{os.getcwd()}:/app" -w /app php:{version}-cli-alpine {cmd.strip()}'
    return cmd


if len(sys.argv) != 2:
    sys.exit(__doc__)
with open(sys.argv[1], encoding="utf-8") as f:
    doc = yaml.safe_load(f)
avec_docker = docker_pret()
if not avec_docker and not shutil.which("php"):
    print("[info] ni Docker ni PHP ne repondent : les commandes php echoueront. Demarrez Docker Desktop.")
echecs = 0
for nom, job in (doc.get("jobs") or {}).items():
    for ctx in combinaisons(job):
        etiquette = f"{nom} {ctx}" if ctx else nom
        print(f"=== job : {etiquette}")
        contexte = dict(CONTEXTE, **ctx)
        for i, step in enumerate(job.get("steps") or [], 1):
            titre = step.get("name") or step.get("run") or step.get("uses")
            if "run" not in step:
                print(f"  [ignore] etape {i} : {titre} (uses)")
                continue
            cmd = substituer(step["run"], contexte).strip()
            if cmd.startswith(IGNORER) or any(m in cmd for m in MARQUEURS):
                print(f"  [ignore] etape {i} : {titre} (GitHub/Docker)")
                continue
            env_etape = {k: substituer(str(v), contexte) for k, v in (step.get("env") or {}).items()}
            r = subprocess.run(habiller(cmd, contexte, env_etape, avec_docker), shell=True, capture_output=True, text=True,
                               env=dict(os.environ, **env_etape))
            if r.returncode == 0:
                print(f"  [ OK ] etape {i} : {titre}")
            else:
                echecs += 1
                print(f"  [ECHEC] etape {i} : {titre}")
                for ligne in (r.stdout + r.stderr).strip().splitlines()[-6:]:
                    print("      |", ligne)
print("----")
print("Resultat :", "tout est vert" if not echecs else f"{echecs} etape(s) en echec")
sys.exit(1 if echecs else 0)
