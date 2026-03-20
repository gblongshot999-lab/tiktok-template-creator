"""Recipe / Meal Prep Guide Creator."""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import streamlit as st
from pdf_generator import generate_pdf
from template_db import save_template, get_templates

st.set_page_config(page_title="Recipe Book Creator", page_icon="🍽️", layout="wide")
st.title("Recipe / Meal Prep Guide Creator")
st.markdown("Design your recipe book or meal prep guide and export as PDF.")

# --- Load existing ---
st.sidebar.subheader("Load Saved Template")
saved = get_templates(category="Recipe")
load_config = None
if saved:
    options = {"(Start fresh)": None}
    options.update({t["name"]: t for t in saved})
    selected = st.sidebar.selectbox("Load a template:", list(options.keys()))
    if options[selected]:
        load_config = options[selected]["config"]
        st.sidebar.success(f"Loaded: {selected}")

# --- Configuration ---
st.subheader("Customize Your Recipe Book")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("**Branding**")
    title = st.text_input("Book Title", value=(load_config or {}).get("title", "My Meal Prep Guide"))
    subtitle = st.text_input("Subtitle", value=(load_config or {}).get("subtitle", "Easy Recipes for a Healthier You"))
    brand_name = st.text_input("Your Brand Name", value=(load_config or {}).get("brand_name", ""))
    brand_tagline = st.text_input("Brand Tagline", value=(load_config or {}).get("brand_tagline", ""))
    brand_website = st.text_input("Website / Social", value=(load_config or {}).get("brand_website", ""))

with col2:
    st.markdown("**Colors**")
    primary_color = st.color_picker("Primary Color", value=(load_config or {}).get("primary_color", "#2D3436"))
    accent_color = st.color_picker("Accent Color", value=(load_config or {}).get("accent_color", "#00B894"))

    st.markdown("**Content**")
    num_recipe_pages = st.slider("Number of Recipe Pages", 4, 30, (load_config or {}).get("num_recipe_pages", 8))

with col3:
    st.markdown("**Shopping List Categories**")
    default_grocery = (load_config or {}).get("grocery_categories", [
        "Produce (Fruits & Veggies)", "Proteins (Meat, Fish, Tofu)",
        "Dairy & Eggs", "Grains & Bread", "Pantry Staples",
        "Frozen Foods", "Snacks", "Beverages", "Other"
    ])
    grocery_text = st.text_area("One per line:", value="\n".join(default_grocery), height=200)
    grocery_categories = [x.strip() for x in grocery_text.strip().split("\n") if x.strip()]

config = {
    "title": title, "subtitle": subtitle, "brand_name": brand_name,
    "brand_tagline": brand_tagline, "brand_website": brand_website,
    "primary_color": primary_color, "accent_color": accent_color,
    "num_recipe_pages": num_recipe_pages, "grocery_categories": grocery_categories,
}

st.divider()

col1, col2, col3 = st.columns(3)

with col1:
    if st.button("Generate PDF", type="primary", use_container_width=True):
        with st.spinner("Generating your recipe book..."):
            pdf_data = generate_pdf("Recipe / Meal Prep Guide", config)
            st.session_state["recipe_pdf"] = pdf_data
            st.success("PDF generated!")

with col2:
    template_name = st.text_input("Template name to save as:", value=title)
    if st.button("Save Template", use_container_width=True):
        save_template(template_name, "Recipe", "Recipe / Meal Prep Guide", config)
        st.success(f"Saved as **{template_name}**!")
        st.rerun()

with col3:
    if "recipe_pdf" in st.session_state:
        st.download_button(
            "Download PDF",
            data=st.session_state["recipe_pdf"],
            file_name=f"{title.replace(' ', '_').lower()}.pdf",
            mime="application/pdf",
            use_container_width=True,
        )

if "recipe_pdf" in st.session_state:
    st.divider()
    st.subheader("Preview Summary")
    st.markdown(f"""
    **Your recipe book includes:**
    - Cover page with your branding
    - Weekly meal prep plan (7 days, all meals)
    - Shopping list ({len(grocery_categories)} categories, with checkboxes)
    - {num_recipe_pages} recipe pages with:
        - Prep/cook time, servings
        - Nutrition per serving (calories, protein, carbs, fat)
        - Ingredient checklist (8 items)
        - Step-by-step instructions (6 steps)
        - Notes section
    - Branded footer

    **Estimated pages:** {3 + num_recipe_pages}
    """)
