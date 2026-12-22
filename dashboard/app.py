"""LeadLine dashboard. Run:  streamlit run dashboard/app.py

This file only sets up the look and the page list; the pages live in dashboard/views/.
"""
import sys
from pathlib import Path

import streamlit as st

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
from common import ICON, apply_style, load_secrets  # noqa: E402

st.set_page_config(page_title="LeadLine · Credit Stress Radar", page_icon=ICON, layout="wide")
load_secrets()
apply_style()
st.logo(ICON, size="large")

pg = st.navigation([
    st.Page(str(HERE / "views" / "map.py"), title="Map", default=True),
    st.Page(str(HERE / "views" / "story.py"), title="Story"),
    st.Page(str(HERE / "views" / "replay.py"), title="Replay"),
    st.Page(str(HERE / "views" / "alerts.py"), title="Alerts"),
])
pg.run()
