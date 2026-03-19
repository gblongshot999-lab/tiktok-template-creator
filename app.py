"""Digital Product Template Creator — Main App."""

import streamlit as st
from template_db import get_templates

st.set_page_config(page_title="Template Creator", page_icon="📝", layout="wide")

# Mobile-friendly responsive CSS
st.markdown("""
<style>
    @media (max-width: 768px) {
        .stMainBlockContainer { padding-left: 1rem !important; padding-right: 1rem !important; }
        [data-testid="stHorizontalBlock"] { flex-wrap: wrap !important; }
        [data-testid="stHorizontalBlock"] > div { width: 100% !important; flex: 1 1 100% !important; min-width: 100% !important; }
        [data-testid="stMetric"] { padding: 0.5rem !important; }
        .stTabs [data-baseweb="tab-list"] { flex-wrap: wrap !important; gap: 0.25rem !important; }
        h1 { font-size: 1.5rem !important; }
        h2 { font-size: 1.25rem !important; }
        h3 { font-size: 1.1rem !important; }
        .stButton > button { min-height: 48px !important; font-size: 1rem !important; }
        .stTextInput > div > div > input,
        .stNumberInput > div > div > input,
        .stSelectbox > div > div { min-height: 44px !important; font-size: 1rem !important; }
        .stTextArea > div > div > textarea { font-size: 1rem !important; }
        [data-testid="stTable"], .stDataFrame { overflow-x: auto !important; }
        [data-testid="stSidebar"] { min-width: 250px !important; max-width: 250px !important; }
    }
</style>
""", unsafe_allow_html=True)

st.title("Digital Product Template Creator")
st.markdown("Create, customize, and export professional PDF templates to sell on TikTok, Etsy, and Payhip.")

st.divider()

# Quick stats
templates = get_templates()
col1, col2, col3, col4 = st.columns(4)
col1.metric("Saved Templates", len(templates))
col2.metric("Fitness Planners", len([t for t in templates if t["category"] == "Fitness"]))
col3.metric("Budget Templates", len([t for t in templates if t["category"] == "Budget"]))
col4.metric("Social Media Kits", len([t for t in templates if t["category"] == "Social Media"]))

st.divider()

# Template types
st.subheader("Create a New Template")

col1, col2 = st.columns(2)
with col1:
    with st.container(border=True):
        st.markdown("### 💪 Fitness Planner")
        st.caption("Workout logs, meal plans, progress trackers, goal sheets")
        st.caption("Best seller on Etsy & TikTok — $8-15 price point")
        st.page_link("pages/1_Fitness_Planner.py", label="Create Fitness Planner →", icon="💪")

    with st.container(border=True):
        st.markdown("### 💰 Budget Template")
        st.caption("Income/expense trackers, savings goals, debt payoff, daily logs")
        st.caption("Huge on #MoneyTok — $5-12 price point")
        st.page_link("pages/2_Budget_Template.py", label="Create Budget Template →", icon="💰")

with col2:
    with st.container(border=True):
        st.markdown("### 📱 Social Media Kit")
        st.caption("Content calendars, hashtag sets, analytics trackers, bio templates")
        st.caption("Perfect for creator audiences — $10-20 price point")
        st.page_link("pages/3_Social_Media_Kit.py", label="Create Social Media Kit →", icon="📱")

    with st.container(border=True):
        st.markdown("### 🍽️ Recipe / Meal Prep Guide")
        st.caption("Meal plans, shopping lists, recipe cards, nutrition tracking")
        st.caption("Cross-sell with fitness niche — $8-15 price point")
        st.page_link("pages/4_Recipe_Book.py", label="Create Recipe Book →", icon="🍽️")

st.divider()

# Saved templates
st.subheader("Your Saved Templates")
if templates:
    for t in templates:
        with st.container(border=True):
            col1, col2, col3 = st.columns([3, 2, 2])
            col1.markdown(f"**{t['name']}**")
            col2.caption(f"{t['category']} | {t['template_type']}")
            col3.caption(f"Last updated: {t['updated_at'][:10]}")
else:
    st.info("No saved templates yet. Create your first one above!")

st.divider()

with st.expander("How to sell your templates"):
    st.markdown("""
    ### After creating your PDF:

    **1. Upload to Payhip (free)**
    - Go to payhip.com → Add Product → Upload your PDF
    - Set price ($5-15 for planners, $10-20 for kits)
    - Share the link on TikTok

    **2. List on Etsy**
    - Go to etsy.com/sell → Add Listing → Digital Download
    - Upload your PDF, write a description with keywords
    - Etsy SEO tip: use terms like "printable planner", "digital download", "fitness tracker PDF"

    **3. Create TikTok content**
    - Screen-record yourself flipping through the PDF
    - Show how to fill it in
    - Hook: "The planner that keeps me consistent"
    - Link to your Payhip/Etsy in bio

    ### Pro tips:
    - Create **multiple versions** (different colors, themes) from the same template
    - Bundle 2-3 templates together for a higher price point
    - Offer a **free sample page** as a lead magnet to build your email list
    - Update templates seasonally (New Year goals, summer body, back to school)
    """)
