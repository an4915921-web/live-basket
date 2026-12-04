#!/usr/bin/env python3
"""Diagnostic du poste de travail (Windows PowerShell en priorite ; Ubuntu / Linux / macOS en option).

    python  outils/verifier_poste.py [--docker]      (PowerShell)
    python3 outils/verifier_poste.py [--docker]      (Ubuntu / Linux / macOS)
--docker : verifie aussi Docker (ECUE 2). PHP n'est PAS obligatoire : Docker suffit pour les tests.
"""
import platform
import shutil
import subprocess
import sys
import urllib.request

A_FAIRE = 0


def lancer(cmd):
    try:
        r = subprocess.run(cmd, capture_output=True, text=True, timeout=25)
        return r.returncode, (r.stdout + r.stderr).strip()
    except Exception as e:
        return 1, str(e)


def ok(msg):
    print(f"[OK]      {msg}")


def todo(msg, aide):
    global A_FAIRE
    A_FAIRE += 1
    print(f"[A FAIRE] {msg}")
    print(f"          -> {aide}")


def info(msg):
    print(f"[INFO]    {msg}")


print("=== Diagnostic du poste ===")
ok(f"Systeme : {platform.system()} {platform.release()}")
ok(f"Python : {sys.version.split()[0]}")
if shutil.which("git"):
    ok(lancer(["git", "--version"])[1])
    for cle, aide in [("user.name", 'git config --global user.name "Prenom Nom"'),
                      ("user.email", 'git config --global user.email "vous@exemple.com"'),
                      ("init.defaultBranch", "git config --global init.defaultBranch main")]:
        code, val = lancer(["git", "config", "--global", cle])
        ok(f"{cle} = {val}") if code == 0 and val else todo(f"{cle} non configure", aide)
else:
    todo("Git introuvable", "Windows : winget install Git.Git puis rouvrir PowerShell ; Ubuntu : sudo apt install -y git")

if "--docker" in sys.argv:
    if shutil.which("docker"):
        ok(lancer(["docker", "--version"])[1])
        code, _ = lancer(["docker", "info"])
        if code == 0:
            ok("Le moteur Docker repond")
        else:
            todo("Le moteur Docker ne repond pas",
                 "Windows : lancer Docker Desktop et attendre que l'icone de la baleine soit stable ; Ubuntu : sudo service docker start")
        code, v = lancer(["docker", "compose", "version"])
        ok(v) if code == 0 else todo("docker compose absent", "mettre Docker Desktop a jour")
    else:
        todo("Docker introuvable", "Windows : installer Docker Desktop (voir le guide d'installation) ; plan B : binome ou Codespaces")
    if shutil.which("php"):
        ok("PHP local : " + lancer(["php", "-r", "echo PHP_VERSION;"])[1] + " (facultatif)")
    else:
        info("PHP n'est pas installe : c'est normal, les tests PHP s'executent dans Docker.")

try:
    urllib.request.urlopen("https://github.com", timeout=8)
    ok("Acces a github.com")
except Exception:
    info("github.com injoignable pour l'instant : les parties GitHub se feront avec le plan B")
print("-" * 40)
print("Tout est pret." if A_FAIRE == 0 else f"{A_FAIRE} point(s) a corriger (lignes [A FAIRE]), puis relancez le script.")
sys.exit(1 if A_FAIRE else 0)
