#!/usr/bin/env python3
"""Auto-correction de l'exercice Live Basket : estime votre note sur 20.

    python  outils/verifier_exercice.py      (PowerShell)
    python3 outils/verifier_exercice.py      (Ubuntu / Linux)
A lancer depuis la racine de VOTRE depot, en fin d'exercice (ou phase par phase).
Ce n'est qu'une estimation : le correcteur lira aussi votre depot GitHub."""
import os
import re
import shutil
import subprocess
import sys

total = 0
obtenu = 0


def git(*args):
    r = subprocess.run(["git", *args], capture_output=True, text=True)
    return r.stdout.strip() if r.returncode == 0 else ""


def lire(chemin):
    try:
        with open(chemin, encoding="utf-8") as f:
            return f.read()
    except OSError:
        return ""


def test(points, libelle, condition):
    global total, obtenu
    total += points
    if condition:
        obtenu += points
    print(f"[{'OK ' if condition else '-- '}] {points:>3} pt  {libelle}")


def phase(titre):
    print(f"\n== {titre}")


if not os.path.isdir(".git"):
    sys.exit("Pas de depot Git ici : lancez ce script depuis la racine de votre depot.")

journal = git("log", "--all", "--format=%s")
fusions = git("log", "--all", "--merges", "--format=%s")
tags = git("tag").split()
branches = git("branch", "-a")
ci = lire(".github/workflows/ci.yml")
pub = lire(".github/workflows/publier.yml")
dockerfile = lire("Dockerfile")
compose = lire("compose.yaml")

phase("Phase 1 : Git de base (4 pts)")
test(1, "au moins 8 commits", len(git("log", "--all", "--format=%h").split()) >= 8)
test(1, ".gitignore ignore .env et .DS_Store", all(m in lire(".gitignore") for m in (".env", ".DS_Store")))
test(1, "tag v0.1.0 present", "v0.1.0" in tags)
test(1, "messages de commit soignes (aucun 'test', 'aaa', 'modif' seul)",
     not any(re.fullmatch(r"(test|aaa+|modif|update|fix|\.+)", l.strip().lower()) for l in journal.splitlines()))

phase("Phase 2/4 : branches, PR et conflit (5 pts)")
for nom in ("ci/", "fix/", "feature/stats", "feature/api-top"):
    pass
test(1, "branche CI fusionnee (merge commit contenant 'ci/')", "ci/" in fusions)
test(1, "branche fix/ fusionnee", "fix/" in fusions)
test(1, "branche feature/stats-paniers fusionnee", "stats-paniers" in fusions)
test(1, "branche feature/api-top fusionnee", "api-top" in fusions)
test(1, "CHANGELOG sans marqueur de conflit et avec >= 3 lignes sous [Non publie]/versions",
     "<<<<<<<" not in lire("CHANGELOG.md") and lire("CHANGELOG.md").count("\n- ") >= 4)

phase("Phase 3 : integration continue (4 pts)")
v = subprocess.run([sys.executable, "outils/valider_workflow.py", ".github/workflows/ci.yml"], capture_output=True, text=True)
test(1, "ci.yml valide (valider_workflow.py)", "[ OK ]" in v.stdout)
test(1, "declencheurs push + pull_request + workflow_dispatch",
     all(k in ci for k in ("push", "pull_request", "workflow_dispatch")))
test(1, "matrice PHP 8.2 et 8.3 (versions entre guillemets)", '"8.2"' in ci and '"8.3"' in ci)
test(1, "badge d'etat dans le README", "badge.svg" in lire("README.md"))

phase("Phase 5 : depannage (1 pt)")
test(1, "ci_fautif corrige : plus aucune erreur", subprocess.run(
    [sys.executable, "outils/valider_workflow.py", "mission/ci_fautif.yml"], capture_output=True, text=True).stdout.count("[ERREUR]") == 0
     and "runs.php" not in lire("mission/ci_fautif.yml"))

phase("Phase 6 : Docker (3 pts)")
test(1, "Dockerfile : FROM php, WORKDIR, COPY, EXPOSE 8080, CMD",
     all(m in dockerfile for m in ("FROM php", "WORKDIR", "COPY", "EXPOSE 8080", "CMD")))
test(1, "Dockerfile : HEALTHCHECK + ENV + ARG VERSION",
     all(m in dockerfile for m in ("HEALTHCHECK", "ENV", "ARG VERSION")))
test(1, "compose.yaml : port 8080, volume nomme, ADMIN_TOKEN, .dockerignore avec .git",
     all(m in compose for m in ("8080", "volumes", "ADMIN_TOKEN")) and ".git" in lire(".dockerignore"))

phase("Phase 7/8 : publication et correctif (3 pts)")
test(1, "publier.yml : tags v*, needs, packages: write, ghcr.io",
     all(m in pub for m in ("v*", "needs", "packages: write", "ghcr.io")))
test(1, "publier.yml : test de fumee avant le push", "smoke.php" in pub and pub.find("smoke.php") < pub.find("docker push"))
test(1, "tags v1.0.0 et v1.0.1 + branche hotfix fusionnee", "v1.0.0" in tags and "v1.0.1" in tags and "hotfix/" in fusions)

phase("Qualite du code (bonus de controle)")
php = shutil.which("php")
if php:
    r = subprocess.run([php, "tests/run.php"], capture_output=True, text=True)
    print("     tests PHP :", r.stdout.strip().splitlines()[-1] if r.stdout.strip() else "?")
    test(1, "tous les tests PHP passent", r.returncode == 0)
else:
    print("     PHP absent : lancez  python outils/ci.py  pour verifier les tests.")
    total += 0

print(f"\n==> Estimation : {obtenu}/{total}  (ramene sur 20 : {round(obtenu / total * 20, 1) if total else 0})")
sys.exit(0 if obtenu == total else 1)
