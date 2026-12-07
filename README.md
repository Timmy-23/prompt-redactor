# Prompt Redactor

CIS*6550 (University of Guelph, Fall 2026) project by Deborah Essien, Derick Akoto Brown and Olaleye Oluwatimilehin, for *Privacy-Preserving Generative AI: Design and Evaluation of a Sensitive Information Detection and Sanitization Tool*. A local web app that **warns** when a GenAI prompt contains personal information, lets the user **review** what was found, and then transforms it before the prompt is pasted into ChatGPT, Gemini or Copilot. The project compares two methods:

| Method | What the AI sees | Restorable? |
|---|---|---|
| **Full redaction** | Every item becomes the same token, `[REDACTED]` | No |
| **Pseudonymization** | Consistent typed placeholders: `[PERSON_1]`, `[EMAIL_1]`; the same value always gets the same placeholder | Yes, in the browser tab |

An optional extra condition, **surrogates**, replaces items with realistic fake values (e.g. "Sarah Thompson" becomes "Emily Clark"). It is not part of the main comparison.

Detection runs on the user's own machine (Python service on `127.0.0.1`). Unprotected text is never sent to any external service, and the app makes no outbound network calls.

## Setup (once)

Needs Python 3.10–3.13.

```bash
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt
python -m spacy download en_core_web_lg     # ~400 MB NER model, one-time download
```

## Run the app

```bash
python app.py
```

Open http://127.0.0.1:5000. Click **Load sample** to try it.

1. Paste a prompt and click **Check for personal information**.
2. Review the highlights. Click one to keep it as-is; select missed text to add it. Choose **Pseudonymize** or **Fully redact** (surrogates are under "Extra option").
3. Click **Create safer prompt**, then **Copy prompt**.
4. With pseudonymization (or surrogates), you can paste the AI's reply to swap the real details back in. This happens in the browser tab only.

## Surrogate values that can't be real (extra condition)

The surrogates look realistic but are chosen so they can never belong to a real person:

| Data | Fake value used |
|---|---|
| Email | Reserved domains `example.com`, `.org`, `.net` (RFC 2606). If the address was built from the person's name, the fake address is built from the fake name |
| Phone | 555-0100 to 555-0199, reserved for fiction in North America. The original format is kept |
| SIN | Starts with 0, which is never issued. Passes the checksum and keeps the format |
| Card number | Published test numbers of the same brand (Visa, Mastercard, Amex), which can't be charged |
| Postal code | Starts with Z or W, which Canada Post never uses as a first letter |
| Name, street, account ID | Random. Checked so they never match a real value in the same prompt and aren't everyday words ("Day", "Best"). Not guaranteed to be nobody's real name: this is a residual risk |

## Run the evaluation

```bash
python -m pytest -q                             # unit tests (detection, both methods, restore)
python eval/generate.py --n 400 --seed 6550     # synthetic labelled test set
python eval/evaluate.py                         # DETECTION: rules vs NER vs hybrid
python eval/compare_methods.py                  # PRIVACY: what each method leaks and reveals
python eval/utility.py --n 60 --model llama3.2:latest   # UTILITY: AI answers, similarity + blind ratings (needs Ollama)
```

### Held-out check

`eval/generate_heldout.py` builds a second test set from 26 new templates written after the detector was finished (chat-style messages, lists, mailing labels, transcripts). The detector was not changed after seeing it.

```bash
python eval/generate_heldout.py --n 200 --seed 2026
python eval/evaluate.py --data eval/data/heldout_set.jsonl --out eval/results/heldout
```

Results go to `eval/results/`.

### Utility test

This uses a local model through [Ollama](https://ollama.com). The report's results used Llama 3.2 (3B); any model Ollama lists works, for example `llama3.1:8b`. Original prompts are sent only because the dataset is synthetic.

```bash
ollama pull llama3.2
pip install -r requirements-eval.txt            # sentence-transformers, bert-score
python eval/utility.py --n 60 --model llama3.2:latest
python eval/utility_stats.py                    # paired Wilcoxon test + bootstrap CI
```

For each sampled prompt (an equal number per prompt type), the model answers the original, redacted and pseudonymized versions. The script then measures how similar each answer is to the answer to the original. Pseudonymized answers are scored after the real details are put back. Results are broken down by prompt type, by entity type, and by prompts with two or more people (`utility_report.md`). The script also writes a shuffled, blind `ratings.csv` for rubric ratings on a subset (`eval/RUBRIC.md`). After rating, run `python eval/utility.py --score`. Use `--similarity bertscore` for BERTScore, `--detections gold` to isolate the method from detection errors, and `--methods redact pseudonymize surrogate` to add the extra condition.

## User evaluation

Added after the proposal feedback. Fifteen fellow students (not on the team) completed two tasks in the app using synthetic prompts: **Task A** (review and correct the detections) and **Task B** (choose a method for two different goals). They then answered a short Google Form questionnaire. No prompts, names or recordings were kept. The tasks, questionnaire and anonymized responses are in the report (Section 2.6, Table 6) and in the supporting materials submitted on CourseLink, not in this repository.

The app also has an optional **study mode** (`python app.py --study`) that logs counts and timings only (never prompt text) to `study_data/`, which is excluded from Git. It was built for the study but was not used for the reported results.

## How it works

| File | What it does |
|---|---|
| `detector/recognizers.py` | Custom recognizers: SIN (with Luhn checksum), postal codes, street addresses, account/record IDs, Canadian phone formats, Mastercard 2-series |
| `detector/engine.py` | Builds the three detection modes and resolves overlaps (pattern matches beat NER) |
| `detector/transform.py` | Transformations: full redaction (`[REDACTED]`), pseudonymization (`[PERSON_1]`), optional surrogates; restore |
| `detector/offline.py` | Stops Presidio's `tldextract` dependency from downloading a list from the internet |
| `app.py` + `templates/` + `static/` | Local web interface: warn, review, choose a method, copy, restore |
| `eval/generate.py` | Synthetic prompts in four everyday task types (draft, summarize, advice, data) plus clean prompts with decoys, using fake data from Faker. Names come from six locales so name recall can be compared by origin |
| `eval/evaluate.py` | Detection: precision, recall and F1 per entity and prompt type; leakage; false alarms; name recall by origin |
| `eval/compare_methods.py` | Privacy: residual leakage by prompt and entity type; what each format reveals (types, number of people, same-person links); people kept apart; restore success. Perfect vs pipeline detection |
| `study/` | Study mode: tasks, recorder (counts only) and analysis script |
| `eval/utility.py` + `eval/RUBRIC.md` | Utility: answer similarity by prompt type, entity type and number of people; blind rubric ratings |

Entities in scope: names, emails, phone numbers, SINs, payment card numbers, postal codes, street addresses, and account/customer/patient/student IDs. Cities are **not** detected automatically (too many false alarms). Users can mark them by hand, and they are listed as a residual risk.

## Results (400 synthetic prompts, 1,738 labelled items)

**Detection** (threshold 0.4)

| Mode | Precision | Recall | F1 | Leakage | False alarms on clean prompts |
|---|---|---|---|---|---|
| Rules only | 1.00 | 0.63 | 0.77 | 36.9% | 0 / 70 |
| NER only | 0.98 | 0.32 | 0.48 | 68.0% | 0 / 70 |
| Hybrid | 0.99 | 0.95 | 0.97 | 5.2% | 0 / 70 |

Every remaining hybrid miss is a name (name recall 0.86). It varies by name origin: Anglo-Canadian 0.94, Chinese (romanized) 0.89, Hispanic 0.89, French-Canadian 0.87, Nigerian 0.81, South Asian 0.76.

On the **held-out set** (200 prompts, 630 items) hybrid detection reached precision 1.00, recall 0.88, leakage 12.1%, with no false alarms. All misses were names (recall 0.75), mostly in lists and mailing labels, where spaCy tags a span running from the name into an email and the overlap rule discards the whole span.

**Privacy** (`eval/results/methods_report.md`)

| | Full redaction | Pseudonymization |
|---|---|---|
| Residual leakage (pipeline / perfect detection) | 5% / 0% | 5% / 0% |
| Reveals item types, number of people, same-person links | No | Yes |
| People kept apart (prompts with 2+ people) | 0% | 100% |
| Restorable | No | Yes |

Leakage is identical because both methods share one detector. The privacy difference lies in what each format reveals.

**Utility** (60 prompts, Llama 3.2 3B, similarity to the answer for the original prompt)

| | Full redaction | Pseudonymization |
|---|---|---|
| Mean similarity | 0.61 | 0.81 |
| Answers still containing `[REDACTED]` or a placeholder | 30 / 60 | 1 / 60 |
| Refusals or non-answers (blind-rated subset of 20) | 10 | 1 |
| Rubric mean, refusals counted as 0 (0–2) | 0.73 | 1.36 |

Two raters agreed on 76% of rubric scores (weighted κ = 0.53).

## Future work

- Trim NER spans that run into a pattern match instead of discarding them (fixes most held-out misses).
- Improve name recall across origins (`en_core_web_trf`, context rules) and report recall by origin.
- Detect indirect identifiers (cities, dates of birth, health details) and support other languages.
- Show on each method card what the AI can still infer, as participants requested.
- Package as a browser extension so prompts are checked where people use AI.
