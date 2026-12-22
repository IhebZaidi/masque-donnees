# Contribuer

Merci de votre aide ! Les corrections, les nouveaux formats et les faux positifs signalés sont tous utiles.

## Préparer le projet

```bash
python -m venv .venv
source .venv/bin/activate      # Windows : .venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"
python -m pytest
```

## Règles

- **Aucune vraie donnée personnelle**, ni dans le code, ni dans les tests, ni dans les tickets.
  - E-mails : domaines `example.com`, `example.org`, `example.net`.
  - Mobiles : plage `06 39 98 xx xx`, réservée à la fiction.
- Aucune dépendance obligatoire et aucun accès réseau. spaCy reste facultatif, réservé à `--noms`.
- Un nouveau détecteur vient avec des tests : valeurs valides, valeurs invalides et faux positifs.
- L'outil ne doit jamais afficher une donnée trouvée.

## Proposer un changement

1. Créez une branche.
2. Ajoutez le code et les tests, puis lancez `python -m pytest`.
3. Ouvrez une pull request qui explique le problème réglé.

La marche à suivre pour un détecteur est décrite dans le [README](README.fr.md#detecteur).
