![Data Masker: your files, without your personal data](assets/banner.svg)

<a href="README.md"><img src="assets/lang/en-on.svg" height="34" alt="English"></a>
<a href="README.fr.md"><img src="assets/lang/fr.svg" height="34" alt="Français"></a>
<a href="README.ar.md"><img src="assets/lang/ar.svg" height="34" alt="العربية"></a>

# Data Masker

**Replace the emails, phone numbers, IBANs, payment cards and social security numbers in a file with labels before you share it.** Everything happens on your computer. The command is called `masque-donnees`.

[![Tests](../../actions/workflows/tests.yml/badge.svg)](../../actions/workflows/tests.yml)
![Python 3.10 or later](https://img.shields.io/badge/python-3.10%2B-1f6f63)
[![MIT license](https://img.shields.io/badge/license-MIT-1f6f63)](LICENSE)

![Terminal: the tool masks a message, then shows the result](assets/demo.svg)

> [!WARNING]
> Detection is not perfect. By default, **names and postal addresses are not masked**: see [Masking names](#mots). Always review the result before sharing it.

> [!NOTE]
> The tool is made for French data: phone numbers, social security numbers and names. Its messages are in French.

## Contents

**Discover:** [Before and after](#avant-apres) · [What it is for](#usages)  
**Use:** [Installation](#installation) · [First use](#utilisation) · [Masking names](#mots) · [With Docker](#docker) · [Options](#options) · [Detected data](#donnees)  
**Understand:** [Architecture](#architecture) · [The functions](#fonctions) · [Adding a detector](#detecteur) · [Security and limits](#securite)  
**Take part:** [Roadmap](#feuille-de-route) · [Contributing](#contribuer) · [License](#licence)

<a id="avant-apres"></a>

## <img src="assets/icons/avant-apres.svg" width="22" height="22" alt=""> Before and after

The file [`exemples/clients.csv`](exemples/clients.csv), which is entirely fictional:

```text
id;nom;email;telephone;iban
1;Alice Exemple;alice@example.com;06 39 98 12 34;FR76 3000 6000 0112 3456 7890 189
2;Bruno Fictif;bruno@example.org;+33 6 39 98 56 78;DE89 3704 0044 0532 0130 00
3;Alice Exemple;ALICE@example.com;0639981234;FR7630006000011234567890189
```

becomes:

```text
id;nom;email;telephone;iban
1;Alice Exemple;[EMAIL_1];[TELEPHONE_1];[IBAN_1]
2;Bruno Fictif;[EMAIL_2];[TELEPHONE_2];[IBAN_2]
3;Alice Exemple;[EMAIL_1];[TELEPHONE_1];[IBAN_1]
```

Rows 1 and 3 are the same person: they get **the same labels**, even though the data is written differently. The file therefore stays usable. The names are still there: [two options](#mots) let you mask them too.

<a id="usages"></a>

## <img src="assets/icons/usages.svg" width="22" height="22" alt=""> What it is for

- **Ask an AI** about a file without giving it your customers' contact details.
- **Send an error log** to support or to a contractor.
- **Prepare test data** from a real export while keeping the links between rows.

<a id="installation"></a>

## <img src="assets/icons/installation.svg" width="22" height="22" alt=""> Installation

You need [Python 3.10 or later](https://www.python.org/downloads/) and [Git](https://git-scm.com/downloads).

**1. Get the project**

```bash
git clone https://github.com/IhebZaidi/masque-donnees.git
cd masque-donnees
```

**2. Create and activate a virtual environment**

macOS and Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
```

Windows (PowerShell):

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

**3. Install the tool**

```bash
python -m pip install .
```

Installation downloads the build tool `setuptools`. After that, `masque-donnees` never uses the network.

<a id="utilisation"></a>

## <img src="assets/icons/utilisation.svg" width="22" height="22" alt=""> First use

**Step 1: count, without creating anything**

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

**Step 2: create the masked version**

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

**Step 3: review the result**

```text
Bonjour, je suis Alice.
Mon e-mail : [EMAIL_1], mon téléphone : [TELEPHONE_1].
Ma carte de test : [CARTE_1].
Mon numéro de sécurité sociale fictif : [NIR_1].
Vous pouvez aussi appeler le [TELEPHONE_1].
```

The first name "Alice" is still there. The next section shows how to mask it.

<a id="mots"></a>

## <img src="assets/icons/mots.svg" width="22" height="22" alt=""> Masking names

There are two methods, and you can combine them:

| | `--words LISTE` | `--noms` |
|---|---|---|
| How it works | You provide the words to mask | A local AI model looks for people's names |
| Installation | Nothing to add | spaCy and a French model |
| Reliability | Masks everything you list | Misses some names and can be wrong |
| Choose it if | You know the names | You don't know them in advance |

### With your own list: `--words`

It can contain people, companies, projects, cities and so on.

**1.** Create a file called `mes-mots.txt`, encoded in UTF-8, with one word or phrase per line. Example with [`exemples/mots.txt`](exemples/mots.txt):

```text
# Un mot ou une expression par ligne. Les majuscules et les accents
# ne comptent pas.
Alice Exemple
Alice
Bruno Fictif
```

**2.** Add the `--words` option:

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

**3.** The names are gone:

```text
id;nom;email;telephone;iban
1;[MOT_1];[EMAIL_1];[TELEPHONE_1];[IBAN_1]
2;[MOT_2];[EMAIL_2];[TELEPHONE_2];[IBAN_2]
3;[MOT_1];[EMAIL_1];[TELEPHONE_1];[IBAN_1]
```

- Capital letters, accents and hyphens don't matter: `Jean-Éric` also masks `jean eric`.
- Only whole words are masked: `Alice` does not affect `Malice`.
- Typos, plurals and nicknames are not recognized: add them to the list.
- With `--only`, the list is added to the types you choose.

> [!IMPORTANT]
> Your list contains personal data. Don't share it with the masked file. In this project, Git ignores `mes-mots.txt`.

### Automatically: `--noms`

**1.** Install spaCy and its French model once, from the project folder:

```bash
python -m pip install ".[noms]"
python -m spacy download fr_core_news_md
```

**2.** Add the `--noms` option. Example with [`exemples/courrier.txt`](exemples/courrier.txt):

```console
$ masque-donnees exemples/courrier.txt --noms
Données trouvées :
  email      1
  iban       0
  nir        0
  carte      0
  telephone  1
  nom        6
  total      8
Fichier créé : exemples/courrier.masque.txt
Relisez-le avant de le partager : la détection n'est pas parfaite.
```

**3.** Review the result:

```text
Bonjour Mme [NOM_1],

Le dossier a été transmis à [NOM_2], qui remplace [NOM_3].
Vous pouvez écrire à [EMAIL_1] ou appeler le [TELEPHONE_1].
Mme [NOM_1] et [NOM_2] se verront lundi à Lyon.

Cordialement,
[NOM_4]
```

- A name recognized once is masked everywhere in the file: here, `DUPONT` is masked too.
- Only people are looked for. Cities and companies stay: add them with `--words`.
- The model runs on your computer. The internet is only needed to install it.

> [!WARNING]
> `--noms` does not find everything. It often misses first names on their own, names in lowercase and some isolated surnames. In [`exemples/message.txt`](exemples/message.txt), for example, it does not see "Alice". For names you know, add `--words`: `masque-donnees fichier.txt --noms --words mes-mots.txt`.

<a id="docker"></a>

## <img src="assets/icons/docker.svg" width="22" height="22" alt=""> With Docker

Use the tool without installing Python. From the project folder, build the image once:

```bash
docker build -t masque-donnees .
```

Then go to the folder that contains your files. On Windows (PowerShell) and macOS:

```bash
docker run --rm --network none -v "${PWD}:/data" masque-donnees exemples/message.txt
```

On Linux, add your user ID so that you own the new file:

```bash
docker run --rm --network none --user "$(id -u):$(id -g)" -v "${PWD}:/data" masque-donnees exemples/message.txt
```

- `--network none` cuts the container's network: your data cannot leave it over the internet.
- `-v "${PWD}:/data"` gives access to the current folder and nothing else. Use paths relative to that folder.
- The image stays small: it does not contain spaCy, so `--noms` is not available in it. `--words` works.
- The container does not run as administrator and disappears after use. The masked file stays in your folder.

<a id="options"></a>

## <img src="assets/icons/options.svg" width="22" height="22" alt=""> Options

| Option | Effect |
|---|---|
| `-o SORTIE`, `--output SORTIE` | Chooses the file to create. Default: `nom.masque.ext`, next to the original. |
| `--dry-run` | Counts the data without creating a file. |
| `--only TYPES` | Masks only some types, for example `--only email,iban`. |
| `--words LISTE` | Also masks the words in a list, one per line. |
| `--noms` | Also looks for people's names. Requires spaCy. |
| `--force` | Replaces the output file if it already exists. |
| `--version` | Shows the version. |
| `-h`, `--help` | Shows the help. |

<details>
<summary>Full output of <code>masque-donnees --help</code> (in French)</summary>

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
  --noms               cherche aussi les noms de personnes (demande spaCy, imparfait)
  --force              remplace le fichier de sortie s'il existe
  --version            affiche la version
  -h, --help           affiche cette aide
```

</details>

Accepted formats: `.txt`, `.md`, `.log` and `.csv`, encoded in UTF-8.

<a id="donnees"></a>

## <img src="assets/icons/donnees.svg" width="22" height="22" alt=""> Detected data

| Type | Fictional example | Label | Check |
|---|---|---|---|
| `email` | `alice@example.com` | `[EMAIL_1]` | Shape of the address |
| `iban` | `FR76 3000 6000 0112 3456 7890 189` | `[IBAN_1]` | Length for the country and modulo 97 |
| `nir` (French social security number) | `1 00 01 99 999 999 80` | `[NIR_1]` | Check key, Corsica included |
| `carte` (payment card) | `4111 1111 1111 1111` | `[CARTE_1]` | Luhn algorithm |
| `telephone` | `06 39 98 12 34`, `+33 6 39 98 12 34` | `[TELEPHONE_1]` | French format |
| `mot` (word) | `Alice Exemple` | `[MOT_1]` | Found in your `--words` list |
| `nom` (name) | `Jean-Pierre Martin` | `[NOM_1]` | Guessed by a model, with `--noms` |

<a id="architecture"></a>

## <img src="assets/icons/architecture.svg" width="22" height="22" alt=""> Architecture

The tool has three main files, each with one role: `cli.py` talks to you, `detectors.py` searches, `masker.py` replaces. A fourth, `names.py`, is only used with the `--noms` option.

```mermaid
flowchart TD
    A["Original file"] --> E1["1. Read the command<br/>cli.py"]
    E1 --> E2["2. Open the file<br/>cli.py"]
    E2 --> E3["3. Search and check<br/>detectors.py"]
    E3 --> E4["4. Hide<br/>masker.py"]
    E4 -->|next detector| E3
    E4 -->|all done| E5["5. Apply the labels<br/>masker.py"]
    E5 --> F{"--dry-run?"}
    F -->|Yes| G["Number of detections"]
    F -->|No| E6["6. Write the result<br/>cli.py"]
    E6 --> H["New masked file<br/>and number of detections"]

    classDef etape fill:#123f39,stroke:#1f9e89,color:#ffffff
    classDef fichier fill:#ffc857,stroke:#b98512,color:#29330f
    class E1,E2,E3,E4,E5,E6,F etape
    class A,G,H fichier
```

### Step by step

Let's follow this sentence, with a `--words` list that contains `Alice`:

```text
Alice : 06 39 98 12 34 ou +33 6 39 98 12 34
```

**1. Read the command.** The tool checks which file to process and which options you chose. An unknown option stops it right away.

**2. Open the file.** It checks that the file exists, that its format is accepted and that it is in UTF-8. The original is only read.

**3. Search and check.** Each detector goes through the text in this order: emails, IBANs, social security numbers, cards, phone numbers, then your list (`--words`) and names (`--noms`). When the format has a check key, a calculation confirms the number. Here, the phone detector returns the position of each number and a shared **key**:

| Text found | Position | Key |
|---|---|---|
| `06 39 98 12 34` | 8 to 22 | `639981234` |
| `+33 6 39 98 12 34` | 26 to 43 | `639981234` |

**4. Hide.** After each detector, the parts it found are hidden from the next ones. A number inside an email address or an IBAN is therefore never mistaken for a phone number.

**5. Apply the labels.** Same key, same label. Both ways of writing the number therefore become `[TELEPHONE_1]`:

```text
[MOT_1] : [TELEPHONE_1] ou [TELEPHONE_1]
```

**6. Write the result.** The tool creates a new file and shows how many items it found, never the data itself. With `--dry-run`, it only shows the count.

### File organization

```text
masque-donnees/
├── src/masque_donnees/
│   ├── __init__.py      version
│   ├── __main__.py      allows "python -m masque_donnees"
│   ├── cli.py           options, reading, writing, messages
│   ├── detectors.py     search for and check data
│   ├── masker.py        stable labels and replacement
│   └── names.py         optional name detection
├── tests/               automated tests
├── exemples/            fictional files
├── assets/              images for this README
├── .github/workflows/   runs the tests on GitHub
├── CONTRIBUTING.md      contribution guide
├── Dockerfile           Docker image
├── LICENSE              MIT license
└── pyproject.toml       installation and settings
```

<a id="fonctions"></a>

## <img src="assets/icons/fonctions.svg" width="22" height="22" alt=""> The functions in plain words

### `cli.py`: talk to the user

| Function | What it does |
|---|---|
| `main` | The conductor: calls the other functions in order and shows the summary |
| `creer_analyseur` | Defines the options and the help text |
| `types_demandes` | Checks the types given to `--only` |
| `lire` | Checks, then opens the file to mask |
| `lire_mots` | Reads the list given to `--words` |
| `ecrire` | Creates the new file without ever touching the original |

### `detectors.py`: search and check

| Function | What it does | Example |
|---|---|---|
| `chercher_emails` | Looks for the shape `name@domain.extension` | `alice@example.com` |
| `chercher_ibans` | Looks for a country code followed by the right number of characters | `FR76 3000…` |
| `chercher_nirs` | Looks for 15 characters: sex, year, month, place, order, key | `1 00 01 99…` |
| `chercher_cartes` | Looks for a series of 13 to 19 digits | `4111 1111…` |
| `chercher_telephones` | Looks for a French number, as `0…` or `+33…` | `06 39 98 12 34` |
| `detecteur_de_mots` | Builds a detector from your list | `Alice` |
| `compacter` | Removes spaces and hyphens to compare two numbers | `06 39…` → `0639…` |
| `simplifier` | Removes capitals and accents to compare two words | `Élodie` → `elodie` |

Three functions act as checks, to avoid masking just any number:

| Function | The calculation in one sentence |
|---|---|
| `iban_valide` | Move the first 4 characters to the end, turn letters into numbers, then divide by 97: the remainder must be 1 |
| `luhn_valide` | From the right, double every second digit (subtracting 9 if the result is above 9), then add everything up: the total must be a multiple of 10 |
| `nir_valide` | Divide the first 13 digits by 97: the key must equal 97 minus the remainder |

### `masker.py`: replace

| Function | What it does |
|---|---|
| `masquer` | Runs the detectors, then replaces each item with its label |
| `_effacer` | Hides a part already found from the next detectors |
| `_premier_numero_libre` | Avoids reusing a label already present in the text |

### `names.py`: guess names, with `--noms`

| Function | What it does |
|---|---|
| `charger_modele` | Loads spaCy and its French model |
| `detecteur_de_noms` | Splits the text into lines and cells, has the model read them, then looks everywhere for the names it recognized |
| `nettoyer` | Removes "Mme" or "M." and drops anything that is not a name |

### Libraries used

| Library | Role | Included with Python |
|---|---|---|
| `re` | Find data by its shape | Yes |
| `argparse` | Read the options | Yes |
| `pathlib` | Read and create files | Yes |
| `unicodedata` | Ignore accents | Yes |
| `spaCy` | Recognize names, with `--noms` | No, optional |
| `pytest` | Run the tests | No, for development |

### Use it in your own Python code

```python
from masque_donnees.masker import masquer

texte, comptes = masquer("Écrivez à alice@example.com")
print(texte)             # Écrivez à [EMAIL_1]
print(comptes["email"])  # 1
```

<a id="detecteur"></a>

## <img src="assets/icons/detecteur.svg" width="22" height="22" alt=""> Adding a detector

Example with French license plates (`AB-123-CD`).

**1.** In `src/masque_donnees/detectors.py`, before `DETECTEURS`, write the search:

```python
PLAQUE = re.compile(r"(?<![0-9A-Za-z])[A-Z]{2}-[0-9]{3}-[A-Z]{2}(?![0-9A-Za-z])")


def chercher_plaques(texte: str) -> Iterator[Trouvaille]:
    for m in PLAQUE.finditer(texte):
        yield m.start(), m.end(), m.group()
```

**2.** Add a line at the end of `DETECTEURS`:

```python
    Detecteur("plaque", "PLAQUE", chercher_plaques),
```

**3.** In `tests/test_detectors.py`, add `("plaque", "AB-123-CD")` to the valid values and `"AB-1234-CD"` to the false positives, then run `python -m pytest`.

The `--only plaque` option and the help update themselves.

<a id="securite"></a>

## <img src="assets/icons/securite.svg" width="22" height="22" alt=""> Security and limits

**What the tool guarantees**

- It makes no network access, even with `--noms`.
- It has no required dependencies.
- It refuses to write over the original file, even with `--force`.
- It never shows the data it finds, only how many items.
- It saves no table linking labels to data.

**What it does not do**

- It does not detect postal addresses or dates of birth.
- Without an option, it does not mask names. `--noms` finds some of them, and `--words` masks only what you list.
- It does not understand the meaning of the text. Only `--noms` uses an AI model, locally.
- It only recognizes phone numbers in the mainland French format (`0…` or `+33`).
- It misses numbers damaged by a spreadsheet, for example without the leading `0`.
- It misses numbers split by a line break and those whose key is wrong or missing.
- It can wrongly mask a number that looks like personal data.

The file name is not changed. A masked file can still make it possible to identify someone by cross-referencing: under the GDPR, don't automatically treat it as anonymous.

<a id="feuille-de-route"></a>

## <img src="assets/icons/feuille-de-route.svg" width="22" height="22" alt=""> Roadmap

- [ ] Phone numbers from other countries
- [ ] SIREN and SIRET numbers (French company IDs)
- [ ] JSON files

<a id="contribuer"></a>

## <img src="assets/icons/contribuer.svg" width="22" height="22" alt=""> Contributing

Contributions are welcome: read [CONTRIBUTING.md](CONTRIBUTING.md) (in French). Never put real personal data in an issue or a pull request.

<a id="licence"></a>

## <img src="assets/icons/licence.svg" width="22" height="22" alt=""> License

Released under the [MIT license](LICENSE).
