#!/usr/bin/env python3
"""Verifie hors-ligne la structure d'un fichier workflow GitHub Actions.

    python  outils/valider_workflow.py fichier.yml [autre.yml ...]      (PowerShell)
    python3 outils/valider_workflow.py fichier.yml                      (Ubuntu / Linux)
Ce n'est PAS le validateur officiel de GitHub : il attrape les erreurs courantes
(indentation, mot-cle absent, job inconnu dans needs, version de matrice sans guillemets)."""
import sys

try:
    import yaml
except ImportError:
    sys.exit("PyYAML absent : python -m pip install pyyaml   (Ubuntu : sudo apt install python3-yaml)")

CLES_JOB = ("runs-on", "needs", "strategy", "permissions", "env", "if", "name", "steps", "uses", "with", "timeout-minutes", "outputs", "container", "services", "defaults", "concurrency", "continue-on-error", "secrets")


def verifier(chemin):
    erreurs = []
    try:
        with open(chemin, encoding="utf-8") as f:
            doc = yaml.safe_load(f)
    except yaml.YAMLError as e:
        return [f"YAML invalide : {e}"]
    except OSError as e:
        return [f"fichier illisible : {e}"]
    if not isinstance(doc, dict):
        return ["Le fichier doit contenir un dictionnaire (name, on, jobs)"]
    # PyYAML lit la cle `on` comme le booleen True (piege classique)
    if "on" not in doc and True not in doc:
        erreurs.append("Cle 'on' absente (declencheur manquant)")
    jobs = doc.get("jobs")
    if not isinstance(jobs, dict) or not jobs:
        return erreurs + ["Cle 'jobs' absente ou vide"]
    for nom, job in jobs.items():
        if not isinstance(job, dict):
            erreurs.append(f"job '{nom}' : vide ou mal indente (cles runs-on/steps placees au mauvais niveau ?)")
            continue
        besoins = job.get("needs") or []
        if isinstance(besoins, str):
            besoins = [besoins]
        for b in besoins:
            if b not in jobs:
                erreurs.append(f"job '{nom}' : needs '{b}' ne correspond a aucun job (jobs existants : {', '.join(jobs)})")
        if "uses" in job:
            continue
        if "runs-on" not in job:
            erreurs.append(f"job '{nom}' : 'runs-on' manquant")
        steps = job.get("steps")
        if steps is None:
            inconnues = [k for k in job if k not in CLES_JOB]
            erreurs.append(f"job '{nom}' : 'steps' manquant" + (f" (cle suspecte : {inconnues})" if inconnues else ""))
            continue
        for i, s in enumerate(steps, 1):
            if not isinstance(s, dict) or not ({"uses", "run"} & set(s)):
                erreurs.append(f"job '{nom}', etape {i} : il faut 'uses' ou 'run'")
        mat = (job.get("strategy") or {}).get("matrix", {})
        for cle, valeurs in mat.items():
            if isinstance(valeurs, list):
                for v in valeurs:
                    if isinstance(v, float):
                        erreurs.append(f"job '{nom}' : matrice '{cle}' : {v} est lu comme un nombre ; mettre des guillemets (ex. \"8.3\")")
    return erreurs


if len(sys.argv) < 2 or sys.argv[1] in ("-h", "--help"):
    print(__doc__)
    sys.exit(0)
code = 0
for chemin in sys.argv[1:]:
    errs = verifier(chemin)
    if errs:
        code = 1
        print(f"[ERREUR] {chemin}")
        for e in errs:
            print("   -", e)
    else:
        print(f"[ OK ] {chemin}")
sys.exit(code)
