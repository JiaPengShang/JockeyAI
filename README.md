# Jockey Nutrition AI

A Streamlit application that turns jockeys' handwritten food diaries and meal photos into structured nutrition data. Jockeys have to hold a tight racing weight, and their diaries are kept on paper, so the app reads the scans with an OpenAI vision model and summarises what was eaten.

## Features

**Diary PDF analysis**

1. You upload a scanned, multi-page food diary.
2. Each page is rendered to an image with PyMuPDF. *Standard* mode uses a 1.5–2× scale; *Fast* mode uses 1.0–1.2× to cut latency on large files.
3. The page is transcribed by `gpt-4o-mini`, falling back to `gpt-4o`.
4. The transcript is parsed into a fixed JSON schema: food name, category, quantity, calories, protein, carbohydrate and fat.

The results appear in five tabs:

* Page text
* A per-food table
* Nutrient totals
* A category distribution chart (Plotly)
* A dietary-advice summary

**Meal photo recognition**

1. You upload a PNG or JPEG of a meal or food label.
2. The vision model lists the foods.
3. Each food is categorised by a local TF-IDF + random-forest classifier and matched against a built-in per-100 g nutrient table to produce totals.

**Meal text analysis**

Type a free-text meal description, such as "grilled chicken 200g with rice". It goes through the same food-extraction prompt and reference nutrient table as the photo flow, and the app shows totals and a macronutrient chart.

**Key entry and BMI**

* The API key can be pasted into a field at the top of the page at runtime.
* The sidebar has a BMI calculator.

Nutrient values from the diary pipeline are model estimates, not database lookups. Treat them as approximate guidance, not dietary advice.

## Jockey-specific nutrition logic

Jockeys ride at a fixed weight, so the targets and advice aim to hold weight down without losing strength.

**Daily target profiles**

`config.py` defines two profiles, selectable in the sidebar:

| Profile | Calories | Protein | Carbohydrate | Fat | Fibre |
|---|---|---|---|---|---|
| Weight Management | 2000 kcal | 120 g | 200 g | 60 g | 25 g |
| Energy Boost | 2500 kcal | 150 g | 300 g | 80 g | 30 g |

**Target comparison**

* Photo and text analysis show each meal as a share of the chosen profile's daily targets.
* Diary analysis asks how many days the diary covers and compares the daily average with the targets. Each nutrient is marked normal (80–120 % of the target), insufficient (below) or excessive (above), and each one outside the range gets a recommendation.

**Weight**

* The sidebar calculates BMI from weight and height and labels it: underweight below 18.5, normal below 24, overweight below 28, obese above that.
* `nutrition_analyzer.py` adds racing-weight guidance: keep BMI between 18.5 and 22, avoid rapid weight loss, and monitor weight regularly.

**Diet advice**

* The diary advice tab checks each macronutrient's share of total energy: protein 10–35 %, fat 15–35 %, carbohydrate 40–65 %. It also reports food variety and the mix of food categories.
* The diary page also lists jockey-specific advice: control total calories, keep protein up to maintain muscle, avoid high-fat food before races, stay hydrated, and eat smaller meals rather than one large one.

## Architecture

```
Streamlit UI (app.py)
 ├─ pdf_processor.py      PDF → page images (PyMuPDF) → OCR → food JSON → totals, categories, advice
 ├─ ocr_processor.py      OpenAI vision calls (gpt-4o-mini, fallback gpt-4o) and the food-extraction prompt
 ├─ food_classifier.py    TF-IDF + RandomForest food → nutrient-category classifier (cached in food_classifier_model.pkl)
 ├─ nutrition_analyzer.py meal totals and goal comparison
 └─ visualization.py      Plotly charts (pies, category bars, comparisons)

diary_extractor.py        batch pipeline: diary PDF → OCR → model-assisted cleaning → structured JSON
config.py                 API key loading (.env), food categories, nutrition goal profiles
```

**Stack:**

* Python
* Streamlit
* OpenAI API (vision)
* PyMuPDF
* scikit-learn
* pandas
* Plotly

## Getting Started

Requires Python 3.9+ (developed on 3.11 and 3.13) and an OpenAI API key with access to `gpt-4o-mini`.

```bash
git clone https://github.com/JiaPengShang/JockeyAI.git
cd JockeyAI
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
```

Provide the API key in one of three ways:

```bash
python setup_env.py                 # writes OPENAI_API_KEY to .env
# or
export OPENAI_API_KEY="sk-..."      # environment variable
```

or paste it into the key field at the top of the app. `.env` is git-ignored, so never commit keys to source files.

Run the app:

```bash
streamlit run app.py                # http://localhost:8501
```

To turn a whole diary into structured JSON from the command line, run:

```bash
python diary_extractor.py JockeyDiaries230725.pdf --out diary.json --dpi 200
```

`python run_app.py` installs the requirements and starts the server on port 8501 in one step. `python test_system.py` smoke-checks the configuration, classifier and analyzer modules.

## Project Structure

| File | Purpose |
|---|---|
| `app.py` | Streamlit pages: PDF analysis, image recognition, text analysis, settings |
| `pdf_processor.py` | Page rendering, per-page OCR and food analysis, aggregation |
| `ocr_processor.py` | OpenAI vision client and prompts |
| `food_classifier.py` | Food-category classifier and reference nutrient table |
| `nutrition_analyzer.py` | Meal totals and comparison with goal profiles |
| `visualization.py` | Plotly chart builders |
| `diary_extractor.py` | Batch diary-to-JSON extraction |
| `config.py` | Settings, food categories, goal profiles |
| `setup_env.py`, `run_app.py`, `test_system.py` | Setup, launch and smoke-test helpers |
