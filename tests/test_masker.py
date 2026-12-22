from masque_donnees.masker import masquer


def test_meme_valeur_meme_etiquette():
    texte = "06 39 98 12 34 | +33639981234 | 06 39 98 56 78 | 0639981234"
    assert masquer(texte)[0] == (
        "[TELEPHONE_1] | [TELEPHONE_1] | [TELEPHONE_2] | [TELEPHONE_1]"
    )


def test_email_insensible_a_la_casse():
    assert masquer("A@example.com a@EXAMPLE.com")[0] == "[EMAIL_1] [EMAIL_1]"


def test_seulement_les_types_choisis():
    texte = "a@example.com 0639981234"
    masque, comptes = masquer(texte, {"email"})
    assert masque == "[EMAIL_1] 0639981234"
    assert comptes == {"email": 1}


def test_type_ignore_non_confondu_avec_un_autre():
    iban = "NL91 ABNA 0417 1643 00"
    assert masquer(iban, {"telephone"})[0] == iban
    adresse = "0639981234@example.com"
    assert masquer(adresse, {"telephone"})[0] == adresse


def test_etiquette_existante_non_reutilisee():
    assert masquer("[EMAIL_1] b@example.com")[0] == "[EMAIL_1] [EMAIL_2]"


def test_deuxieme_passage_sans_effet():
    masque = masquer("a@example.com 0639981234")[0]
    assert masquer(masque)[0] == masque
