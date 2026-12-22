"""Shared bits for the dashboard pages: paths, secrets, data loaders, translations."""
import json
import os
import sys
from pathlib import Path

import pandas as pd
import streamlit as st

ROOT = Path(__file__).resolve().parents[1]
if str(ROOT) not in sys.path:
    sys.path.insert(0, str(ROOT))
from src.config import DISTRICTS, PROCESSED  # noqa: E402,F401

LANGS = ["en", "ta", "hi", "te", "ml", "kn"]
# muted, readable on both white and charcoal
BAND_COLOURS = {"Low": "#5E8C61", "Watch": "#D8A532", "High": "#D9772B", "Severe": "#B5412F"}
ICON = str(Path(__file__).resolve().parent / "static" / "icon.svg")  # follows the browser's light/dark mode

CSS = """
<style>
/* no coloured highlight behind selected text, anywhere */
::selection { background: transparent; }
::-moz-selection { background: transparent; }
h1 { letter-spacing: -0.02em; font-weight: 600 !important; }
h2, h3 { letter-spacing: -0.01em; font-weight: 500 !important; }
.ll-eyebrow { font-size: 0.75rem; letter-spacing: 0.14em; text-transform: uppercase;
              color: var(--primary-color); font-weight: 600; margin-bottom: -0.6rem; }
.ll-rule { border: 0; border-top: 1px solid var(--border-color, rgba(128,128,128,.25)); margin: 0.2rem 0 1.2rem; }
[data-testid="stMetricValue"] { font-family: "Fraunces", serif; }
</style>
"""


def apply_style():
    st.markdown(CSS, unsafe_allow_html=True)


def is_dark():
    try:
        return st.context.theme.type == "dark"
    except Exception:
        return False


OSM_TILES = "https://tile.openstreetmap.org/{z}/{x}/{y}.png"  # free, no key (Carto now needs one)
OSM_ATTR = "© OpenStreetMap contributors"


def map_style(dark):
    """MapLibre style for plotly maps: OSM tiles, toned down; inverted to charcoal in dark mode."""
    paint = ({"raster-brightness-min": 0.9, "raster-brightness-max": 0.12, "raster-saturation": -0.85,
              "raster-contrast": -0.1} if dark else
             {"raster-saturation": -0.55, "raster-contrast": -0.1, "raster-brightness-min": 0.05})
    return {"version": 8,
            "sources": {"osm": {"type": "raster", "tiles": [OSM_TILES], "tileSize": 256, "attribution": OSM_ATTR}},
            "layers": [{"id": "bg", "type": "background",
                        "paint": {"background-color": "#1E1C1A" if dark else "#FFFFFF"}},
                       {"id": "osm", "type": "raster", "source": "osm", "paint": paint}]}


# same look for folium (Leaflet), which takes CSS filters on the tile layer
LEAFLET_CSS = {True: "invert(1) hue-rotate(180deg) brightness(0.85) saturate(0.25) contrast(0.9)",
               False: "saturate(0.45) sepia(0.12) contrast(0.95)"}


def page_header(eyebrow, title, sub=None):
    st.markdown(f"<div class='ll-eyebrow'>{eyebrow}</div>", unsafe_allow_html=True)
    st.title(title)
    if sub:
        st.caption(sub)


def load_secrets():
    """Streamlit Cloud keeps keys in st.secrets; the AI code reads os.environ. Copy them over."""
    for k in ("GEMINI_API_KEY", "ANTHROPIC_API_KEY", "LEADLINE_AI_PROVIDER", "GEMINI_MODEL"):
        if os.environ.get(k):
            continue
        try:
            v = st.secrets.get(k)
        except Exception:  # no secrets.toml locally: fine, use .env / environment
            v = None
        if v:
            os.environ[k] = str(v)


@st.cache_data
def load_lang(code):
    return json.loads((ROOT / "i18n" / f"{code}.json").read_text(encoding="utf-8"))


@st.cache_data
def load_index():
    return pd.read_csv(PROCESSED / "stress_index_monthly.csv").dropna(subset=["stress_index"])


@st.cache_data
def load_csv(name):
    p = PROCESSED / name
    return pd.read_csv(p) if p.exists() else pd.DataFrame()


@st.cache_data
def load_notes():
    p = PROCESSED / "ai_notes.json"
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def language_picker():
    """Sidebar language picker shared by every page; returns tr(key)."""
    names = {c: load_lang(c)["_language_name"] for c in LANGS}
    ss = st.session_state
    ss.setdefault("_lang", "en")  # survives page switches, unlike the widget's own state
    if "_lang_w" not in ss:
        ss["_lang_w"] = ss["_lang"]
    lang = st.sidebar.selectbox("Language / மொழி", LANGS, key="_lang_w", format_func=names.get)
    ss["_lang"] = lang
    t, en = load_lang(lang), load_lang("en")
    return lang, (lambda k: t.get(k, en.get(k, k)))
