import importlib.util

import pytest

from masque_donnees import cli
from masque_donnees.detectors import DETECTEURS
from masque_donnees.masker import masquer
from masque_donnees.names import (
    MODELE,
    NomsIndisponibles,
    charger_modele,
    detecteur_de_noms,
    nettoyer,
)

spacy_requis = pytest.mark.skipif(
    not all(importlib.util.find_spec(m) for m in ("spacy", MODELE)),
    reason="spaCy ou son modèle français n'est pas installé",
)


def faux_modele(*noms):
    """Remplace spaCy : « reconnaît » les noms donnés, et note les textes reçus."""
    recus = []

    def analyser(textes):
        for texte in textes:
            recus.append(texte)
            yield from (nom for nom in noms if nom in texte)

    return analyser, recus


def masque(texte, *noms):
    detecteur = detecteur_de_noms(faux_modele(*noms)[0])
    return masquer(texte, detecteurs=DETECTEURS + (detecteur,))[0]


@pytest.mark.parametrize(
    "brut, attendu",
    [
        ("Mme Dupont", "Dupont"),
        ("M. Nguyen", "Nguyen"),
        ("Maître Leroy", "Leroy"),
        ("Mélanie Petit", "Mélanie Petit"),
        ("Marc", "Marc"),
        ("Karim Benali", "Karim Benali"),
        ("Annexe 2", None),
        ("Prénom", None),
        ("dupont", None),
        ("B.", None),
        ("", None),
    ],
)
def test_nettoyer(brut, attendu):
    assert nettoyer(brut) == attendu


def test_nom_masque_partout():
    texte = "Mme Dupont est là.\nDUPONT signe ; Dupont part."
    assert masque(texte, "Mme Dupont") == "Mme [NOM_1] est là.\n[NOM_1] signe ; [NOM_1] part."


def test_nom_commun_en_minuscules_conserve():
    assert masque("Pierre a posé une pierre.", "Pierre") == "[NOM_1] a posé une pierre."


def test_email_garde_entier():
    assert masque("Alice : Alice@example.com", "Alice") == "[NOM_1] : [EMAIL_1]"


def test_aucun_nom():
    assert masque("Rien à signaler.") == "Rien à signaler."


def test_decoupage_en_cellules_sans_doublon():
    analyser, recus = faux_modele()
    texte = 'Nom;Ville\nAlice Martin;Lyon\n"Alice Martin",Lyon\nPetit, Paul\t12;abc'
    masquer(texte, detecteurs=(detecteur_de_noms(analyser),))
    assert recus == ["Nom", "Ville", "Alice Martin", "Lyon", "Petit, Paul"]


def test_message_si_non_installe(tmp_path, monkeypatch, capsys):
    def absent():
        raise NomsIndisponibles("spaCy n'est pas installé")

    monkeypatch.setattr(cli, "charger_modele", absent)
    notes = tmp_path / "notes.txt"
    notes.write_text("Alice", encoding="utf-8")
    assert cli.main([str(notes), "--noms"]) == 1
    assert "spacy download" in capsys.readouterr().err
    assert list(tmp_path.iterdir()) == [notes]


def test_words_prime_et_only_accepte(tmp_path, monkeypatch):
    monkeypatch.setattr(cli, "charger_modele", lambda: faux_modele("Alice", "Bruno")[0])
    notes = tmp_path / "notes.txt"
    notes.write_text("Alice, Bruno, a@example.com, 0639981234", encoding="utf-8")
    liste = tmp_path / "liste.txt"
    liste.write_text("Alice", encoding="utf-8")
    options = ["--noms", "--words", str(liste), "--only", "email"]
    assert cli.main([str(notes), *options]) == 0
    assert (tmp_path / "notes.masque.txt").read_text(encoding="utf-8") == (
        "[MOT_1], [NOM_1], [EMAIL_1], 0639981234"
    )


@spacy_requis
def test_vrai_modele():
    detecteur = detecteur_de_noms(charger_modele())
    texte = "Le dossier de Mme Dupont a été transmis à Jean-Pierre Martin."
    assert masquer(texte, detecteurs=(detecteur,))[0] == (
        "Le dossier de Mme [NOM_1] a été transmis à [NOM_2]."
    )
