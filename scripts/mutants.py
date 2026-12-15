"""mutants.py — introduit des bugs connus (mutants) et vérifie que les tests les détectent.

Usage : python3 scripts/mutants.py [module]      ex. : tests.test_ia
Sans argument, toute la suite (tests/) est lancée contre chaque mutant.
Chaque mutant est appliqué sur une COPIE temporaire : vos fichiers ne sont pas modifiés.
"""

import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

CIBLE = Path("app/tickets.py")

# (code, description, texte d'origine, texte muté)
MUTANTS = [
    ("M1", "titre de 80 caractères refusé", "TITRE_MAX = 80", "TITRE_MAX = 79"),
    ("M2", "titre de 5 caractères refusé", "TITRE_MIN <= len", "TITRE_MIN < len"),
    ("M3", "titre non nettoyé", 'propre = " ".join(titre.split())', "propre = titre"),
    ("M4", "retard dès l'échéance", "ouvert_le > timedelta", "ouvert_le >= timedelta"),
    (
        "M5",
        "en_cours -> ferme permis",
        '"en_cours": {"ouvert", "resolu"}',
        '"en_cours": {"ouvert", "resolu", "ferme"}',
    ),
    ("M6", "délai critique de 4 h", "4: 2}", "4: 4}"),
    ("M7", "casse de la priorité ignorée", "label.strip().lower()", "label.strip()"),
    (
        "M8",
        "retour du bug #1042",
        "maintenant - ouvert_le > timedelta(hours=DELAIS_HEURES[niveau])",
        "(maintenant - ouvert_le).seconds > DELAIS_HEURES[niveau] * 3600",
    ),
]


def lancer_tests(source, module):
    """Copie app/ et tests/, remplace la cible par `source`, lance les tests : True si échec."""
    with tempfile.TemporaryDirectory() as dossier:
        copie = Path(dossier)
        shutil.copytree("app", copie / "app")
        shutil.copytree("tests", copie / "tests")
        (copie / CIBLE).write_text(source, encoding="utf-8")
        commande = [sys.executable, "-m", "unittest"]
        commande += [module] if module else ["discover", "-s", "tests"]
        resultat = subprocess.run(commande, cwd=copie, capture_output=True, timeout=120)
        return resultat.returncode != 0


def main():
    module = sys.argv[1] if len(sys.argv) > 1 else None
    source = CIBLE.read_text(encoding="utf-8")
    if lancer_tests(source, module):
        sys.exit("Les tests échouent déjà sans mutant : corrigez-les d'abord.")
    tues = appliques = 0
    for code, description, origine, mutation in MUTANTS:
        if source.count(origine) != 1:
            print(f"{code} ignoré  texte d'origine absent de {CIBLE} : {origine!r}")
            continue
        appliques += 1
        tue = lancer_tests(source.replace(origine, mutation), module)
        tues += tue
        print(f"{code} {'tué   ' if tue else 'SURVIT'} {description}")
    print(f"Score de mutation : {tues}/{appliques}")
    sys.exit(0 if appliques and tues == appliques else 1)


if __name__ == "__main__":
    main()
