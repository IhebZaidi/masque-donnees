"""Détecteurs de données personnelles.

Un détecteur associe un nom, une étiquette et une fonction de recherche.
La fonction reçoit un texte et produit des triplets (début, fin, clé).
Deux écritures d'une même donnée doivent produire la même clé.
"""

from __future__ import annotations

import re
import unicodedata
from collections.abc import Callable, Iterable, Iterator
from dataclasses import dataclass
from functools import lru_cache

Trouvaille = tuple[int, int, str]

# Séparateurs admis à l'intérieur d'un numéro : espace (simple, insécable,
# fine insécable), point et tiret. Jamais de virgule, de point-virgule ni de
# saut de ligne, pour ne pas déborder sur la cellule CSV voisine.
SEP = "[ \u00a0\u202f.-]?"
NON_ALPHANUM = re.compile(r"[^0-9A-Za-z]")


@dataclass(frozen=True)
class Detecteur:
    nom: str
    etiquette: str
    chercher: Callable[[str], Iterator[Trouvaille]]


def compacter(valeur: str) -> str:
    """Retire les séparateurs et met en majuscules."""
    return NON_ALPHANUM.sub("", valeur).upper()


# --- E-mails ---------------------------------------------------------------

EMAIL = re.compile(r"(?<![\w.%+'-])[\w.%+'-]+@[\w-]+(?:\.[\w-]+)+")


def chercher_emails(texte: str) -> Iterator[Trouvaille]:
    for m in EMAIL.finditer(texte):
        extension = m.group().rsplit(".", 1)[1]
        if len(extension) < 2 or extension.isdigit():
            continue
        # Une apostrophe ouvrante est un guillemet, pas un bout d'adresse.
        adresse = m.group().lstrip("'")
        if adresse.startswith("@"):
            continue
        yield m.end() - len(adresse), m.end(), adresse.lower()


# --- IBAN ------------------------------------------------------------------

# Longueur officielle de l'IBAN pour chaque pays.
LONGUEURS_IBAN = {
    "AD": 24, "AE": 23, "AL": 28, "AT": 20, "AZ": 28, "BA": 20, "BE": 16,
    "BG": 22, "BH": 22, "BI": 27, "BR": 29, "BY": 28, "CH": 21, "CR": 22,
    "CY": 28, "CZ": 24, "DE": 22, "DJ": 27, "DK": 18, "DO": 28, "EE": 20,
    "EG": 29, "ES": 24, "FI": 18, "FK": 18, "FO": 18, "FR": 27, "GB": 22,
    "GE": 22, "GI": 23, "GL": 18, "GR": 27, "GT": 28, "HR": 21, "HU": 28,
    "IE": 22, "IL": 23, "IQ": 23, "IS": 26, "IT": 27, "JO": 30, "KW": 30,
    "KZ": 20, "LB": 28, "LC": 32, "LI": 21, "LT": 20, "LU": 20, "LV": 21,
    "LY": 25, "MC": 27, "MD": 24, "ME": 22, "MK": 19, "MN": 20, "MR": 27,
    "MT": 31, "MU": 30, "NI": 28, "NL": 18, "NO": 15, "OM": 23, "PK": 24,
    "PL": 28, "PS": 29, "PT": 25, "QA": 29, "RO": 24, "RS": 22, "RU": 33,
    "SA": 24, "SC": 31, "SD": 18, "SE": 24, "SI": 19, "SK": 24, "SM": 27,
    "SO": 23, "ST": 25, "SV": 28, "TL": 23, "TN": 24, "TR": 26, "UA": 29,
    "VA": 22, "VG": 24, "XK": 20, "YE": 30,
}
DEBUT_IBAN = re.compile(r"(?<![0-9A-Za-z])([A-Za-z]{2})[0-9]{2}")


def iban_valide(iban: str) -> bool:
    """Contrôle modulo 97 (ISO 13616) sur un IBAN déjà compacté."""
    deplace = iban[4:] + iban[:4]
    return int("".join(str(int(c, 36)) for c in deplace)) % 97 == 1


def chercher_ibans(texte: str) -> Iterator[Trouvaille]:
    for m in DEBUT_IBAN.finditer(texte):
        longueur = LONGUEURS_IBAN.get(m.group(1).upper())
        if longueur is None:
            continue
        suite = re.compile(
            f"(?:{SEP}[0-9A-Za-z]){{{longueur - 4}}}(?![0-9A-Za-z])"
        ).match(texte, m.end())
        if suite is None:
            continue
        iban = compacter(texte[m.start():suite.end()])
        if iban_valide(iban):
            yield m.start(), suite.end(), iban


# --- Numéro de sécurité sociale (NIR) ---------------------------------------

NIR = re.compile(
    r"(?<![0-9A-Za-z])"
    rf"[123478]{SEP}[0-9]{{2}}{SEP}"  # sexe, année
    rf"(?:0[1-9]|1[0-2]|[2-9][0-9]){SEP}"  # mois (ou code particulier)
    rf"(?:[0-9]{{2}}|2[ABab]){SEP}"  # département
    rf"[0-9]{{3}}{SEP}[0-9]{{3}}{SEP}[0-9]{{2}}"  # commune, ordre, clé
    r"(?![0-9A-Za-z])"
)


def nir_valide(nir: str) -> bool:
    """Vérifie la clé d'un NIR de 15 caractères déjà compacté."""
    # Pour la Corse, 2A compte comme 19 et 2B comme 18.
    corps = nir[:13].replace("2A", "19").replace("2B", "18")
    return 97 - int(corps) % 97 == int(nir[13:])


def chercher_nirs(texte: str) -> Iterator[Trouvaille]:
    for m in NIR.finditer(texte):
        nir = compacter(m.group())
        if nir_valide(nir):
            yield m.start(), m.end(), nir


# --- Cartes bancaires --------------------------------------------------------

DEBUT_CARTE = re.compile(r"(?<![0-9A-Za-z])(?=[2-6])")
CARTES = [
    re.compile(rf"[0-9](?:{SEP}[0-9]){{{n - 1}}}(?![0-9A-Za-z])")
    for n in range(19, 12, -1)
]


def luhn_valide(numero: str) -> bool:
    total = 0
    for i, chiffre in enumerate(reversed(numero)):
        n = int(chiffre) * (1 + i % 2)
        total += n - 9 if n > 9 else n
    return total % 10 == 0


def chercher_cartes(texte: str) -> Iterator[Trouvaille]:
    fin_precedente = 0
    for m in DEBUT_CARTE.finditer(texte):
        if m.start() < fin_precedente:
            continue
        # De 19 à 13 chiffres : la plus longue suite valide l'emporte.
        for motif in CARTES:
            suite = motif.match(texte, m.start())
            if suite and luhn_valide(compacter(suite.group())):
                yield suite.start(), suite.end(), compacter(suite.group())
                fin_precedente = suite.end()
                break


# --- Téléphones français -----------------------------------------------------

SEP_TEL = "[ \u00a0\u202f./-]?"
TELEPHONE = re.compile(
    r"(?<![0-9A-Za-z])(?<![0-9]\.)"
    rf"(?:(?:\+|00)33{SEP_TEL}(?:\(0\){SEP_TEL}|0)?|0)"
    rf"[1-9](?:{SEP_TEL}[0-9]{{2}}){{4}}"
    r"(?![0-9A-Za-z])"
)


def chercher_telephones(texte: str) -> Iterator[Trouvaille]:
    for m in TELEPHONE.finditer(texte):
        # Les neuf derniers chiffres : +33 6... et 06... donnent la même clé.
        yield m.start(), m.end(), compacter(m.group())[-9:]


# L'ordre est important : le premier détecteur qui reconnaît un passage le
# garde. Les formats vérifiés par une clé passent donc avant les téléphones.
DETECTEURS = (
    Detecteur("email", "EMAIL", chercher_emails),
    Detecteur("iban", "IBAN", chercher_ibans),
    Detecteur("nir", "NIR", chercher_nirs),
    Detecteur("carte", "CARTE", chercher_cartes),
    Detecteur("telephone", "TELEPHONE", chercher_telephones),
)


# --- Mots fournis par l'utilisateur --------------------------------------------

ACCENTS = "\u0300-\u036f"  # accents écrits séparément de leur lettre
MOT = re.compile(rf"[^\W_](?:[^\W_]|[{ACCENTS}])*")
LIAISONS = " \u00a0\u202f\u2010\u2011-"  # espaces et traits d'union
APOSTROPHES = "'\u2019"


def simplifier(texte: str) -> str:
    """Retire majuscules et accents, sans changer la longueur du texte."""
    return texte.translate(
        {ord(c): unicodedata.normalize("NFD", c)[0].lower()[0] for c in set(texte)}
    )


def _canonique(expression: str) -> str:
    """Forme commune : « Jean-Éric » et « jean eric » deviennent identiques."""
    sans_accents = re.sub(f"[{ACCENTS}]", "", simplifier(expression))
    sans_accents = re.sub(f"[{APOSTROPHES}]", "'", sans_accents)
    unifiee = re.sub(rf"[\s{LIAISONS}]+", " ", sans_accents)
    # Les signes placés autour (guillemets, parenthèses...) ne comptent pas.
    return re.sub(r"^[\W_]+|[\W_]+$", "", unifiee)


@lru_cache(maxsize=None)
def _motif(canonique: str) -> re.Pattern[str]:
    morceaux = []
    for c in canonique:
        if c == " ":
            morceaux.append(f"[{LIAISONS}]+")
        elif c == "'":
            morceaux.append(f"[{APOSTROPHES}]")
        else:
            morceaux.append(f"{re.escape(c)}[{ACCENTS}]*")
    return re.compile("".join(morceaux) + r"(?![^\W_])")


def detecteur_de_mots(expressions: Iterable[str]) -> Detecteur:
    """Crée un détecteur pour une liste de mots ou d'expressions."""
    # Rangement par premier mot : la vitesse dépend peu de la taille de la
    # liste. Les plus longues d'abord : « Alice Martin » avant « Alice ».
    par_debut: dict[str, list[str]] = {}
    for cle in sorted({_canonique(e) for e in expressions} - {""}, key=len, reverse=True):
        debut = MOT.match(cle).group()
        par_debut.setdefault(debut, []).append(cle)
    if not par_debut:
        raise ValueError("aucun mot à masquer")

    def chercher(texte: str) -> Iterator[Trouvaille]:
        simple = simplifier(texte)
        fin_precedente = 0
        for m in MOT.finditer(simple):
            if m.start() < fin_precedente:
                continue
            debut = re.sub(f"[{ACCENTS}]", "", m.group())
            for cle in par_debut.get(debut, ()):
                trouve = _motif(cle).match(simple, m.start())
                if trouve:
                    fin_precedente = trouve.end()
                    yield m.start(), fin_precedente, cle
                    break

    return Detecteur("mot", "MOT", chercher)
