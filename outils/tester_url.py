#!/usr/bin/env python3
"""Affiche le code HTTP et le debut de la reponse d'une adresse (remplace curl, identique partout).

    python  outils/tester_url.py http://localhost:8000/api/moyenne      (PowerShell)
    python3 outils/tester_url.py http://localhost:8000/api/moyenne      (Ubuntu / WSL / Linux)
"""
import sys
import urllib.error
import urllib.request

if len(sys.argv) != 2:
    sys.exit("Usage : python tester_url.py ADRESSE")
try:
    with urllib.request.urlopen(sys.argv[1], timeout=8) as r:
        corps = r.read().decode("utf-8", "replace")
        print(f"Code {r.status}")
        print(corps[:300])
except urllib.error.HTTPError as e:
    print(f"Code {e.code}")
    print(e.read().decode("utf-8", "replace")[:300])
    sys.exit(1)
except Exception as e:
    print("Pas de reponse :", e)
    print("Verifiez que le conteneur tourne (docker ps) et que le port est le bon.")
    sys.exit(1)
