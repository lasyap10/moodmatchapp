import html
import pandas as pd
import streamlit as st

# =====================================================
# CUSTOMIZE HERE: text, moods, colors, button style
# =====================================================
APP_TITLE = "MoodMatch"
APP_TAGLINE = "Pick a mood. Get 10 movies."
GITHUB_URL = "https://github.com/lasyap10"   # change to your repo link
N_RECS = 10      # movies shown per click
TOP_K = 200      # random picks come from the 200 movies the model is most confident about

MOODS = {
    "Scary":       {"emoji": "😱", "blurb": "Ghosts, killers, and things that go bump in the night."},
    "Feel-Good":   {"emoji": "💕", "blurb": "Uplifting and warming end to your night."},
    "Adventurous": {"emoji": "🗺️", "blurb": "Quests, treasure, and epic journeys."},
    "Melancholic": {"emoji": "🌧️", "blurb": "Moving dramas for when you want to feel something."},
    "Nostalgic":   {"emoji": "✨", "blurb": "Magic, friendship, and childhood favorites."},
}

ACCENT = "#80629A"   # muted lilac button border
HOVER_YELLOW = "#FFF1A8"
SLIDER_BLUE = "#173F73"

GENRE_COLORS = {
    "Action": ("#FFD6D6", "#754040"),
    "Adventure": ("#FFE5B4", "#745A32"),
    "Animation": ("#D9E7FF", "#405778"),
    "Comedy": ("#FFF1A8", "#756A32"),
    "Crime": ("#D9D4E7", "#514963"),
    "Drama": ("#E7D6E8", "#684F69"),
    "Family": ("#CFE8D6", "#466650"),
    "Fantasy": ("#E5D4FF", "#654F7A"),
    "History": ("#E8D6C3", "#695744"),
    "Horror": ("#D8BFD1", "#65485B"),
    "Music": ("#BFE7E2", "#3F6965"),
    "Mystery": ("#CED9E8", "#4A5A70"),
    "Romance": ("#FFDCE8", "#7A4B5F"),
    "Science Fiction": ("#C9E6F2", "#3F687A"),
    "TV Movie": ("#E4DCCB", "#665F50"),
    "Thriller": ("#FFCFCB", "#7A4C48"),
    "War": ("#D4E0C1", "#586C43"),
    "Western": ("#F2DDBE", "#735D40"),
}

UNKNOWN_GENRE_COLORS = (
    ("#E6E6E6", "#595959"),
    ("#DDEBF7", "#496477"),
    ("#E2F0D9", "#55734A"),
)


def genre_tags(genres):
    tags = []
    for genre in str(genres).split(","):
        genre = genre.strip()
        if not genre:
            continue
        if genre in GENRE_COLORS:
            background, text = GENRE_COLORS[genre]
        else:
            background, text = UNKNOWN_GENRE_COLORS[
                sum(ord(char) for char in genre) % len(UNKNOWN_GENRE_COLORS)
            ]
        tags.append(
            f'<span class="tag" style="background:{background}; color:{text};">'
            f'{html.escape(genre)}</span>'
        )
    return "".join(tags)
CUSTOM_CSS = f"""
div.stButton > button {{
    border-radius: 999px;
    padding: 0.6rem 1rem;
    background-color: #E9DDF7;
    color: #2E1A3A;
    font-weight: 600;
    border: 2px solid {ACCENT};
    transition: all 0.15s ease;
}}
div.stButton > button:hover {{
    transform: translateY(-2px);
    background-color: {HOVER_YELLOW} !important;
    border-color: {HOVER_YELLOW} !important;
    color: #2E1A3A !important;
}}
div[data-testid="stSliderThumbValue"] {{
    color: #2E1A3A !important;
}}
.tag {{
    display: inline-block;
    padding: 2px 10px;
    margin: 2px 6px 2px 0;
    border-radius: 999px;
    background: rgba(128, 128, 128, 0.2);
    font-size: 0.8rem;
}}
[data-testid="stHeader"] {{
    background-color: {HOVER_YELLOW} !important;
    background-image: radial-gradient(circle, {SLIDER_BLUE} 1.5px, transparent 2px) !important;
    background-size: 26px 26px !important;
}}
div[data-testid="stSlider"] [data-baseweb="slider"] > div:first-child > div {{
    background-color: {HOVER_YELLOW} !important;
    background-image: linear-gradient(to right, {HOVER_YELLOW}, {HOVER_YELLOW}) !important;
}}
div[data-testid="stSlider"] [data-baseweb="slider"] [role="slider"] {{
    background-color: {HOVER_YELLOW} !important;
    border: 2px solid {ACCENT} !important;
}}
.stApp, [data-testid="stAppViewContainer"] {{
    background-color: #FFFFFF !important;
}}
"""
# =====================================================

st.set_page_config(page_title=APP_TITLE, page_icon="🎬", layout="wide")
st.markdown(f"<style>{CUSTOM_CSS}</style>", unsafe_allow_html=True)


@st.cache_data
def load_data():
    return pd.read_csv("data/predictions.csv")


df = load_data()


def pick_movies(mood, max_runtime):
    pool = df[(df["PRED_MOOD"] == mood) & (df["RUNTIME"] <= max_runtime)]
    top = pool.nlargest(TOP_K, "CONFIDENCE")
    return top.sample(n=min(N_RECS, len(top)))


if "mood" not in st.session_state:
    st.session_state.mood = None
    st.session_state.recs = None

st.title(f"🎬 {APP_TITLE}")
st.caption(APP_TAGLINE)

find_tab, about_tab = st.tabs(["🎬 Find a Movie", "🛠️ How It Was Made"])

# ---------------- FIND A MOVIE ----------------
with find_tab:
    max_runtime = st.slider("Max runtime (minutes)", 60, 240, 180, step=10)

    st.subheader("What are you in the mood for?")
    cols = st.columns(len(MOODS))
    for col, (mood, cfg) in zip(cols, MOODS.items()):
        with col:
            selected = st.session_state.mood == mood
            if st.button(f"{cfg['emoji']} {mood}", key=f"btn_{mood}",
                         use_container_width=True,
                         type="primary" if selected else "secondary"):
                st.session_state.mood = mood
                st.session_state.recs = pick_movies(mood, max_runtime)
                st.rerun()

    mood = st.session_state.mood
    if mood is None:
        st.info("👆 Pick a mood to get started.")
    else:
        st.subheader(f"{MOODS[mood]['emoji']} {mood}")
        st.write(MOODS[mood]["blurb"])

        recs = st.session_state.recs
        if recs is None or recs.empty:
            st.warning("No movies match. Try a longer max runtime.")
        else:
            for _, row in recs.iterrows():
                with st.container(border=True):
                    st.markdown(f"**{row['TITLE']}** · {int(row['RUNTIME'])} min")
                    st.markdown(genre_tags(row["GENRES"]), unsafe_allow_html=True)
                    overview = str(row["OVERVIEW"])
                    if len(overview) > 220:
                        st.write(overview[:220].rsplit(" ", 1)[0] + "…")
                        with st.expander("Read more"):
                            st.write(overview)
                    else:
                        st.write(overview)
            if st.button("🔀 Shuffle", use_container_width=True):
                st.session_state.recs = pick_movies(mood, max_runtime)
                st.rerun()

# ---------------- HOW IT WAS MADE ----------------
with about_tab:
    st.header("How It Was Made")
    st.markdown(f"""
**MoodMatch recommends movies by how they *feel*, not just their genre.** It reads each movie's
description and predicts which of five moods it fits.

#### 🧹 1. Cleaning the data
Started with **45,000+ movies** from Kaggle's *The Movies Dataset* and cleaned them with
**SQL in DuckDB** (originally built in Snowflake). Removed documentaries, short films, and movies
with missing or non-English descriptions, leaving **31,221 movies**.

#### 🏷️ 2. Teaching the model
Picked **300 example movies per mood** using two checks: the right genre *and* mood words in the
description (like "haunted" for Scary or "falls in love" for Feel-Good). Movies that fit more than
one mood were left out so every example is clear.

#### 🧠 3. The model
- **TF-IDF** turns each description into numbers by scoring which words make it stand out
- Three models were tested with **5-fold cross-validation**; **Complement Naive Bayes** won
- Trained on description text only (no genres), so it learns how moods *sound*
- **~80% accuracy** on movies it hadn't seen during training

#### 🎲 4. Recommendations
Every movie gets a predicted mood and a confidence score. Each click picks **10 random movies**
from the **200 the model is most confident about** for that mood, so you get something new
every time.

#### 🛠️ Built with
Python · SQL · DuckDB · pandas · scikit-learn · Streamlit

[View the code on GitHub]({GITHUB_URL})
    """)