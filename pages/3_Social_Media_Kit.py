"""Social Media Kit Template Creator."""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import streamlit as st
from pdf_generator import generate_pdf
from template_db import save_template, get_templates

st.set_page_config(page_title="Social Media Kit Creator", page_icon="📱", layout="wide")
st.title("Social Media Kit Creator")
st.markdown("Design your social media content planner and export as PDF.")

# --- Load existing ---
st.sidebar.subheader("Load Saved Template")
saved = get_templates(category="Social Media")
load_config = None
if saved:
    options = {"(Start fresh)": None}
    options.update({t["name"]: t for t in saved})
    selected = st.sidebar.selectbox("Load a template:", list(options.keys()))
    if options[selected]:
        load_config = options[selected]["config"]
        st.sidebar.success(f"Loaded: {selected}")

# --- Configuration ---
st.subheader("Customize Your Social Media Kit")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("**Branding**")
    title = st.text_input("Kit Title", value=(load_config or {}).get("title", "Social Media Content Planner"))
    subtitle = st.text_input("Subtitle", value=(load_config or {}).get("subtitle", "Plan, Post, and Grow Your Following"))
    brand_name = st.text_input("Your Brand Name", value=(load_config or {}).get("brand_name", ""))
    brand_tagline = st.text_input("Brand Tagline", value=(load_config or {}).get("brand_tagline", ""))
    brand_website = st.text_input("Website / Social", value=(load_config or {}).get("brand_website", ""))

with col2:
    st.markdown("**Colors**")
    primary_color = st.color_picker("Primary Color", value=(load_config or {}).get("primary_color", "#2D3436"))
    accent_color = st.color_picker("Accent Color", value=(load_config or {}).get("accent_color", "#6C5CE7"))

    st.markdown("**Platforms to Track**")
    default_platforms = (load_config or {}).get("platforms", ["TikTok", "Instagram", "YouTube", "Pinterest"])
    all_platforms = ["TikTok", "Instagram", "YouTube", "Pinterest", "Twitter/X", "Facebook", "LinkedIn"]
    platforms = st.multiselect("Select platforms:", all_platforms, default=default_platforms)

with col3:
    st.markdown("**Hashtag Niche Groups**")
    default_niches = (load_config or {}).get("hashtag_niches",
        ["Health & Fitness", "Beauty", "Fashion", "Digital Products"])
    niche_text = st.text_area("One niche per line:", value="\n".join(default_niches), height=120)
    hashtag_niches = [x.strip() for x in niche_text.strip().split("\n") if x.strip()]

config = {
    "title": title, "subtitle": subtitle, "brand_name": brand_name,
    "brand_tagline": brand_tagline, "brand_website": brand_website,
    "primary_color": primary_color, "accent_color": accent_color,
    "platforms": platforms, "hashtag_niches": hashtag_niches,
}

st.divider()

col1, col2, col3 = st.columns(3)

with col1:
    if st.button("Generate PDF", type="primary", use_container_width=True):
        with st.spinner("Generating your social media kit..."):
            pdf_data = generate_pdf("Social Media Kit", config)
            st.session_state["social_pdf"] = pdf_data
            st.success("PDF generated!")

with col2:
    template_name = st.text_input("Template name to save as:", value=title)
    if st.button("Save Template", use_container_width=True):
        save_template(template_name, "Social Media", "Social Media Kit", config)
        st.success(f"Saved as **{template_name}**!")
        st.rerun()

with col3:
    if "social_pdf" in st.session_state:
        st.download_button(
            "Download PDF",
            data=st.session_state["social_pdf"],
            file_name=f"{title.replace(' ', '_').lower()}.pdf",
            mime="application/pdf",
            use_container_width=True,
        )

if "social_pdf" in st.session_state:
    st.divider()
    st.subheader("Preview Summary")
    st.markdown(f"""
    **Your social media kit includes:**
    - Cover page with your branding
    - Weekly content calendar (7 days)
    - Content ideas bank (15 slots)
    - Hashtag sets for {len(hashtag_niches)} niches
    - Post performance tracker (12 posts)
    - 3 bio template slots
    - Monthly analytics summary ({len(platforms)} platforms)
    - Branded footer

    **Estimated pages:** 7
    """)
