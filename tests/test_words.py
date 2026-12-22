import pytest

from masque_donnees.cli import main
from masque_donnees.detectors import DETECTEURS, detecteur_de_mots
from masque_donnees.masker import masquer


def masque(texte, *mots):
    return masquer(texte, detecteurs=DETECTEURS + (detecteur_de_mots(mots),))[0]


@pytest.mark.parametrize(
    "mot, texte, attendu",
    [
        ("Alice", "Bonjour ALICE, dit alice.", "Bonjour [MOT_1], dit [MOT_1]."),
        ("Élodie", "Elodie, élodie, e\u0301lodie", "[MOT_1], [MOT_1], [MOT_1]"),
        ("Elodie", "Élodie", "[MOT_1]"),
        ("Zoe\u0301", "Zoé et Zoe\u0301", "[MOT_1] et [MOT_1]"),
        ("Jean-Éric", "jean eric et Jean\u2011Éric", "[MOT_1] et [MOT_1]"),
        ("d'Artagnan", "D\u2019Artagnan", "[MOT_1]"),
        ("Alice", "l'avis d'Alice", "l'avis d'[MOT_1]"),
        ("Alice", "alice_2026.txt", "[MOT_1]_2026.txt"),
        ("Dupont & Fils", "Chez Dupont & Fils.", "Chez [MOT_1]."),
        ("« Acme »", "Acme", "[MOT_1]"),
        ("Société Générique (SA)", "Societe generique (sa)", "[MOT_1])"),
        ("山田", "山田 さん", "[MOT_1] さん"),
    ],
)
def test_ecritures_reconnues(mot, texte, attendu):
    assert masque(texte, mot) == attendu


@pytest.mark.parametrize("texte", ["Malice", "Alicette", "Alice2", "Ali ce"])
def test_mot_entier_uniquement(texte):
    assert masque(texte, "Alice") == texte


def test_ligne_non_franchie():
    assert masque("Alice\nMartin", "Alice Martin") == "Alice\nMartin"


def test_expression_la_plus_longue_d_abord():
    assert masque("Alice Martin et Alice", "Alice", "Alice Martin") == "[MOT_1] et [MOT_2]"


def test_email_garde_entier():
    assert masque("alice@example.com", "Alice") == "[EMAIL_1]"


def test_grande_liste_et_grand_texte():
    # Une recherche naïve prendrait ici plusieurs minutes.
    mots = [f"Nom{i} Prenom{i}" for i in range(20_000)]
    assert masque("nom19999 prenom19999 autre " * 20_000, *mots).count("[MOT_1]") == 20_000


@pytest.fixture
def fichiers(tmp_path):
    notes = tmp_path / "notes.txt"
    notes.write_text("Alice : a@example.com, 0639981234", encoding="utf-8")
    liste = tmp_path / "liste.txt"
    liste.write_text("\ufeff# équipe\n\n  Alice  \n", encoding="utf-8")
    return notes, liste


def test_option_words(fichiers, tmp_path, capsys):
    notes, liste = fichiers
    assert main([str(notes), "--words", str(liste)]) == 0
    assert (tmp_path / "notes.masque.txt").read_text(encoding="utf-8") == (
        "[MOT_1] : [EMAIL_1], [TELEPHONE_1]"
    )
    assert "alice" not in capsys.readouterr().out.lower()


def test_words_s_ajoute_a_only(fichiers, tmp_path):
    notes, liste = fichiers
    assert main([str(notes), "--words", str(liste), "--only", "email"]) == 0
    assert (tmp_path / "notes.masque.txt").read_text(encoding="utf-8") == (
        "[MOT_1] : [EMAIL_1], 0639981234"
    )


def test_liste_protegee(fichiers):
    notes, liste = fichiers
    avant = liste.read_bytes()
    assert main([str(notes), "--words", str(liste), "-o", str(liste), "--force"]) == 1
    assert liste.read_bytes() == avant


def test_listes_refusees(fichiers, tmp_path, capsys):
    notes, liste = fichiers
    assert main([str(notes), "--words", str(tmp_path / "absente.txt")]) == 1
    assert "introuvable" in capsys.readouterr().err
    liste.write_text("# rien\n\n ... \n", encoding="utf-8")
    assert main([str(notes), "--words", str(liste)]) == 1
    assert "aucun mot" in capsys.readouterr().err
    liste.write_bytes("é".encode("latin-1"))
    assert main([str(notes), "--words", str(liste)]) == 1
    assert "UTF-8" in capsys.readouterr().err
    assert not (tmp_path / "notes.masque.txt").exists()
