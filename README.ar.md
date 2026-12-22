<div dir="rtl">

![إخفاء البيانات: ملفاتك دون بياناتك الشخصية](assets/banner.ar.svg)

<a href="README.md"><img src="assets/lang/en.svg" height="34" alt="English"></a>
<a href="README.fr.md"><img src="assets/lang/fr.svg" height="34" alt="Français"></a>
<a href="README.ar.md"><img src="assets/lang/ar-on.svg" height="34" alt="العربية"></a>

# إخفاء البيانات

**استبدل عناوين البريد الإلكتروني وأرقام الهاتف وأرقام IBAN والبطاقات البنكية وأرقام الضمان الاجتماعي في ملفك برموز قبل مشاركته.** كل شيء يحدث على جهازك. اسم الأمر هو <span dir="ltr">`masque-donnees`</span>.

[![Tests](../../actions/workflows/tests.yml/badge.svg)](../../actions/workflows/tests.yml)
![Python 3.10 أو أحدث](https://img.shields.io/badge/python-3.10%2B-1f6f63)
[![رخصة MIT](https://img.shields.io/badge/license-MIT-1f6f63)](LICENSE)

![الأداة تخفي بيانات رسالة ثم تعرض النتيجة](assets/demo.svg)

> [!WARNING]
> الكشف ليس مثاليًا. افتراضيًا، **لا يتم إخفاء الأسماء والعناوين البريدية**: انظر [إخفاء الأسماء](#mots). راجع النتيجة دائمًا قبل مشاركتها.

> [!NOTE]
> صُممت الأداة للبيانات الفرنسية: أرقام الهاتف والضمان الاجتماعي والأسماء. ورسائلها باللغة الفرنسية.

## المحتويات

**اكتشف:** [قبل وبعد](#avant-apres) · [فيمَ تفيد](#usages)  
**استخدم:** [التثبيت](#installation) · [أول استخدام](#utilisation) · [إخفاء الأسماء](#mots) · [باستخدام Docker](#docker) · [الخيارات](#options) · [البيانات المكتشفة](#donnees)  
**افهم:** [البنية](#architecture) · [الدوال](#fonctions) · [إضافة كاشف](#detecteur) · [الأمان والحدود](#securite)  
**شارك:** [خارطة الطريق](#feuille-de-route) · [المساهمة](#contribuer) · [الرخصة](#licence)

<a id="avant-apres"></a>

## <img src="assets/icons/avant-apres.svg" width="22" height="22" alt=""> قبل وبعد

الملف [<span dir="ltr">`exemples/clients.csv`</span>](exemples/clients.csv)، وكل بياناته خيالية:

<div dir="ltr">

```text
id;nom;email;telephone;iban
1;Alice Exemple;alice@example.com;06 39 98 12 34;FR76 3000 6000 0112 3456 7890 189
2;Bruno Fictif;bruno@example.org;+33 6 39 98 56 78;DE89 3704 0044 0532 0130 00
3;Alice Exemple;ALICE@example.com;0639981234;FR7630006000011234567890189
```

</div>

يصبح:

<div dir="ltr">

```text
id;nom;email;telephone;iban
1;Alice Exemple;[EMAIL_1];[TELEPHONE_1];[IBAN_1]
2;Bruno Fictif;[EMAIL_2];[TELEPHONE_2];[IBAN_2]
3;Alice Exemple;[EMAIL_1];[TELEPHONE_1];[IBAN_1]
```

</div>

السطران 1 و3 يخصان الشخص نفسه: لذلك يحصلان على **الرموز نفسها**، حتى لو كُتبت البيانات بطريقة مختلفة. وهكذا يبقى الملف قابلًا للاستخدام. أما الأسماء فما زالت ظاهرة: يوجد [خياران](#mots) لإخفائها أيضًا.

<a id="usages"></a>

## <img src="assets/icons/usages.svg" width="22" height="22" alt=""> فيمَ تفيد

- **سؤال أداة ذكاء اصطناعي** عن ملف دون إعطائها بيانات زبائنك.
- **إرسال سجل أخطاء** إلى الدعم الفني أو إلى متعاقد خارجي.
- **إعداد بيانات للتجربة** من ملف حقيقي مع الحفاظ على الروابط بين الأسطر.

<a id="installation"></a>

## <img src="assets/icons/installation.svg" width="22" height="22" alt=""> التثبيت

تحتاج إلى [Python 3.10 أو أحدث](https://www.python.org/downloads/) وإلى [Git](https://git-scm.com/downloads).

**1. تنزيل المشروع**

<div dir="ltr">

```bash
git clone https://github.com/IhebZaidi/masque-donnees.git
cd masque-donnees
```

</div>

**2. إنشاء بيئة افتراضية وتفعيلها**

على macOS وLinux:

<div dir="ltr">

```bash
python3 -m venv .venv
source .venv/bin/activate
```

</div>

على Windows (PowerShell):

<div dir="ltr">

```powershell
py -m venv .venv
.venv\Scripts\Activate.ps1
```

</div>

**3. تثبيت الأداة**

<div dir="ltr">

```bash
python -m pip install .
```

</div>

يقوم التثبيت بتنزيل أداة البناء <span dir="ltr">`setuptools`</span>. بعد ذلك، لا تستخدم <span dir="ltr">`masque-donnees`</span> الشبكة أبدًا.

<a id="utilisation"></a>

## <img src="assets/icons/utilisation.svg" width="22" height="22" alt=""> أول استخدام

**الخطوة 1: العدّ دون إنشاء أي ملف**

<div dir="ltr">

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

</div>

**الخطوة 2: إنشاء النسخة المخفية**

<div dir="ltr">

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

</div>

**الخطوة 3: مراجعة النتيجة**

<div dir="ltr">

```text
Bonjour, je suis Alice.
Mon e-mail : [EMAIL_1], mon téléphone : [TELEPHONE_1].
Ma carte de test : [CARTE_1].
Mon numéro de sécurité sociale fictif : [NIR_1].
Vous pouvez aussi appeler le [TELEPHONE_1].
```

</div>

بقي الاسم «Alice» ظاهرًا. القسم التالي يشرح كيفية إخفائه.

<a id="mots"></a>

## <img src="assets/icons/mots.svg" width="22" height="22" alt=""> إخفاء الأسماء

توجد طريقتان، ويمكنك الجمع بينهما:

| | <span dir="ltr">`--words LISTE`</span> | <span dir="ltr">`--noms`</span> |
|---|---|---|
| المبدأ | أنت تحدد الكلمات المراد إخفاؤها | نموذج ذكاء اصطناعي محلي يبحث عن أسماء الأشخاص |
| التثبيت | لا شيء إضافي | spaCy ونموذج فرنسي |
| الدقة | تخفي كل ما تكتبه في القائمة | يفوّت بعض الأسماء وقد يخطئ |
| اخترها إذا | كنت تعرف الأسماء | كنت لا تعرفها مسبقًا |

### باستخدام قائمتك: <span dir="ltr">`--words`</span>

يمكن أن تحتوي على أشخاص أو شركات أو مشاريع أو مدن وغيرها.

**1.** أنشئ ملفًا باسم <span dir="ltr">`mes-mots.txt`</span> بترميز UTF-8، مع كلمة أو عبارة واحدة في كل سطر. مثال مع [<span dir="ltr">`exemples/mots.txt`</span>](exemples/mots.txt):

<div dir="ltr">

```text
# Un mot ou une expression par ligne. Les majuscules et les accents
# ne comptent pas.
Alice Exemple
Alice
Bruno Fictif
```

</div>

**2.** أضف الخيار <span dir="ltr">`--words`</span>:

<div dir="ltr">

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

</div>

**3.** اختفت الأسماء:

<div dir="ltr">

```text
id;nom;email;telephone;iban
1;[MOT_1];[EMAIL_1];[TELEPHONE_1];[IBAN_1]
2;[MOT_2];[EMAIL_2];[TELEPHONE_2];[IBAN_2]
3;[MOT_1];[EMAIL_1];[TELEPHONE_1];[IBAN_1]
```

</div>

- الأحرف الكبيرة وعلامات النبر والشرطات لا تهم: <span dir="ltr">`Jean-Éric`</span> يخفي أيضًا <span dir="ltr">`jean eric`</span>.
- تُخفى الكلمات الكاملة فقط: <span dir="ltr">`Alice`</span> لا تؤثر في <span dir="ltr">`Malice`</span>.
- لا يتم التعرف على الأخطاء الإملائية وصيغ الجمع والألقاب: أضفها إلى القائمة.
- مع <span dir="ltr">`--only`</span>، تُضاف القائمة إلى الأنواع المختارة.

> [!IMPORTANT]
> قائمتك تحتوي على بيانات شخصية. لا تشاركها مع الملف المخفي. في هذا المشروع، يتجاهل Git الملف <span dir="ltr">`mes-mots.txt`</span>.

### تلقائيًا: <span dir="ltr">`--noms`</span>

**1.** ثبّت spaCy ونموذجه الفرنسي مرة واحدة من مجلد المشروع:

<div dir="ltr">

```bash
python -m pip install ".[noms]"
python -m spacy download fr_core_news_md
```

</div>

**2.** أضف الخيار <span dir="ltr">`--noms`</span>. مثال مع [<span dir="ltr">`exemples/courrier.txt`</span>](exemples/courrier.txt):

<div dir="ltr">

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

</div>

**3.** راجع النتيجة:

<div dir="ltr">

```text
Bonjour Mme [NOM_1],

Le dossier a été transmis à [NOM_2], qui remplace [NOM_3].
Vous pouvez écrire à [EMAIL_1] ou appeler le [TELEPHONE_1].
Mme [NOM_1] et [NOM_2] se verront lundi à Lyon.

Cordialement,
[NOM_4]
```

</div>

- الاسم الذي يتم التعرف عليه مرة واحدة يُخفى في كل الملف: هنا تم إخفاء <span dir="ltr">`DUPONT`</span> أيضًا.
- يتم البحث عن الأشخاص فقط. المدن والشركات تبقى ظاهرة: أضفها باستخدام <span dir="ltr">`--words`</span>.
- يعمل النموذج على جهازك. الإنترنت ضروري للتثبيت فقط.

> [!WARNING]
> الخيار <span dir="ltr">`--noms`</span> لا يجد كل شيء. غالبًا ما يفوّت الأسماء الأولى وحدها، والأسماء المكتوبة بأحرف صغيرة، وبعض ألقاب العائلات المنفردة. في [<span dir="ltr">`exemples/message.txt`</span>](exemples/message.txt) مثلًا، لا يرى «Alice». للأسماء التي تعرفها، أضف <span dir="ltr">`--words`</span>: <span dir="ltr">`masque-donnees fichier.txt --noms --words mes-mots.txt`</span>.

<a id="docker"></a>

## <img src="assets/icons/docker.svg" width="22" height="22" alt=""> باستخدام Docker

لاستخدام الأداة دون تثبيت Python. من مجلد المشروع، أنشئ الصورة مرة واحدة:

<div dir="ltr">

```bash
docker build -t masque-donnees .
```

</div>

ثم انتقل إلى المجلد الذي يحتوي على ملفاتك. على Windows (PowerShell) وmacOS:

<div dir="ltr">

```bash
docker run --rm --network none -v "${PWD}:/data" masque-donnees exemples/message.txt
```

</div>

على Linux، أضف معرّف المستخدم ليكون الملف الجديد ملكًا لك:

<div dir="ltr">

```bash
docker run --rm --network none --user "$(id -u):$(id -g)" -v "${PWD}:/data" masque-donnees exemples/message.txt
```

</div>

- الخيار <span dir="ltr">`--network none`</span> يقطع الشبكة عن الحاوية: لا يمكن لبياناتك أن تخرج منها عبر الإنترنت.
- الخيار <span dir="ltr">`-v "${PWD}:/data"`</span> يعطي الوصول إلى المجلد الحالي فقط. استخدم مسارات نسبية إلى هذا المجلد.
- تبقى الصورة خفيفة: لا تحتوي على spaCy، لذلك لا يتوفر فيها <span dir="ltr">`--noms`</span>. أما <span dir="ltr">`--words`</span> فيعمل.
- لا تعمل الحاوية بصلاحيات المدير وتختفي بعد الاستخدام. يبقى الملف المخفي في مجلدك.

<a id="options"></a>

## <img src="assets/icons/options.svg" width="22" height="22" alt=""> الخيارات

| الخيار | التأثير |
|---|---|
| <span dir="ltr">`-o SORTIE`</span>، <span dir="ltr">`--output SORTIE`</span> | يحدد الملف المراد إنشاؤه. افتراضيًا: <span dir="ltr">`nom.masque.ext`</span> بجانب الملف الأصلي. |
| <span dir="ltr">`--dry-run`</span> | يعدّ البيانات دون إنشاء ملف. |
| <span dir="ltr">`--only TYPES`</span> | يخفي أنواعًا معينة فقط، مثل <span dir="ltr">`--only email,iban`</span>. |
| <span dir="ltr">`--words LISTE`</span> | يخفي أيضًا كلمات قائمة، كلمة في كل سطر. |
| <span dir="ltr">`--noms`</span> | يبحث أيضًا عن أسماء الأشخاص. يتطلب spaCy. |
| <span dir="ltr">`--force`</span> | يستبدل ملف النتيجة إذا كان موجودًا. |
| <span dir="ltr">`--version`</span> | يعرض رقم الإصدار. |
| <span dir="ltr">`-h`</span>، <span dir="ltr">`--help`</span> | يعرض المساعدة. |

<details>
<summary>النص الكامل للمساعدة (بالفرنسية)</summary>

<div dir="ltr">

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

</div>

</details>

الصيغ المقبولة: <span dir="ltr">`.txt`</span> و<span dir="ltr">`.md`</span> و<span dir="ltr">`.log`</span> و<span dir="ltr">`.csv`</span> بترميز UTF-8.

<a id="donnees"></a>

## <img src="assets/icons/donnees.svg" width="22" height="22" alt=""> البيانات المكتشفة

| النوع | مثال خيالي | الرمز | التحقق |
|---|---|---|---|
| <span dir="ltr">`email`</span> (بريد إلكتروني) | <span dir="ltr">`alice@example.com`</span> | <span dir="ltr">`[EMAIL_1]`</span> | شكل العنوان |
| <span dir="ltr">`iban`</span> (حساب بنكي) | <span dir="ltr">`FR76 3000 6000 0112 3456 7890 189`</span> | <span dir="ltr">`[IBAN_1]`</span> | الطول حسب البلد وباقي القسمة على 97 |
| <span dir="ltr">`nir`</span> (رقم الضمان الاجتماعي الفرنسي) | <span dir="ltr">`1 00 01 99 999 999 80`</span> | <span dir="ltr">`[NIR_1]`</span> | مفتاح التحقق، بما في ذلك كورسيكا |
| <span dir="ltr">`carte`</span> (بطاقة بنكية) | <span dir="ltr">`4111 1111 1111 1111`</span> | <span dir="ltr">`[CARTE_1]`</span> | خوارزمية Luhn |
| <span dir="ltr">`telephone`</span> (هاتف) | <span dir="ltr">`06 39 98 12 34`</span>، <span dir="ltr">`+33 6 39 98 12 34`</span> | <span dir="ltr">`[TELEPHONE_1]`</span> | الصيغة الفرنسية |
| <span dir="ltr">`mot`</span> (كلمة) | <span dir="ltr">`Alice Exemple`</span> | <span dir="ltr">`[MOT_1]`</span> | موجود في قائمة <span dir="ltr">`--words`</span> |
| <span dir="ltr">`nom`</span> (اسم) | <span dir="ltr">`Jean-Pierre Martin`</span> | <span dir="ltr">`[NOM_1]`</span> | يخمّنه نموذج مع <span dir="ltr">`--noms`</span> |

<a id="architecture"></a>

## <img src="assets/icons/architecture.svg" width="22" height="22" alt=""> البنية

تتكون الأداة من ثلاثة ملفات رئيسية، لكل منها دور: <span dir="ltr">`cli.py`</span> يتواصل معك، و<span dir="ltr">`detectors.py`</span> يبحث، و<span dir="ltr">`masker.py`</span> يستبدل. وهناك ملف رابع، <span dir="ltr">`names.py`</span>، يُستخدم فقط مع الخيار <span dir="ltr">`--noms`</span>.

<div dir="ltr">

```mermaid
flowchart TD
    A["الملف الأصلي"] --> E1["1. قراءة الأمر<br/>cli.py"]
    E1 --> E2["2. فتح الملف<br/>cli.py"]
    E2 --> E3["3. البحث والتحقق<br/>detectors.py"]
    E3 --> E4["4. الحجب<br/>masker.py"]
    E4 -->|الكاشف التالي| E3
    E4 -->|انتهت كلها| E5["5. وضع الرموز<br/>masker.py"]
    E5 --> F{"--dry-run"}
    F -->|نعم| G["عدد البيانات المكتشفة"]
    F -->|لا| E6["6. كتابة النتيجة<br/>cli.py"]
    E6 --> H["ملف مخفي جديد<br/>وعدد البيانات المكتشفة"]

    classDef etape fill:#123f39,stroke:#1f9e89,color:#ffffff
    classDef fichier fill:#ffc857,stroke:#b98512,color:#29330f
    class E1,E2,E3,E4,E5,E6,F etape
    class A,G,H fichier
```

</div>

### خطوة بخطوة

لنتابع هذه الجملة، مع قائمة <span dir="ltr">`--words`</span> تحتوي على <span dir="ltr">`Alice`</span>:

<div dir="ltr">

```text
Alice : 06 39 98 12 34 ou +33 6 39 98 12 34
```

</div>

**1. قراءة الأمر.** تتحقق الأداة من الملف المراد معالجته ومن الخيارات التي اخترتها. أي خيار غير معروف يوقفها فورًا.

**2. فتح الملف.** تتحقق من وجود الملف ومن أن صيغته مقبولة وترميزه UTF-8. الملف الأصلي يُقرأ فقط.

**3. البحث والتحقق.** يمر كل كاشف على النص بهذا الترتيب: البريد الإلكتروني، ثم IBAN، ثم أرقام الضمان الاجتماعي، ثم البطاقات، ثم الهواتف، ثم قائمتك (<span dir="ltr">`--words`</span>) والأسماء (<span dir="ltr">`--noms`</span>). عندما تحتوي الصيغة على مفتاح تحقق، تؤكد عملية حسابية صحة الرقم. هنا، يعيد كاشف الهواتف موضع كل رقم و**مفتاحًا** مشتركًا:

| النص المكتشف | الموضع | المفتاح |
|---|---|---|
| <span dir="ltr">`06 39 98 12 34`</span> | من 8 إلى 22 | <span dir="ltr">`639981234`</span> |
| <span dir="ltr">`+33 6 39 98 12 34`</span> | من 26 إلى 43 | <span dir="ltr">`639981234`</span> |

**4. الحجب.** بعد كل كاشف، تُحجب الأجزاء المكتشفة عن الكواشف التالية. لذلك لا يُعتبر رقم داخل بريد إلكتروني أو داخل IBAN رقم هاتف أبدًا.

**5. وضع الرموز.** المفتاح نفسه يعني الرمز نفسه. لذلك تصبح كتابتا الرقم معًا <span dir="ltr">`[TELEPHONE_1]`</span>:

<div dir="ltr">

```text
[MOT_1] : [TELEPHONE_1] ou [TELEPHONE_1]
```

</div>

**6. كتابة النتيجة.** تنشئ الأداة ملفًا جديدًا وتعرض عدد البيانات المكتشفة، ولا تعرض البيانات نفسها أبدًا. مع <span dir="ltr">`--dry-run`</span>، تعرض العدد فقط.

### تنظيم الملفات

<div dir="ltr">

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

</div>

<a id="fonctions"></a>

## <img src="assets/icons/fonctions.svg" width="22" height="22" alt=""> شرح مبسط للدوال

### الملف <span dir="ltr">`cli.py`</span>: التواصل مع المستخدم

| الدالة | ماذا تفعل |
|---|---|
| <span dir="ltr">`main`</span> | قائد الأوركسترا: تستدعي الدوال الأخرى بالترتيب وتعرض الملخص |
| <span dir="ltr">`creer_analyseur`</span> | تحدد الخيارات ونص المساعدة |
| <span dir="ltr">`types_demandes`</span> | تتحقق من الأنواع المعطاة للخيار <span dir="ltr">`--only`</span> |
| <span dir="ltr">`lire`</span> | تتحقق من الملف ثم تفتحه |
| <span dir="ltr">`lire_mots`</span> | تقرأ القائمة المعطاة للخيار <span dir="ltr">`--words`</span> |
| <span dir="ltr">`ecrire`</span> | تنشئ الملف الجديد دون لمس الأصلي أبدًا |

### الملف <span dir="ltr">`detectors.py`</span>: البحث والتحقق

| الدالة | ماذا تفعل | مثال |
|---|---|---|
| <span dir="ltr">`chercher_emails`</span> | تبحث عن الشكل <span dir="ltr">`name@domain.extension`</span> | <span dir="ltr">`alice@example.com`</span> |
| <span dir="ltr">`chercher_ibans`</span> | تبحث عن رمز بلد يليه العدد الصحيح من الأحرف | <span dir="ltr">`FR76 3000…`</span> |
| <span dir="ltr">`chercher_nirs`</span> | تبحث عن 15 حرفًا: الجنس، السنة، الشهر، المكان، الترتيب، المفتاح | <span dir="ltr">`1 00 01 99…`</span> |
| <span dir="ltr">`chercher_cartes`</span> | تبحث عن سلسلة من 13 إلى 19 رقمًا | <span dir="ltr">`4111 1111…`</span> |
| <span dir="ltr">`chercher_telephones`</span> | تبحث عن رقم فرنسي يبدأ بـ <span dir="ltr">`0…`</span> أو <span dir="ltr">`+33…`</span> | <span dir="ltr">`06 39 98 12 34`</span> |
| <span dir="ltr">`detecteur_de_mots`</span> | تنشئ كاشفًا من قائمتك | <span dir="ltr">`Alice`</span> |
| <span dir="ltr">`compacter`</span> | تحذف المسافات والشرطات لمقارنة رقمين | <span dir="ltr">`06 39… → 0639…`</span> |
| <span dir="ltr">`simplifier`</span> | تحذف الأحرف الكبيرة وعلامات النبر لمقارنة كلمتين | <span dir="ltr">`Élodie → elodie`</span> |

ثلاث دوال تقوم بالتحقق، حتى لا يُخفى أي رقم عشوائيًا:

| الدالة | العملية الحسابية في جملة |
|---|---|
| <span dir="ltr">`iban_valide`</span> | ننقل أول 4 أحرف إلى النهاية، ونحوّل الحروف إلى أرقام، ثم نقسم على 97: يجب أن يكون الباقي 1 |
| <span dir="ltr">`luhn_valide`</span> | بدءًا من اليمين، نضاعف رقمًا من كل رقمين (ونطرح 9 إذا تجاوزت النتيجة 9)، ثم نجمع الكل: يجب أن يكون المجموع من مضاعفات 10 |
| <span dir="ltr">`nir_valide`</span> | نقسم أول 13 رقمًا على 97: يجب أن يساوي المفتاح 97 ناقص الباقي |

### الملف <span dir="ltr">`masker.py`</span>: الاستبدال

| الدالة | ماذا تفعل |
|---|---|
| <span dir="ltr">`masquer`</span> | تشغّل الكواشف ثم تستبدل كل معلومة برمزها |
| <span dir="ltr">`_effacer`</span> | تحجب الجزء المكتشف عن الكواشف التالية |
| <span dir="ltr">`_premier_numero_libre`</span> | تتجنب إعادة استخدام رمز موجود في النص |

### الملف <span dir="ltr">`names.py`</span>: تخمين الأسماء مع <span dir="ltr">`--noms`</span>

| الدالة | ماذا تفعل |
|---|---|
| <span dir="ltr">`charger_modele`</span> | تحمّل spaCy ونموذجه الفرنسي |
| <span dir="ltr">`detecteur_de_noms`</span> | تقسم النص إلى أسطر وخلايا، وتجعل النموذج يقرؤها، ثم تبحث في كل مكان عن الأسماء المكتشفة |
| <span dir="ltr">`nettoyer`</span> | تحذف «Mme» أو «M.» وتستبعد ما ليس اسمًا |

### المكتبات المستخدمة

| المكتبة | الدور | مدمجة في Python |
|---|---|---|
| <span dir="ltr">`re`</span> | البحث عن البيانات حسب شكلها | نعم |
| <span dir="ltr">`argparse`</span> | قراءة الخيارات | نعم |
| <span dir="ltr">`pathlib`</span> | قراءة الملفات وإنشاؤها | نعم |
| <span dir="ltr">`unicodedata`</span> | تجاهل علامات النبر | نعم |
| <span dir="ltr">`spaCy`</span> | التعرف على الأسماء مع <span dir="ltr">`--noms`</span> | لا، اختيارية |
| <span dir="ltr">`pytest`</span> | تشغيل الاختبارات | لا، للتطوير |

### استخدامها في برنامجك بلغة Python

<div dir="ltr">

```python
from masque_donnees.masker import masquer

texte, comptes = masquer("Écrivez à alice@example.com")
print(texte)             # Écrivez à [EMAIL_1]
print(comptes["email"])  # 1
```

</div>

<a id="detecteur"></a>

## <img src="assets/icons/detecteur.svg" width="22" height="22" alt=""> إضافة كاشف

مثال مع لوحات السيارات الفرنسية (<span dir="ltr">`AB-123-CD`</span>).

**1.** في <span dir="ltr">`src/masque_donnees/detectors.py`</span>، قبل <span dir="ltr">`DETECTEURS`</span>، اكتب البحث:

<div dir="ltr">

```python
PLAQUE = re.compile(r"(?<![0-9A-Za-z])[A-Z]{2}-[0-9]{3}-[A-Z]{2}(?![0-9A-Za-z])")


def chercher_plaques(texte: str) -> Iterator[Trouvaille]:
    for m in PLAQUE.finditer(texte):
        yield m.start(), m.end(), m.group()
```

</div>

**2.** أضف سطرًا في نهاية <span dir="ltr">`DETECTEURS`</span>:

<div dir="ltr">

```python
    Detecteur("plaque", "PLAQUE", chercher_plaques),
```

</div>

**3.** في <span dir="ltr">`tests/test_detectors.py`</span>، أضف <span dir="ltr">`("plaque", "AB-123-CD")`</span> إلى القيم الصحيحة و<span dir="ltr">`"AB-1234-CD"`</span> إلى الحالات الخاطئة، ثم شغّل <span dir="ltr">`python -m pytest`</span>.

يتم تحديث الخيار <span dir="ltr">`--only plaque`</span> ونص المساعدة تلقائيًا.

<a id="securite"></a>

## <img src="assets/icons/securite.svg" width="22" height="22" alt=""> الأمان والحدود

**ما تضمنه الأداة**

- لا تتصل بالشبكة أبدًا، حتى مع <span dir="ltr">`--noms`</span>.
- ليست لها أي مكتبة إلزامية.
- ترفض الكتابة على الملف الأصلي، حتى مع <span dir="ltr">`--force`</span>.
- لا تعرض البيانات المكتشفة أبدًا، بل عددها فقط.
- لا تحفظ أي جدول يربط الرموز بالبيانات.

**ما لا تفعله**

- لا تكتشف العناوين البريدية ولا تواريخ الميلاد.
- دون أي خيار، لا تخفي الأسماء. الخيار <span dir="ltr">`--noms`</span> يجد بعضها، و<span dir="ltr">`--words`</span> يخفي فقط ما تكتبه في القائمة.
- لا تفهم معنى النص. الخيار <span dir="ltr">`--noms`</span> وحده يستخدم نموذج ذكاء اصطناعي، على جهازك.
- تتعرف فقط على الهواتف بصيغة فرنسا القارية (<span dir="ltr">`0…`</span> أو <span dir="ltr">`+33`</span>).
- تفوّت الأرقام التي أفسدها جدول بيانات، مثلًا دون الصفر الأول.
- تفوّت الأرقام المقسومة على سطرين وتلك التي مفتاحها خاطئ أو غائب.
- قد تخفي بالخطأ رقمًا يشبه معلومة شخصية.

لا يتغير اسم الملف. قد يسمح ملف مخفي بالتعرف على شخص عبر مقارنة المعلومات: وفقًا للائحة العامة لحماية البيانات (GDPR)، لا تعتبره مجهول الهوية تلقائيًا.

<a id="feuille-de-route"></a>

## <img src="assets/icons/feuille-de-route.svg" width="22" height="22" alt=""> خارطة الطريق

- [ ] هواتف بلدان أخرى
- [ ] أرقام SIREN وSIRET (معرّفات الشركات الفرنسية)
- [ ] ملفات JSON

<a id="contribuer"></a>

## <img src="assets/icons/contribuer.svg" width="22" height="22" alt=""> المساهمة

المساهمات مرحب بها: اقرأ [CONTRIBUTING.md](CONTRIBUTING.md) (بالفرنسية). لا تضع أبدًا بيانات شخصية حقيقية في تذكرة أو في طلب دمج.

<a id="licence"></a>

## <img src="assets/icons/licence.svg" width="22" height="22" alt=""> الرخصة

موزعة بموجب [رخصة MIT](LICENSE).

</div>
