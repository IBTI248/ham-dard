# Ham-Dard datasets: verified list (checked 2026-11-08)

Every dataset named in the FYP report, checked for: does it exist, where, size, labels, license.
Sizes and label counts come from the Hugging Face dataset API or the Mendeley / GitHub pages.

**How to get them**
- **Hugging Face (HF)** datasets do *not* need a manual download: the Colab training notebook loads them
  directly with `load_dataset("<id>")`.
- **Mendeley / GitHub** datasets must be downloaded by hand and put in `ml/data/raw/<folder>/`
  (that folder is git-ignored).
- **"Ask authors"** datasets are not public: email the authors (template at the bottom).

Legend: ✅ available · ⚠️ available with a caveat · ❌ not publicly available

---

## 1. Sentiment (3-class: positive / neutral / negative)

| | Dataset | Where | Size | Labels | License | Get it |
|---|---|---|---|---|---|---|
| ✅ | **UCI Roman Urdu** (Sharf 2017) | HF `community-datasets/roman_urdu` | 20,229 | Positive / Negative / Neutral | UCI original: CC BY 4.0 | auto (HF) |
| ✅ | **RUWV-NSR** (Soomro et al. 2024) | [Mendeley v5jfhsvtmd](https://data.mendeley.com/datasets/v5jfhsvtmd) | 28,090 reviews | 5-class → merge to 3 | CC BY 4.0 | **manual** → `ml/data/raw/ruwv-nsr/` |
| ⚠️ | **Aimlab Roman Urdu sentiment** | HF `Aimlab/Sentiment-Analysis-Roman-Urdu` | 17,899 | Neutral 6,899 / pos 5,699 / neg 5,300 | none stated | auto (HF) |
| ⚠️ | *Extra, not in report:* HowMannyMore sentiment | HF `HowMannyMore/romanurdu-sentiment-dataset` | 83,309 | balanced 3-class | none stated | auto (HF) |

- RUWV-NSR also contains the **5,244-word spelling-variation file** the report uses for normalisation
  (`Roman Urdu words and English Translation with spelling variation.csv`). Download this one first.
  `build_spelling_dictionary.py` turns it into `backend/app/data/spelling_variants.json` (CC BY 4.0: keep the credit).
- HowMannyMore may be built from UCI/Aimlab, so the same sentences could end up in both training and test data.
  Use it only after de-duplicating against the test set, or skip it.

## 2. Emotion (model: 5-class happy, okay, sad, anxious, angry; the app still offers 8)

> **Decision (2026-11-08):** the model predicts 5 emotions. Stressed, lonely and hopeless stay in the app for
> mood logging but are not model classes (no Roman Urdu training data). The plan below is the original 8-class one.

| | Dataset | Where | Size | Labels | License | Get it |
|---|---|---|---|---|---|---|
| ✅ | **RUEmoCorp** *(not in report; best fit found)* | HF `Inferencelab/RUEmoCorp` (config `ruemocorp-annotated`) | 28,002 human-labelled (+134k machine-labelled "silver") | anger, disgust, sad, none, happy, fear, surprise (~4,000 each) | CC BY 4.0 | auto (HF) |
| ✅ | **Roman Urdu Emotion Lexicons** (Samreen & Ali, Data in Brief 2024) | [Mendeley d5j9fgbdcn](https://data.mendeley.com/datasets/d5j9fgbdcn/2) | 14k lexicon words + ~10k texts | 9 emotions + polarity + mood | CC BY 4.0 | **manual** → `ml/data/raw/ru-emotion-lexicon/` |
| ✅ | Reddit mental-health posts (English) | HF `kamruzzaman-asif/reddit-mental-health-classification` | 1.1M (28 subreddits) | incl. lonely 23.6k, anxiety 57.7k, depression 117k | none stated | auto (HF) |
| ✅ | Dreaddit stress (English) | HF `andreagasparini/dreaddit` | 3,553 | stressed / not | research use | auto (HF) |

**Label mapping plan → our 8 classes**

| Ours | From |
|---|---|
| happy | RUEmoCorp `happy` |
| okay | RUEmoCorp `none` |
| sad | RUEmoCorp `sad` |
| anxious | RUEmoCorp `fear` (+ English r/anxiety) |
| angry | RUEmoCorp `anger` (+ maybe `disgust`) |
| **stressed** | **no Roman Urdu source** → English Dreaddit + self-collected |
| **lonely** | **no Roman Urdu source** → English r/lonely + self-collected |
| **hopeless** | **no Roman Urdu source** → self-collected + severe-depression posts (section 3) |
| *(drop)* | RUEmoCorp `surprise`, probably `disgust` |

→ The **~700 self-collected / reviewed-synthetic** Roman Urdu items in the report are essential for
stressed, lonely and hopeless. Aim for **at least 150 each** in Roman Urdu, and keep part of them for the test set.

- The lexicon dataset's ~10k texts were **auto-annotated by keyword matching**, so treat them as weak labels.
  Don't use them in the test set.

## 3. Crisis (binary) and depression

| | Dataset | Where | Size | Labels | License | Get it |
|---|---|---|---|---|---|---|
| ✅ | **Suicide detection** (English Reddit) | HF `Ram07/Detection-for-Suicide` | 174,436 | suicide 67,356 / non-suicide 107,080 | MIT | auto (HF) |
| ⚠️ | Suicide / depression / teenagers (English Reddit) | HF `joshyii/suicide_depression_detection` | 348,110 | SuicideWatch / depression / teenagers (116k each) | none stated | auto (HF) |
| ⚠️ | **Roman Urdu depression, Twitter** (Mohmand et al., IEEE Access 2024) | [GitHub RubaMohmand/Depression-Assessment-in-RU](https://github.com/RubaMohmand/Depression-Assessment-in-RU) → `Dataset/Labeled Dataset` | 25,004 | mild / moderate / severe / non-depression | no license file: cite the paper | **manual** → `ml/data/raw/ru-depression-twitter/` |
| ❌ | Roman Urdu depression, Facebook (Rehmani et al. **2024**) | Healthcare Technology Letters | 3,000 | not / moderate / severe | listed as "on request from authors" | **ask authors** |
| ❌ | RUDA-2025 (MDPI *AI* 2025, 6(8):191) | paper only | not stated | mild / moderate / severe / not | no public download found | **ask authors** |

- **The report's "186,000 suicide samples" ≈ `Ram07` (174k).** Use a balanced sample of about 30–50k for training.
- **Depression severity is not the same as crisis.** "Severe depression" is not "suicidal right now". Don't
  label all severe posts as crisis; at most use them as extra hard negatives or as hopeless/sad examples.
- **No public Roman Urdu suicide/crisis dataset exists** (this is research gap 7 in your report). The Roman
  Urdu **crisis test set must be hand-made**: about 150–300 sentences, half crisis and half not, written or
  translated by you and checked by both team members. This is what the ≥95% recall claim is measured on.

## 4. Normalisation and code-switching

| | Dataset | Where | Size | License | Get it |
|---|---|---|---|---|---|
| ✅ | **Roman-Urdu-Parl** | HF `Mavkif/Roman-Urdu-Parl-split` | 6.33M Urdu ↔ Roman Urdu pairs | Apache-2.0 | auto (HF); use a sample, it's large |
| ✅ | RUWV-NSR variation file | (in RUWV-NSR, section 1) | 5,244 words / 19,527 variants | CC BY 4.0 | manual (same download) |
| ⚠️ | ERUPD (Furqan et al., arXiv 2412.17562) | paper only | 75,146 pairs | — | no files found online; optional, skip for now |

## 5. RAG knowledge base (not for training; for the chatbot's reference notes)

| | Dataset | Where | Size | License | Get it |
|---|---|---|---|---|---|
| ✅ | **MentalChat16K** ("16k synthetic counselling conversations, 33 topics") | HF `ShenLab/MentalChat16K` | 16,084 | MIT | auto (HF) |
| ⚠️ | Counsel-chat Q&A ("real counselor Q&A") | HF `Amod/mental_health_counseling_conversations` | ~3.5k | gated, custom license: request access on HF | request on HF |
| ✅ | Mental Health FAQ | HF `tolu07/Mental_Health_FAQ` | 98 | MIT | auto (HF) |
| ❌ | WebMD / Mayo Clinic psychoeducation | websites | — | **copyrighted: do not scrape** | use public-domain NIMH pages, or your own written summaries |

These are English. The knowledge-base chunks still need translating or summarising into Roman Urdu and
reviewing (the report's 847 curated chunks).

---

## Download checklist (only these need your hands)

- [x] RUWV-NSR → https://data.mendeley.com/datasets/v5jfhsvtmd → "Download All" → unzip to `ml/data/raw/ruwv-nsr/`
- [x] Roman Urdu Emotion Lexicons → https://data.mendeley.com/datasets/d5j9fgbdcn/2 → "Download All" → `ml/data/raw/ru-emotion-lexicon/`
- [x] Roman Urdu depression (Twitter) → https://github.com/RubaMohmand/Depression-Assessment-in-RU → download `Dataset/Labeled Dataset` → `ml/data/raw/ru-depression-twitter/`
- [ ] (optional) Request access: HF `Amod/mental_health_counseling_conversations`
- [ ] (optional) Email authors for Rehmani 2024 and RUDA-2025
- [ ] Start collecting your own Roman Urdu items for **stressed, lonely, hopeless** and the **crisis test set**

Everything else loads automatically from Hugging Face in Colab.

## Corrections for the report's bibliography

- **ERUPD** authors are Furqan, Bin Khaja & Habeeb (2024), not "Ahmed, N. et al.". It has 75,146 pairs.
- **Rehmani et al.** is **2024** (Healthcare Technology Letters), not 2023. The data is available *on request*, not public.
- The **Data in Brief emotion/mood paper** is Samreen & Ali, *Data in Brief* 52, **109906** (2024), not 109496.
  The "NRC Roman Urdu Emotion Lexicons" *are* this dataset (Roman Urdu transliteration of NRC's Urdu lexicon).
- **RUWV-NSR**: Soomro et al., *Data in Brief* 2024, doi 10.1016/j.dib.2024.111170.
- Add **RUEmoCorp** (Inferencelab, CC BY 4.0) if you use it; it isn't in the report yet.
- The **"16,000 synthetic counselling conversations across 33 topics"** = MentalChat16K (ShenLab), MIT.

## Email template for "ask authors" datasets

> Subject: Request for dataset access: [paper title]
>
> Dear Dr. [name],
> We are final-year BS Computer Science students at Pak-Austria Fachhochschule (PAF-IAST), supervised by
> [supervisor], building a Roman Urdu mental-health support chatbot. We would be grateful for access to the
> dataset from your paper "[title]" for non-commercial academic research. We will cite your work and not
> redistribute the data.
> Kind regards, [names]
