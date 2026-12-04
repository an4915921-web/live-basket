#!/usr/bin/env python3
"""CI locale : rejoue sur votre machine les verifications que fera GitHub Actions.

    python  outils/ci.py      (PowerShell)
    python3 outils/ci.py      (Ubuntu / Linux)
A lancer depuis le dossier du projet. PHP n'a pas besoin d'etre installe : si Docker repond,
les commandes PHP s'executent dans un conteneur `php:8.3-cli-alpine` (le dossier est monte dans /app).
"""
import os
import shutil
import subprocess
import sys

IMAGE = "php:8.3-cli-alpine"


def docker_pret():
    if not shutil.which("docker"):
        return False
    try:
        return subprocess.run(["docker", "info"], capture_output=True, timeout=25).returncode == 0
    except Exception:
        return False


def commande_php(args):
    if docker_pret():
        return ["docker", "run", "--rm", "-v", f"{os.getcwd()}:/app", "-w", "/app", IMAGE, "php"] + args, "Docker"
    if shutil.which("php"):
        return ["php"] + args, "PHP local"
    return None, None


ETAPES = [("Lint (syntaxe PHP)", ["tests/lint.php"]), ("Tests unitaires", ["tests/run.php"])]
ok = ko = 0
for nom, args in ETAPES:
    cmd, via = commande_php(args)
    if cmd is None:
        sys.exit("Ni Docker ni PHP ne repondent : demarrez Docker Desktop (icone verte) puis relancez.")
    r = subprocess.run(cmd, capture_output=True, text=True)
    if r.returncode == 0:
        print(f"[ OK ] {nom}   (via {via})")
        ok += 1
    else:
        print(f"[ECHEC] {nom}   (via {via})")
        for ligne in (r.stdout + r.stderr).strip().splitlines()[-15:]:
            print("    |", ligne)
        ko += 1
print("----")
print(f"Resultat : {ok} reussie(s), {ko} en echec")
sys.exit(1 if ko else 0)
