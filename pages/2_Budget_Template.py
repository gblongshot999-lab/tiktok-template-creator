"""Budget Template Creator."""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import streamlit as st
from pdf_generator import generate_pdf
from template_db import save_template, get_templates

st.set_page_config(page_title="Budget Template Creator", page_icon="💰", layout="wide")
st.title("Budget Template Creator")
st.markdown("Design your budget tracker and export as PDF.")

# --- Load existing ---
st.sidebar.subheader("Load Saved Template")
saved = get_templates(category="Budget")
load_config = None
if saved:
    options = {"(Start fresh)": None}
    options.update({t["name"]: t for t in saved})
    selected = st.sidebar.selectbox("Load a template:", list(options.keys()))
    if options[selected]:
        load_config = options[selected]["config"]
        st.sidebar.success(f"Loaded: {selected}")

# --- Configuration ---
st.subheader("Customize Your Budget Template")

col1, col2, col3 = st.columns(3)

with col1:
    st.markdown("**Branding**")
    title = st.text_input("Template Title", value=(load_config or {}).get("title", "My Budget Planner"))
    subtitle = st.text_input("Subtitle", value=(load_config or {}).get("subtitle", "Take Control of Your Finances"))
    brand_name = st.text_input("Your Brand Name", value=(load_config or {}).get("brand_name", ""))
    brand_tagline = st.text_input("Brand Tagline", value=(load_config or {}).get("brand_tagline", ""))
    brand_website = st.text_input("Website / Social", value=(load_config or {}).get("brand_website", ""))

with col2:
    st.markdown("**Colors**")
    primary_color = st.color_picker("Primary Color", value=(load_config or {}).get("primary_color", "#0D1B2A"))
    accent_color = st.color_picker("Accent Color", value=(load_config or {}).get("accent_color", "#2EC4B6"))

    st.markdown("**Pages**")
    include_debt_tracker = st.checkbox("Include Debt Payoff Tracker", value=(load_config or {}).get("include_debt_tracker", True))
    num_daily_pages = st.slider("Daily Expense Log Pages", 1, 12, (load_config or {}).get("num_daily_pages", 4))

with col3:
    st.markdown("**Income Categories**")
    default_income = (load_config or {}).get("income_categories",
        ["Primary Job", "Side Hustle", "TikTok Shop", "Affiliate Income", "Digital Products", "Freelance", "Other"])
    income_text = st.text_area("One per line:", value="\n".join(default_income), height=120)
    income_categories = [x.strip() for x in income_text.strip().split("\n") if x.strip()]

    st.markdown("**Expense Categories**")
    default_expenses = (load_config or {}).get("expense_categories",
        ["Rent / Mortgage", "Utilities", "Groceries", "Transportation", "Insurance", "Phone / Internet",
         "Subscriptions", "Dining Out", "Shopping", "Entertainment", "Business Expenses",
         "Inventory / Products", "Advertising", "Health / Fitness", "Personal Care", "Other"])
    expense_text = st.text_area("One per line:", value="\n".join(default_expenses), height=180)
    expense_categories = [x.strip() for x in expense_text.strip().split("\n") if x.strip()]

config = {
    "title": title, "subtitle": subtitle, "brand_name": brand_name,
    "brand_tagline": brand_tagline, "brand_website": brand_website,
    "primary_color": primary_color, "accent_color": accent_color,
    "include_debt_tracker": include_debt_tracker, "num_daily_pages": num_daily_pages,
    "income_categories": income_categories, "expense_categories": expense_categories,
}

st.divider()

col1, col2, col3 = st.columns(3)

with col1:
    if st.button("Generate PDF", type="primary", use_container_width=True):
        with st.spinner("Generating your budget template..."):
            pdf_data = generate_pdf("Budget Template", config)
            st.session_state["budget_pdf"] = pdf_data
            st.success("PDF generated!")

with col2:
    template_name = st.text_input("Template name to save as:", value=title)
    if st.button("Save Template", use_container_width=True):
        save_template(template_name, "Budget", "Budget Template", config)
        st.success(f"Saved as **{template_name}**!")
        st.rerun()

with col3:
    if "budget_pdf" in st.session_state:
        st.download_button(
            "Download PDF",
            data=st.session_state["budget_pdf"],
            file_name=f"{title.replace(' ', '_').lower()}.pdf",
            mime="application/pdf",
            use_container_width=True,
        )

if "budget_pdf" in st.session_state:
    st.divider()
    st.subheader("Preview Summary")
    st.markdown(f"""
    **Your budget template includes:**
    - Cover page with your branding
    - Monthly budget overview
    - Income tracker ({len(income_categories)} categories)
    - Expense tracker ({len(expense_categories)} categories)
    - Savings goals page (5 goal slots)
    {"- Debt payoff tracker" if include_debt_tracker else ""}
    - {num_daily_pages} daily expense log pages
    - Branded footer

    **Estimated pages:** {4 + num_daily_pages + (1 if include_debt_tracker else 0)}
    """)
