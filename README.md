# 🎬 MoodMatch

**Pick a mood. Get 10 movies.**

MoodMatch is a mood-based movie recommender. Instead of sorting by genre, it reads each movie's
description and predicts how the movie *feels*, then recommends random picks that match your mood.

🚀 **Live demo:** https://lasyap10-moodmatchapp-app-d89cof.streamlit.app/

---

## ✨ Features
- **Five moods:** 😱 Scary · 💕 Feel-Good (rom-coms) · 🗺️ Adventurous · 🌧️ Melancholic · ✨ Nostalgic
- **10 random recommendations** per click, with a 🔀 Shuffle button for a fresh set
- **Runtime filter** to cap movie length
- **"How It Was Made" tab** explaining the pipeline inside the app

---

## 🧠 How It Works

### 1. Data cleaning (SQL / DuckDB)
- Source: [*The Movies Dataset*](https://www.kaggle.com/datasets/rounakbanik/the-movies-dataset) on Kaggle (`movies_metadata.csv`)
- All cleaning lives in `cleaning.sql` and runs in **DuckDB**:
  - Parsed the genre column from JSON-style text into readable lists (e.g. `Action, Thriller`)
  - Removed documentaries, "Foreign" genre films, and movies under 60 minutes
  - Removed placeholder overviews (e.g. "No overview found") and non-English overviews
  - Skipped malformed rows in the raw CSV
- Result: **31,221 movies**

### 2. Labeling training data
There's no "mood" column in the dataset, so I created labeled examples with rules:
- **300 examples per mood** (1,500 total)
- A movie qualifies for a mood only if it matches **both**:
  - the mood's **genre rules** (e.g. Scary requires Horror; Feel-Good requires Comedy + Romance)
  - at least one **mood keyword** in its overview or tagline (e.g. "haunted", "falls in love")
- Keywords were chosen by analyzing which words appear most often in each genre's descriptions
- Movies that qualified for more than one mood were excluded so every example is unambiguous
- Keyword matching uses whole-word regex, so "toy" doesn't match "destroy"

### 3. Model
- **Features:** TF-IDF on overview + tagline text (unigrams and bigrams, English stop words removed)
- **Genres are intentionally *not* used as features.** Since labels were built from genre rules,
  including genres let the model copy the rule: accuracy jumped to ~90%, but it wasn't learning
  mood language. Training on text alone gives a lower but honest score.
- **Model comparison** (5-fold stratified cross-validation, 300 labels per mood):

| Model | CV Accuracy |
|---|---|
| Logistic Regression | 77.5% |
| Linear SVC | 78.7% |
| **Complement Naive Bayes** | **79.7%** ✅ |

- Adding taglines to the overview text improved accuracy by ~5 points
- Increasing labels from 150 to 300 per mood improved accuracy by ~2–3 points

#### Model Selection Reasoning: 
It had the highest cross-validated accuracy of the three models, it's designed specifically for text classification with word-frequency features like TF-IDF, it works well on small labeled datasets, and unlike Linear SVC it outputs probabilities, which the app uses to rank recommendations by confidence.

### 4. Recommendations
- The final model predicts a mood and confidence score for all 31,221 movies
- Genre guardrails remove contradictions (e.g. no comedies under Scary)
- Each click samples **10 random movies** from the **200 the model is most confident about** for that mood
- I also tested ranking by cosine similarity to each mood's average TF-IDF vector. Model
  confidence produced better matches for every mood, so I kept confidence.

---

## 📁 Project Structure
```
├── app.py                    # Streamlit app
├── cleaning.sql              # SQL data cleaning (DuckDB)
├── moodmatchmodel.ipynb      # Labeling, model training, evaluation, predictions
├── data/
│   ├── movies_metadata.csv   # Raw Kaggle data
│   └── predictions.csv       # Model output used by the app
├── requirements.txt
└── .streamlit/config.toml    # App theme
```

---

## 🛠️ Tech Stack
Python · SQL · DuckDB · pandas · scikit-learn · Streamlit

---

## 📜 Project History
MoodMatch was originally built in **Snowflake** (SQL cleaning, Snowpark notebooks, and Cortex for
debugging). After the Snowflake trial ended, I migrated the pipeline to **DuckDB** so it could run
locally and power a free, deployable Streamlit app. That meant adapting the SQL for a different
dialect (regex flags, string escaping, CSV parsing).

---

## 🔮 Future Improvements
- Hand-label a separate test set to measure how well predictions match human judgment, not just the labeling rules
- Try sentence embeddings for richer text features
- Add movie posters via the TMDB API

## Challenges & What I Learned
**Migrating from Snowflake to DuckDB**
SQL that worked in Snowflake broke in DuckDB. `REGEXP_REPLACE` only replaced the first match
without a `'g'` flag, and backslashes needed different escaping. I learned that "SQL" isn't one
language: every database has its own dialect, and moving code between them means testing every query.

**Messy raw data**
The Kaggle CSV had malformed rows that crashed the loader, plus placeholder overviews like
"No overview found." I learned to inspect raw data before trusting it, and to validate row counts
after each cleaning step.

**Catching my model memorizing rather than learning**
My first model scored ~90%, but it was trained on genres, the same thing I used to create the
labels, so it was just copying my rules. Removing genres dropped accuracy to ~80% but made the
model actually learn from movie descriptions. That taught me to question a score that looks too
good and to think about what the model is really learning.

**Working with AI coding assistants**
I used AI agents in VS Code to help debug errors, scaffold the Streamlit app, and explain unfamiliar
code. The biggest lesson was that AI output still needs verification: I made sure I understood each
piece before keeping it, tested its suggestions against my actual data, and pushed back when
something didn't fit my goals. It sped up the work, but the decisions about labeling, features,
and model choice were mine to make and defend.
