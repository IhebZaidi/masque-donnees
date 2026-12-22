"""Interface en ligne de commande."""

from __future__ import annotations

import argparse
import sys
from pathlib import Path

from . import __version__
from .detectors import DETECTEURS, Detecteur, detecteur_de_mots
from .masker import masquer
from .names import INSTALLATION, NomsIndisponibles, charger_modele, detecteur_de_noms

EXTENSIONS = (".txt", ".md", ".log", ".csv")
NOMS = tuple(d.nom for d in DETECTEURS)


class Erreur(Exception):
    """Erreur prévue, affichée sans trace technique."""


class Aide(argparse.HelpFormatter):
    def add_usage(self, usage, actions, groups, prefix=None):
        super().add_usage(usage, actions, groups, "Utilisation : ")


class Analyseur(argparse.ArgumentParser):
    def error(self, message):
        print(
            f"Erreur : commande invalide ({message}).\n"
            "Lancez « masque-donnees --help » pour voir les options.",
            file=sys.stderr,
        )
        sys.exit(2)


def types_demandes(valeur: str) -> set[str]:
    noms = {nom.strip().lower() for nom in valeur.split(",") if nom.strip()}
    inconnus = sorted(noms - set(NOMS))
    if inconnus or not noms:
        raise argparse.ArgumentTypeError(
            f"type inconnu : {', '.join(inconnus) or 'aucun'} ; "
            f"types possibles : {', '.join(NOMS)}"
        )
    return noms


def creer_analyseur() -> Analyseur:
    analyseur = Analyseur(
        prog="masque-donnees",
        usage="masque-donnees FICHIER [options]",
        description="Masque les données personnelles d'un fichier, sans accès réseau.",
        formatter_class=Aide,
        add_help=False,
        allow_abbrev=False,
    )
    arguments = analyseur.add_argument_group("Argument")
    arguments.add_argument(
        "fichier", metavar="FICHIER", type=Path, help="fichier .txt, .md, .log ou .csv"
    )
    options = analyseur.add_argument_group("Options")
    destination = options.add_mutually_exclusive_group()
    destination.add_argument(
        "-o", "--output", metavar="SORTIE", type=Path,
        help="fichier à créer (par défaut : nom.masque.ext)",
    )
    destination.add_argument(
        "--dry-run", action="store_true",
        help="compte les données sans créer de fichier",
    )
    options.add_argument(
        "--only", metavar="TYPES", type=types_demandes,
        help=f"types à masquer, séparés par des virgules : {', '.join(NOMS)}",
    )
    options.add_argument(
        "--words", metavar="LISTE", type=Path,
        help="fichier de mots à masquer aussi (noms, entreprises), un par ligne",
    )
    options.add_argument(
        "--noms", action="store_true",
        help="cherche aussi les noms de personnes (demande spaCy, imparfait)",
    )
    options.add_argument(
        "--force", action="store_true", help="remplace le fichier de sortie s'il existe"
    )
    options.add_argument(
        "--version", action="version", version=f"masque-donnees {__version__}",
        help="affiche la version",
    )
    options.add_argument("-h", "--help", action="help", help="affiche cette aide")
    return analyseur


def lire(chemin: Path) -> str:
    if not chemin.exists():
        raise Erreur(f"fichier introuvable : {chemin}")
    if not chemin.is_file():
        raise Erreur(f"ce n'est pas un fichier : {chemin}")
    if chemin.suffix.lower() not in EXTENSIONS:
        raise Erreur(
            f"format non pris en charge : {chemin.name} "
            f"(formats acceptés : {', '.join(EXTENSIONS)})"
        )
    try:
        # Lecture en octets : les fins de ligne et le BOM restent intacts.
        return chemin.read_bytes().decode("utf-8")
    except UnicodeDecodeError:
        raise Erreur(
            f"{chemin.name} n'est pas encodé en UTF-8. Convertissez-le d'abord."
        ) from None


def lire_mots(chemin: Path) -> Detecteur:
    """Lit une liste de mots : un par ligne, « # » pour un commentaire."""
    if not chemin.is_file():
        raise Erreur(f"liste de mots introuvable : {chemin}")
    try:
        lignes = chemin.read_text(encoding="utf-8-sig").splitlines()
    except UnicodeDecodeError:
        raise Erreur(
            f"{chemin.name} n'est pas encodé en UTF-8. Convertissez-le d'abord."
        ) from None
    try:
        return detecteur_de_mots(
            ligne for ligne in lignes if not ligne.lstrip().startswith("#")
        )
    except ValueError:
        raise Erreur(f"{chemin.name} ne contient aucun mot à masquer.") from None


def ecrire(sortie: Path, texte: str, entrees: list[Path], force: bool) -> None:
    if sortie.exists() and any(sortie.samefile(entree) for entree in entrees):
        raise Erreur(
            "la sortie doit être différente du fichier original et de la liste de mots."
        )
    try:
        with sortie.open("wb" if force else "xb") as flux:
            flux.write(texte.encode("utf-8"))
    except FileExistsError:
        raise Erreur(
            f"{sortie} existe déjà. Ajoutez --force pour le remplacer."
        ) from None


def main(argv: list[str] | None = None) -> int:
    options = creer_analyseur().parse_args(argv)
    source = options.fichier
    try:
        original = lire(source)
        entrees = [source]
        # Mots et noms en dernier : une adresse e-mail qui contient un nom
        # est masquée en entier. La liste de l'utilisateur prime sur le modèle.
        ajouts: tuple[Detecteur, ...] = ()
        if options.words:
            entrees.append(options.words)
            ajouts += (lire_mots(options.words),)
        if options.noms:
            ajouts += (detecteur_de_noms(charger_modele()),)
        detecteurs = DETECTEURS + ajouts
        seulement = options.only and options.only | {d.nom for d in ajouts}
        texte, comptes = masquer(original, seulement, detecteurs)
        if not options.dry_run:
            sortie = options.output or source.with_name(
                f"{source.stem}.masque{source.suffix}"
            )
            ecrire(sortie, texte, entrees, options.force)
    except Erreur as erreur:
        print(f"Erreur : {erreur}", file=sys.stderr)
        return 1
    except NomsIndisponibles as erreur:
        print(
            f"Erreur : --noms est impossible, {erreur}.\n"
            f"Depuis le dossier du projet, lancez :\n{INSTALLATION}",
            file=sys.stderr,
        )
        return 1
    except OSError as erreur:
        print(f"Erreur : accès au fichier impossible ({erreur}).", file=sys.stderr)
        return 1

    print("Données trouvées :")
    for nom, nombre in comptes.items():
        print(f"  {nom:<10} {nombre}")
    print(f"  {'total':<10} {sum(comptes.values())}")
    if options.dry_run:
        print("Simulation : aucun fichier créé.")
    else:
        print(f"Fichier créé : {sortie}")
        print("Relisez-le avant de le partager : la détection n'est pas parfaite.")
    return 0
