import pytest

from masque_donnees.masker import masquer

NIR = "1 00 01 99 999 999 80"
NIR_CORSE = "2 00 01 2A 999 999 56"


def trouve(texte):
    """Types détectés dans le texte, avec leur nombre."""
    return {nom: n for nom, n in masquer(texte)[1].items() if n}


@pytest.mark.parametrize(
    "nom, valeur",
    [
        ("email", "alice@example.com"),
        ("email", "prenom.nom+test@sous-domaine.example.co.uk"),
        ("email", "o'brien@example.com"),
        ("email", "élodie@exemple.fr"),
        ("email", "0639981234@example.com"),
        ("telephone", "06 39 98 12 34"),
        ("telephone", "06.39.98.12.34"),
        ("telephone", "06-39-98-12-34"),
        ("telephone", "06/39/98/12/34"),
        ("telephone", "0639981234"),
        ("telephone", "06\u00a039\u00a098\u00a012\u00a034"),
        ("telephone", "+33 6 39 98 12 34"),
        ("telephone", "+33 (0)6 39 98 12 34"),
        ("telephone", "+33639981234"),
        ("telephone", "0033639981234"),
        ("iban", "FR76 3000 6000 0112 3456 7890 189"),
        ("iban", "FR7630006000011234567890189"),
        ("iban", "fr7630006000011234567890189"),
        ("iban", "DE89 3704 0044 0532 0130 00"),
        ("iban", "GB82 WEST 1234 5698 7654 32"),
        ("iban", "NO93 8601 1117 947"),
        ("carte", "4111 1111 1111 1111"),
        ("carte", "4111-1111-1111-1111"),
        ("carte", "5555555555554444"),
        ("carte", "3782 822463 10005"),
        ("nir", NIR),
        ("nir", NIR.replace(" ", "")),
        ("nir", NIR_CORSE),
        ("nir", NIR_CORSE.replace(" ", "").lower()),
    ],
)
def test_valeur_masquee_en_entier(nom, valeur):
    masque, comptes = masquer(f"avant {valeur}, après")
    assert masque == f"avant [{nom.upper()}_1], après"
    assert comptes[nom] == 1


@pytest.mark.parametrize(
    "texte",
    [
        "",
        "Rien à signaler.",
        "paquet@1.2.3",
        "alice@localhost",
        "@pseudo",
        "FR76 3000 6000 0112 3456 7890 188",  # clé fausse
        "ZZ76 3000 6000 0112 3456 7890 189",  # pays inconnu
        "4111 1111 1111 1112",  # Luhn faux
        NIR[:-2] + "00",  # clé fausse
        "00 39 98 12 34",
        "06 39 98 12",
        "106399812345",
        "3.0639981234",
        "22/12/2026 14:30",
        "commande 20261222000145",
        "192.168.10.254",
    ],
)
def test_faux_positifs(texte):
    assert masquer(texte)[0] == texte
    assert trouve(texte) == {}


@pytest.mark.parametrize(
    "texte, attendu",
    [
        ("4111 1111 1111 1111 12/27", "[CARTE_1] 12/27"),
        ("FR76 3000 6000 0112 3456 7890 189 merci", "[IBAN_1] merci"),
        (
            "FR76 3000 6000 0112 3456 7890 189 06 39 98 12 34",
            "[IBAN_1] [TELEPHONE_1]",
        ),
        ("'alice@example.com'", "'[EMAIL_1]'"),
        ("Écrivez à alice@example.com.", "Écrivez à [EMAIL_1]."),
        ("a@example.com;b@example.com", "[EMAIL_1];[EMAIL_2]"),
        ("12,0639981234,3", "12,[TELEPHONE_1],3"),
    ],
)
def test_limites_des_passages(texte, attendu):
    assert masquer(texte)[0] == attendu


def test_texte_long_sans_ralentissement():
    # Un motif mal écrit prendrait ici plusieurs minutes.
    for bloc in ("a", "1", "4 ", "a.", "a@a", "FR76"):
        masquer(bloc * 50_000)
