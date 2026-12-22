"""Remplace les données détectées par des étiquettes stables."""

from __future__ import annotations

import re
from collections.abc import Collection

from .detectors import DETECTEURS, Detecteur


def masquer(
    texte: str,
    seulement: Collection[str] | None = None,
    detecteurs: tuple[Detecteur, ...] = DETECTEURS,
) -> tuple[str, dict[str, int]]:
    """Renvoie le texte masqué et le nombre de détections par type.

    Tous les détecteurs sont toujours lancés, même avec `seulement` : un
    morceau d'IBAN ne doit pas être pris pour un téléphone.
    """
    passages = []
    reste = texte
    for detecteur in detecteurs:
        trouvailles = list(detecteur.chercher(reste))
        passages += [(debut, fin, cle, detecteur) for debut, fin, cle in trouvailles]
        reste = _effacer(reste, trouvailles)

    choisis = [d for d in detecteurs if seulement is None or d.nom in seulement]
    comptes = {d.nom: 0 for d in choisis}
    prochains = {d.nom: _premier_numero_libre(texte, d.etiquette) for d in choisis}
    etiquettes: dict[tuple[str, str], str] = {}
    morceaux = []
    position = 0

    for debut, fin, cle, detecteur in sorted(passages, key=lambda p: p[0]):
        nom = detecteur.nom
        if nom not in comptes:
            continue
        if (nom, cle) not in etiquettes:
            etiquettes[nom, cle] = f"[{detecteur.etiquette}_{prochains[nom]}]"
            prochains[nom] += 1
        morceaux += [texte[position:debut], etiquettes[nom, cle]]
        position = fin
        comptes[nom] += 1

    morceaux.append(texte[position:])
    return "".join(morceaux), comptes


def _effacer(texte: str, trouvailles: list[tuple[int, int, str]]) -> str:
    """Neutralise les passages déjà reconnus sans décaler les positions."""
    morceaux = []
    position = 0
    for debut, fin, _ in trouvailles:
        morceaux += [texte[position:debut], "\0" * (fin - debut)]
        position = fin
    morceaux.append(texte[position:])
    return "".join(morceaux)


def _premier_numero_libre(texte: str, etiquette: str) -> int:
    """Évite de réutiliser une étiquette déjà présente dans le texte."""
    numeros = re.findall(rf"\[{etiquette}_([0-9]{{1,9}})\]", texte)
    return max(map(int, numeros), default=0) + 1
