"""My Templates — View, reload, duplicate, and manage saved templates."""

import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))

import streamlit as st
from template_db import get_templates, delete_template, save_template, get_template_by_id
from pdf_generator import generate_pdf

st.set_page_config(page_title="My Templates", page_icon="📁", layout="wide")
st.title("My Saved Templates")
st.markdown("View, duplicate, re-export, and manage all your saved templates.")

templates = get_templates()

if not templates:
    st.info("No saved templates yet. Create one from the sidebar menu!")
    st.stop()

# Filters
col1, col2 = st.columns(2)
cat_filter = col1.selectbox("Filter by category", ["All", "Fitness", "Budget", "Social Media", "Recipe"])
sort_by = col2.selectbox("Sort by", ["Newest first", "Oldest first", "Name A-Z"])

filtered = templates
if cat_filter != "All":
    filtered = [t for t in filtered if t["category"] == cat_filter]

if sort_by == "Oldest first":
    filtered = list(reversed(filtered))
elif sort_by == "Name A-Z":
    filtered = sorted(filtered, key=lambda t: t["name"].lower())

st.divider()

st.markdown(f"**{len(filtered)} template(s)**")

for t in filtered:
    with st.container(border=True):
        col1, col2, col3, col4, col5 = st.columns([3, 2, 1.5, 1.5, 1])

        col1.markdown(f"**{t['name']}**")
        col1.caption(f"Category: {t['category']} | Type: {t['template_type']}")

        col2.caption(f"Created: {t['created_at'][:10]}")
        col2.caption(f"Updated: {t['updated_at'][:10]}")

        # Quick re-export
        if col3.button("Re-export PDF", key=f"export_{t['id']}"):
            with st.spinner("Generating..."):
                pdf_data = generate_pdf(t["template_type"], t["config"])
                st.session_state[f"reexport_{t['id']}"] = pdf_data

        if f"reexport_{t['id']}" in st.session_state:
            col3.download_button(
                "Download",
                data=st.session_state[f"reexport_{t['id']}"],
                file_name=f"{t['name'].replace(' ', '_').lower()}.pdf",
                mime="application/pdf",
                key=f"dl_{t['id']}",
            )

        # Duplicate
        if col4.button("Duplicate", key=f"dup_{t['id']}"):
            save_template(
                f"{t['name']} (Copy)",
                t["category"],
                t["template_type"],
                t["config"],
            )
            st.success(f"Duplicated as **{t['name']} (Copy)**")
            st.rerun()

        # Delete
        if col5.button("🗑️", key=f"del_{t['id']}"):
            delete_template(t["id"])
            st.rerun()

        # Show config details
        with st.expander("Template Settings"):
            config = t["config"]
            for key, value in config.items():
                if isinstance(value, list):
                    st.caption(f"**{key}:** {', '.join(str(v) for v in value)}")
                else:
                    st.caption(f"**{key}:** {value}")
