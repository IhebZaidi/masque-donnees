![masque-donnees : vos fichiers, sans vos données personnelles](assets/banner.svg)

# masque-donnees

**Remplacez les e-mails, téléphones, IBAN, cartes bancaires et numéros de sécurité sociale d'un fichier par des étiquettes, avant de le partager.** Tout se passe sur votre machine.

[![Tests](../../actions/workflows/tests.yml/badge.svg)](../../actions/workflows/tests.yml)
![Python 3.10 ou plus](https://img.shields.io/badge/python-3.10%2B-1f6f63)
[![Licence MIT](https://img.shields.io/badge/licence-MIT-1f6f63)](LICENSE)

![Terminal : l'outil masque un message, puis affiche le résultat](assets/demo.svg)

> [!WARNING]
> La détection n'est pas parfaite. Les **noms et les adresses postales ne sont pas détectés automatiquement** : donnez-les vous-même avec [`--words`](#mots). Relisez toujours le résultat avant de le partager.

## Sommaire

**Découvrir :** [Avant / après](#avant-apres) · [À quoi ça sert](#usages)  
**Utiliser :** [Installation](#installation) · [Première utilisation](#utilisation) · [Masquer des noms](#mots) · [Avec Docker](#docker) · [Options](#options) · [Données détectées](#donnees)  
**Comprendre :** [Architecture](#architecture) · [Ajouter un détecteur](#detecteur) · [Sécurité et limites](#securite)  
**Participer :** [Feuille de route](#feuille-de-route) · [Contribuer](#contribuer) · [Licence](#licence)  
**English:** [English summary](#english)

<a id="avant-apres"></a>

## <img src="assets/icons/avant-apres.svg" width="22" height="22" alt=""> Avant / après

Le fichier [`exemples/clients.csv`](exemples/clients.csv), entièrement fictif :

```text
id;nom;email;telephone;iban
1;Alice Exemple;alice@example.com;06 39 98 12 34;FR76 3000 6000 0112 3456 7890 189
2;Bruno Fictif;bruno@example.org;+33 6 39 98 56 78;DE89 3704 0044 0532 0130 00
3;Alice Exemple;ALICE@example.com;0639981234;FR7630006000011234567890189
```

devient :

```text
id;nom;email;telephone;iban
1;Alice Exemple;[EMAIL_1];[TELEPHONE_1];[IBAN_1]
2;Bruno Fictif;[EMAIL_2];[TELEPHONE_2];[IBAN_2]
3;Alice Exemple;[EMAIL_1];[TELEPHONE_1];[IBAN_1]
```

Les lignes 1 et 3 désignent la même personne : elles reçoivent **les mêmes étiquettes**, même si les données sont écrites différemment. Le fichier reste donc exploitable. Les noms, eux, sont toujours là : [ajoutez une liste de mots](#mots) pour les masquer aussi.

<a id="usages"></a>

## <img src="assets/icons/usages.svg" width="22" height="22" alt=""> À quoi ça sert

- **Interroger une IA** sur un fichier sans lui donner les coordonnées de vos clients.
- **Envoyer un journal d'erreurs** au support ou à un prestataire.
- **Préparer un jeu d'essai** à partir d'un export réel, en gardant les liens entre les lignes.

<a id="installation"></a>

## <img src="assets/icons/installation.svg" width="22" height="22" alt=""> Installation

Il faut [Python 3.10 ou plus](https://www.python.org/downloads/) et [Git](https://git-scm.com/downloads).

**1. Récupérer le projet**

```bash
git clone https://github.com/IhebZaidi/masque-donnees.git
cd masque-donnees
```

**2. Créer un environnement virtuel et l'activer**

macOS et Linux :

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows (PowerShell) :

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

**3. Installer l'outil**

```bash
python -m pip install .
```

L'installation télécharge l'outil de construction `setuptools`. Ensuite, `masque-donnees` n'utilise jamais le réseau.

<a id="utilisation"></a>

## <img src="assets/icons/utilisation.svg" width="22" height="22" alt=""> Première utilisation

**Étape 1 : compter, sans rien créer**

```console
$ masque-donnees exemples/message.txt --dry-run
Données trouvées :
  email      1
  iban       0
  nir        1
  carte      1
  telephone  2
  total      5
Simulation : aucun fichier créé.
```

**Étape 2 : créer la version masquée**

```console
$ masque-donnees exemples/message.txt
Données trouvées :
  email      1
  iban       0
  nir        1
  carte      1
  telephone  2
  total      5
Fichier créé : exemples/message.masque.txt
Relisez-le avant de le partager : la détection n'est pas parfaite.
```

**Étape 3 : relire le résultat**

```text
Bonjour, je suis Alice.
Mon e-mail : [EMAIL_1], mon téléphone : [TELEPHONE_1].
Ma carte de test : [CARTE_1].
Mon numéro de sécurité sociale fictif : [NIR_1].
Vous pouvez aussi appeler le [TELEPHONE_1].
```

Le prénom « Alice » est resté. La section suivante montre comment le masquer.

<a id="mots"></a>

## <img src="assets/icons/mots.svg" width="22" height="22" alt=""> Masquer des noms

L'outil ne devine pas les noms, mais vous pouvez lui donner la liste de ceux à masquer : personnes, entreprises, projets, villes…

**1.** Créez un fichier `mes-mots.txt`, encodé en UTF-8, avec un mot ou une expression par ligne. Exemple avec [`exemples/mots.txt`](exemples/mots.txt) :

```text
# Un mot ou une expression par ligne. Les majuscules et les accents
# ne comptent pas.
Alice Exemple
Alice
Bruno Fictif
```

**2.** Ajoutez l'option `--words` :

```console
$ masque-donnees exemples/clients.csv --words exemples/mots.txt
Données trouvées :
  email      3
  iban       3
  nir        0
  carte      0
  telephone  3
  mot        3
  total      12
Fichier créé : exemples/clients.masque.csv
Relisez-le avant de le partager : la détection n'est pas parfaite.
```

**3.** Les noms ont disparu :

```text
id;nom;email;telephone;iban
1;[MOT_1];[EMAIL_1];[TELEPHONE_1];[IBAN_1]
2;[MOT_2];[EMAIL_2];[TELEPHONE_2];[IBAN_2]
3;[MOT_1];[EMAIL_1];[TELEPHONE_1];[IBAN_1]
```

- Les majuscules, les accents et les traits d'union ne comptent pas : `Jean-Éric` masque aussi `jean eric`.
- Seuls les mots entiers sont masqués : `Alice` ne touche pas à `Malice`.
- Les fautes de frappe, les pluriels et les surnoms ne sont pas reconnus : ajoutez-les à la liste.
- Avec `--only`, la liste s'ajoute aux types choisis.

> [!IMPORTANT]
> Votre liste contient des données personnelles. Ne la partagez pas avec le fichier masqué. Dans ce projet, Git ignore `mes-mots.txt`.

<a id="docker"></a>

## <img src="assets/icons/docker.svg" width="22" height="22" alt=""> Avec Docker

Pour utiliser l'outil sans installer Python. Depuis le dossier du projet, construisez l'image une seule fois :

```bash
docker build -t masque-donnees .
```

Placez-vous ensuite dans le dossier qui contient vos fichiers. Sous Windows (PowerShell) et macOS :

```bash
docker run --rm --network none -v "${PWD}:/data" masque-donnees exemples/message.txt
```

Sous Linux, ajoutez votre identifiant pour que le fichier créé vous appartienne :

```bash
docker run --rm --network none --user "$(id -u):$(id -g)" -v "${PWD}:/data" masque-donnees exemples/message.txt
```

- `--network none` coupe le réseau du conteneur : vos données ne peuvent pas en sortir par Internet.
- `-v "${PWD}:/data"` donne accès au dossier courant, et à lui seul. Utilisez des chemins relatifs à ce dossier.
- Le conteneur ne tourne pas en administrateur et disparaît après usage. Le fichier masqué reste dans votre dossier.

<a id="options"></a>

## <img src="assets/icons/options.svg" width="22" height="22" alt=""> Options

| Option | Effet |
|---|---|
| `-o SORTIE`, `--output SORTIE` | Choisit le fichier à créer. Par défaut : `nom.masque.ext`, à côté de l'original. |
| `--dry-run` | Compte les données sans créer de fichier. |
| `--only TYPES` | Masque seulement certains types, par exemple `--only email,iban`. |
| `--words LISTE` | Masque aussi les mots d'une liste, un par ligne. |
| `--force` | Remplace le fichier de sortie s'il existe déjà. |
| `--version` | Affiche la version. |
| `-h`, `--help` | Affiche l'aide. |

<details>
<summary>Sortie complète de <code>masque-donnees --help</code></summary>

```text
Utilisation : masque-donnees FICHIER [options]

Masque les données personnelles d'un fichier, sans accès réseau.

Argument:
  FICHIER              fichier .txt, .md, .log ou .csv

Options:
  -o, --output SORTIE  fichier à créer (par défaut : nom.masque.ext)
  --dry-run            compte les données sans créer de fichier
  --only TYPES         types à masquer, séparés par des virgules : email, iban, nir,
                       carte, telephone
  --words LISTE        fichier de mots à masquer aussi (noms, entreprises), un par
                       ligne
  --force              remplace le fichier de sortie s'il existe
  --version            affiche la version
  -h, --help           affiche cette aide
```

</details>

Formats acceptés : `.txt`, `.md`, `.log` et `.csv`, encodés en UTF-8.

<a id="donnees"></a>

## <img src="assets/icons/donnees.svg" width="22" height="22" alt=""> Données détectées

| Type | Exemple fictif | Étiquette | Vérification |
|---|---|---|---|
| `email` | `alice@example.com` | `[EMAIL_1]` | Forme de l'adresse |
| `iban` | `FR76 3000 6000 0112 3456 7890 189` | `[IBAN_1]` | Longueur selon le pays et modulo 97 |
| `nir` | `1 00 01 99 999 999 80` | `[NIR_1]` | Clé de contrôle, Corse incluse |
| `carte` | `4111 1111 1111 1111` | `[CARTE_1]` | Algorithme de Luhn |
| `telephone` | `06 39 98 12 34`, `+33 6 39 98 12 34` | `[TELEPHONE_1]` | Format français |
| `mot` | `Alice Exemple` | `[MOT_1]` | Présent dans votre liste `--words` |

<a id="architecture"></a>

## <img src="assets/icons/architecture.svg" width="22" height="22" alt=""> Architecture

```mermaid
flowchart TD
    A["Fichier original"] --> B["cli.py<br/>lit les options et le fichier"]
    B --> C["masker.py<br/>lance les détecteurs"]
    C --> D["detectors.py<br/>1. E-mails<br/>2. IBAN<br/>3. NIR<br/>4. Cartes<br/>5. Téléphones<br/>6. Votre liste de mots"]
    D --> E["masker.py<br/>pose les étiquettes"]
    E --> F{"--dry-run ?"}
    F -->|Oui| G["Nombre de détections"]
    F -->|Non| H["Nouveau fichier masqué<br/>et nombre de détections"]

    classDef etape fill:#123f39,stroke:#1f9e89,color:#ffffff
    classDef fichier fill:#ffc857,stroke:#b98512,color:#29330f
    class B,C,D,E,F etape
    class A,G,H fichier
```

**Pourquoi cet ordre ?** Le premier détecteur qui reconnaît un passage le garde. Un numéro contenu dans une adresse e-mail ou dans un IBAN n'est donc jamais pris pour un téléphone.

```text
masque-donnees/
├── src/masque_donnees/
│   ├── __init__.py      version
│   ├── __main__.py      permet « python -m masque_donnees »
│   ├── cli.py           options, lecture, écriture, messages
│   ├── detectors.py     recherche et vérification des données
│   └── masker.py        étiquettes stables et remplacement
├── tests/               tests des trois modules
├── exemples/            fichiers fictifs
├── assets/              images de ce README
├── .github/workflows/   tests automatiques
├── CONTRIBUTING.md      guide de contribution
├── Dockerfile           image Docker
├── LICENSE              licence MIT
└── pyproject.toml       installation et configuration
```

<a id="detecteur"></a>

## <img src="assets/icons/detecteur.svg" width="22" height="22" alt=""> Ajouter un détecteur

Exemple avec les plaques d'immatriculation françaises (`AB-123-CD`).

**1.** Dans `src/masque_donnees/detectors.py`, avant `DETECTEURS`, écrivez la recherche :

```python
PLAQUE = re.compile(r"(?<![0-9A-Za-z])[A-Z]{2}-[0-9]{3}-[A-Z]{2}(?![0-9A-Za-z])")


def chercher_plaques(texte: str) -> Iterator[Trouvaille]:
    for m in PLAQUE.finditer(texte):
        yield m.start(), m.end(), m.group()
```

**2.** Ajoutez une ligne à la fin de `DETECTEURS` :

```python
    Detecteur("plaque", "PLAQUE", chercher_plaques),
```

**3.** Dans `tests/test_detectors.py`, ajoutez `("plaque", "AB-123-CD")` aux valeurs valides et `"AB-1234-CD"` aux faux positifs, puis lancez `python -m pytest`.

L'option `--only plaque` et l'aide se mettent à jour toutes seules.

<a id="securite"></a>

## <img src="assets/icons/securite.svg" width="22" height="22" alt=""> Sécurité et limites

**Ce que l'outil garantit**

- Il n'effectue aucun accès réseau et n'a aucune dépendance à l'exécution.
- Il refuse d'écrire sur le fichier original, même avec `--force`.
- Il n'affiche jamais les données trouvées, seulement leur nombre.
- Il n'enregistre aucune table de correspondance entre étiquettes et données.

**Ce qu'il ne fait pas**

- Il ne devine ni les noms, ni les adresses postales, ni les dates de naissance. L'option `--words` masque seulement ce que vous listez.
- Il n'utilise pas d'intelligence artificielle et ne comprend pas le sens du texte.
- Il ne reconnaît que les téléphones au format français métropolitain (`0…` ou `+33`).
- Il manque les numéros abîmés par un tableur, par exemple sans le `0` initial.
- Il manque les numéros coupés par un retour à la ligne et ceux dont la clé est fausse ou absente.
- Il peut masquer à tort un numéro qui ressemble à une donnée personnelle.

Le nom du fichier n'est pas modifié. Un fichier masqué peut encore permettre d'identifier quelqu'un par recoupement : au sens du RGPD, il ne faut pas le considérer automatiquement comme anonyme.

<a id="feuille-de-route"></a>

## <img src="assets/icons/feuille-de-route.svg" width="22" height="22" alt=""> Feuille de route

- [ ] Téléphones d'autres pays
- [ ] Numéros SIREN et SIRET
- [ ] Fichiers JSON

<a id="contribuer"></a>

## <img src="assets/icons/contribuer.svg" width="22" height="22" alt=""> Contribuer

Les contributions sont bienvenues : lisez [CONTRIBUTING.md](CONTRIBUTING.md). Ne mettez jamais de vraie donnée personnelle dans un ticket ou une pull request.

<a id="english"></a>

## <img src="assets/icons/english.svg" width="22" height="22" alt=""> English summary

`masque-donnees` is a command-line tool that replaces personal data in `.txt`, `.md`, `.log` and `.csv` files with stable placeholders such as `[EMAIL_1]`. It detects emails, IBANs, payment cards, French phone numbers and French social security numbers. It runs entirely offline, never edits the original file and has no runtime dependencies.

Names and postal addresses are **not** detected automatically: list them in a text file and pass it with `--words`. Always review the output before sharing it.

```bash
python -m pip install .
masque-donnees exemples/clients.csv
```

<a id="licence"></a>

## <img src="assets/icons/licence.svg" width="22" height="22" alt=""> Licence

Distribué sous [licence MIT](LICENSE).
