"""Détection automatique des noms de personnes (option --noms).

Ce module est facultatif : spaCy n'est importé que si l'option est utilisée.
Le modèle tourne en local ; aucun texte n'est envoyé sur Internet.
"""

from __future__ import annotations

import re
from collections.abc import Callable, Iterable, Iterator

from .detectors import Detecteur, Trouvaille, detecteur_de_mots, simplifier

MODELE = "fr_core_news_md"
INSTALLATION = (
    '  python -m pip install ".[noms]"\n'
    f"  python -m spacy download {MODELE}"
)

# Le modèle lit mieux une ligne ou une cellule de tableau à la fois. « \0 »
# marque les données déjà trouvées par les autres détecteurs.
SEGMENT = re.compile(r'(?:[^\n\r\t;|"\0,]|,(?=\s)){2,20000}')
CIVILITE = re.compile(
    r"^(?:M|MM|Mr|Mme|Mmes|Mlle|Dr|Pr|Me|Monsieur|Madame|Mademoiselle|Docteur|"
    r"Professeur|Maître)\b\.?\s+",
    re.IGNORECASE,
)
# En-têtes de colonnes que le modèle prend parfois pour des noms.
EXCLUS = {"nom", "prenom", "nom prenom", "prenom nom", "client", "contact"}

Analyseur = Callable[[Iterable[str]], Iterable[str]]


class NomsIndisponibles(Exception):
    """spaCy ou son modèle français n'est pas installé."""


def charger_modele() -> Analyseur:
    """Prépare spaCy et renvoie une fonction : textes -> noms de personnes."""
    try:
        import spacy
    except ImportError:
        raise NomsIndisponibles("spaCy n'est pas installé") from None
    try:
        # Seule la reconnaissance d'entités est utile ici.
        nlp = spacy.load(
            MODELE,
            exclude=["morphologizer", "parser", "attribute_ruler", "lemmatizer", "tagger"],
        )
    except OSError:
        raise NomsIndisponibles(f"le modèle {MODELE} n'est pas installé") from None

    def analyser(textes: Iterable[str]) -> Iterator[str]:
        for document in nlp.pipe(textes):
            for entite in document.ents:
                if entite.label_ == "PER":
                    yield entite.text

    return analyser


def nettoyer(nom: str) -> str | None:
    """Retire la civilité et écarte ce qui ne ressemble pas à un nom."""
    nom = CIVILITE.sub("", nom.strip(), count=1).strip(" .,:()*_-'\u2019")
    if len(nom) < 2 or not nom[0].isupper() or any(c.isdigit() for c in nom):
        return None
    return None if simplifier(nom) in EXCLUS else nom


def detecteur_de_noms(analyser: Analyseur) -> Detecteur:
    """Crée un détecteur de noms à partir d'une fonction d'analyse."""

    def chercher(texte: str) -> Iterator[Trouvaille]:
        # Sans doublon : une même cellule de tableau n'est analysée qu'une fois.
        segments = dict.fromkeys(m.group().strip() for m in SEGMENT.finditer(texte))
        candidats = [s for s in segments if any(c.isupper() for c in s)]
        noms = {nettoyer(nom) for nom in analyser(candidats)} - {None}
        if not noms:
            return
        # Un nom reconnu une fois est masqué partout où il apparaît. La
        # majuscule reste exigée : « Pierre », mais pas « une pierre ».
        for debut, fin, cle in detecteur_de_mots(noms).chercher(texte):
            if texte[debut].isupper():
                yield debut, fin, cle

    return Detecteur("nom", "NOM", chercher)
