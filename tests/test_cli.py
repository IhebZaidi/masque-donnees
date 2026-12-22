import csv
import os

import pytest

from masque_donnees.cli import main


@pytest.fixture
def notes(tmp_path):
    fichier = tmp_path / "notes.txt"
    fichier.write_bytes("Écrire à a@example.com\r\n".encode())
    return fichier


def test_sortie_par_defaut(notes, capsys):
    original = notes.read_bytes()
    assert main([str(notes)]) == 0
    sortie = notes.with_name("notes.masque.txt")
    assert sortie.read_bytes() == "Écrire à [EMAIL_1]\r\n".encode()
    assert notes.read_bytes() == original
    assert "a@example.com" not in capsys.readouterr().out


def test_sortie_choisie(notes, tmp_path):
    assert main([str(notes), "-o", str(tmp_path / "propre.txt")]) == 0
    assert (tmp_path / "propre.txt").exists()


def test_simulation(notes, tmp_path, capsys):
    assert main([str(notes), "--dry-run"]) == 0
    assert list(tmp_path.iterdir()) == [notes]
    affichage = capsys.readouterr().out
    assert "a@example.com" not in affichage
    assert "aucun fichier créé" in affichage


def test_refus_d_ecraser(notes, tmp_path, capsys):
    sortie = tmp_path / "propre.txt"
    sortie.write_text("précieux", encoding="utf-8")
    assert main([str(notes), "-o", str(sortie)]) == 1
    assert sortie.read_text(encoding="utf-8") == "précieux"
    assert "--force" in capsys.readouterr().err
    assert main([str(notes), "-o", str(sortie), "--force"]) == 0
    assert "[EMAIL_1]" in sortie.read_text(encoding="utf-8")


def test_original_protege_meme_avec_force(notes, tmp_path):
    original = notes.read_bytes()
    lien = tmp_path / "lien.txt"
    os.link(notes, lien)
    for sortie in (notes, lien):
        assert main([str(notes), "-o", str(sortie), "--force"]) == 1
    assert notes.read_bytes() == original


@pytest.mark.parametrize("separateur", [",", ";"])
@pytest.mark.parametrize("bom", [b"", b"\xef\xbb\xbf"])
def test_csv_garde_sa_structure(tmp_path, separateur, bom):
    lignes = [
        ["nom", "tel", "note"],
        ["A", "0639981234", f"dit{separateur} a@example.com"],
        ["B", "", "deux\nlignes"],
    ]
    source = tmp_path / "clients.csv"
    with source.open("w", encoding="utf-8", newline="") as flux:
        csv.writer(flux, delimiter=separateur).writerows(lignes)
    source.write_bytes(bom + source.read_bytes())

    assert main([str(source)]) == 0
    sortie = tmp_path / "clients.masque.csv"
    assert sortie.read_bytes().startswith(bom + b"nom")
    with sortie.open(encoding="utf-8-sig", newline="") as flux:
        resultat = list(csv.reader(flux, delimiter=separateur))
    lignes[1][1:] = ["[TELEPHONE_1]", f"dit{separateur} [EMAIL_1]"]
    assert resultat == lignes


def test_fichier_vide(tmp_path):
    vide = tmp_path / "vide.txt"
    vide.touch()
    assert main([str(vide)]) == 0
    assert (tmp_path / "vide.masque.txt").read_bytes() == b""


def test_erreurs_de_fichier(tmp_path, capsys):
    (tmp_path / "photo.png").touch()
    (tmp_path / "latin.txt").write_bytes("é".encode("latin-1"))
    for nom, message in [
        ("absent.txt", "introuvable"),
        ("photo.png", "non pris en charge"),
        ("latin.txt", "UTF-8"),
        (".", "pas un fichier"),
    ]:
        assert main([str(tmp_path / nom)]) == 1
        assert message in capsys.readouterr().err


@pytest.mark.parametrize(
    "arguments", [[], ["a.txt", "--only", "nom"], ["a.txt", "--only", ""], ["a.txt", "-x"]]
)
def test_commande_invalide(arguments, capsys):
    with pytest.raises(SystemExit) as sortie:
        main(arguments)
    assert sortie.value.code == 2
    assert "Erreur" in capsys.readouterr().err
