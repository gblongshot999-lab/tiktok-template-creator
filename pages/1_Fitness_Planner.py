"""Fitness Planner Template Creator."""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import streamlit as st
from pdf_generator import generate_pdf
from template_db import save_template, get_templates, get_template_by_id, update_template

st.set_page_config(page_title="Fitness Planner Creator", page_icon="💪", layout="wide")
st.title("Fitness Planner Creator")
st.markdown("Design your fitness planner, preview the settings, and export as PDF.")

# --- Load existing template ---
st.sidebar.subheader("Load Saved Template")
saved = get_templates(category="Fitness")
load_config = None
if saved:
    options = {"(Start fresh)": None}
    options.update({t["name"]: t for t in saved})
    selected = st.sidebar.selectbox("Load a template:", list(options.keys()))
    if options[selected]:
        load_config = options[selected]["config"]
        st.sidebar.success(f"Loaded: {selected}")
else:
    st.sidebar.info("No saved fitness templates yet.")

# --- Configuration ---
st.subheader("Customize Your Planner")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("**Branding**")
    title = st.text_input("Planner Title", value=(load_config or {}).get("title", "My Fitness Planner"))
    subtitle = st.text_input("Subtitle", value=(load_config or {}).get("subtitle", "Track Your Workouts, Meals & Progress"))
    brand_name = st.text_input("Your Brand Name", value=(load_config or {}).get("brand_name", ""))
    brand_tagline = st.text_input("Brand Tagline", value=(load_config or {}).get("brand_tagline", ""))
    brand_website = st.text_input("Website / Social", value=(load_config or {}).get("brand_website", ""))

with col2:
    st.markdown("**Colors**")
    primary_color = st.color_picker("Primary Color", value=(load_config or {}).get("primary_color", "#1A1A2E"))
    accent_color = st.color_picker("Accent Color", value=(load_config or {}).get("accent_color", "#E94560"))

    st.markdown("**Pages**")
    num_log_pages = st.slider("Workout Log Pages", 1, 12, (load_config or {}).get("num_log_pages", 4))
    include_meal_plan = st.checkbox("Include Meal Plan Page", value=(load_config or {}).get("include_meal_plan", True))
    include_progress = st.checkbox("Include Progress Tracker", value=(load_config or {}).get("include_progress", True))

with col3:
    st.markdown("**Meal Plan Settings**")
    calorie_target = st.text_input("Daily Calorie Target", value=(load_config or {}).get("calorie_target", "2,000"))
    protein_target = st.text_input("Daily Protein Target (g)", value=(load_config or {}).get("protein_target", "150"))

    st.markdown("**Workout Days**")
    all_days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    default_days = (load_config or {}).get("workout_days", all_days)
    workout_days = st.multiselect("Select workout days", all_days, default=default_days)

# Build config
config = {
    "title": title,
    "subtitle": subtitle,
    "brand_name": brand_name,
    "brand_tagline": brand_tagline,
    "brand_website": brand_website,
    "primary_color": primary_color,
    "accent_color": accent_color,
    "num_log_pages": num_log_pages,
    "include_meal_plan": include_meal_plan,
    "include_progress": include_progress,
    "calorie_target": calorie_target,
    "protein_target": protein_target,
    "workout_days": workout_days,
}

st.divider()

# --- Preview & Actions ---
col1, col2, col3 = st.columns(3)

with col1:
    if st.button("Generate PDF", type="primary", use_container_width=True):
        with st.spinner("Generating your fitness planner..."):
            pdf_data = generate_pdf("Fitness Planner", config)
            st.session_state["fitness_pdf"] = pdf_data
            st.success("PDF generated!")

with col2:
    template_name = st.text_input("Template name to save as:", value=title)
    if st.button("Save Template", use_container_width=True):
        save_template(template_name, "Fitness", "Fitness Planner", config)
        st.success(f"Saved as **{template_name}**!")
        st.rerun()

with col3:
    if "fitness_pdf" in st.session_state:
        st.download_button(
            "Download PDF",
            data=st.session_state["fitness_pdf"],
            file_name=f"{title.replace(' ', '_').lower()}.pdf",
            mime="application/pdf",
            use_container_width=True,
        )

# Preview info
if "fitness_pdf" in st.session_state:
    st.divider()
    st.subheader("Preview Summary")
    st.markdown(f"""
    **Your planner includes:**
    - Cover page with your branding
    - Goals page (6 goal slots)
    - Weekly workout plan ({len(workout_days)} days)
    - {num_log_pages} workout log pages (8 exercises each)
    {"- Daily meal plan with nutrition tracking" if include_meal_plan else ""}
    {"- 12-week progress tracker" if include_progress else ""}
    - Branded footer with your name/website

    **Estimated pages:** {3 + num_log_pages + (1 if include_meal_plan else 0) + (1 if include_progress else 0)}
    """)
