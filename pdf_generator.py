"""PDF generator for all template types using ReportLab."""

import os
import io
from reportlab.lib.pagesizes import letter, A4
from reportlab.lib.units import inch
from reportlab.lib.colors import HexColor, white, black
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle,
    PageBreak, Frame, PageTemplate
)
from reportlab.lib.enums import TA_CENTER, TA_LEFT, TA_RIGHT

EXPORTS_DIR = os.path.join(os.path.dirname(__file__), "exports")
os.makedirs(EXPORTS_DIR, exist_ok=True)


def hex_to_color(hex_str):
    return HexColor(hex_str)


def build_styles(config):
    """Build paragraph styles from config."""
    primary = hex_to_color(config.get("primary_color", "#000000"))
    accent = hex_to_color(config.get("accent_color", "#4A90D9"))
    font_name = "Helvetica"

    styles = getSampleStyleSheet()

    styles.add(ParagraphStyle(
        name="CoverTitle",
        fontName=f"{font_name}-Bold",
        fontSize=36,
        textColor=primary,
        alignment=TA_CENTER,
        spaceAfter=20,
    ))
    styles.add(ParagraphStyle(
        name="CoverSubtitle",
        fontName=font_name,
        fontSize=16,
        textColor=accent,
        alignment=TA_CENTER,
        spaceAfter=40,
    ))
    styles.add(ParagraphStyle(
        name="SectionTitle",
        fontName=f"{font_name}-Bold",
        fontSize=20,
        textColor=primary,
        spaceAfter=12,
        spaceBefore=20,
    ))
    styles.add(ParagraphStyle(
        name="SubHeading",
        fontName=f"{font_name}-Bold",
        fontSize=14,
        textColor=accent,
        spaceAfter=8,
        spaceBefore=12,
    ))
    styles.add(ParagraphStyle(
        name="BodyText2",
        fontName=font_name,
        fontSize=11,
        textColor=black,
        spaceAfter=6,
    ))
    styles.add(ParagraphStyle(
        name="SmallText",
        fontName=font_name,
        fontSize=9,
        textColor=HexColor("#666666"),
        spaceAfter=4,
    ))
    styles.add(ParagraphStyle(
        name="FooterText",
        fontName=font_name,
        fontSize=8,
        textColor=HexColor("#999999"),
        alignment=TA_CENTER,
    ))
    return styles


def make_cover_page(config, styles):
    """Generate cover page elements."""
    elements = []
    elements.append(Spacer(1, 2 * inch))
    elements.append(Paragraph(config.get("title", "My Template"), styles["CoverTitle"]))
    elements.append(Paragraph(config.get("subtitle", ""), styles["CoverSubtitle"]))

    if config.get("brand_name"):
        elements.append(Spacer(1, 1 * inch))
        elements.append(Paragraph(f"by {config['brand_name']}", styles["SubHeading"]))

    if config.get("brand_tagline"):
        elements.append(Paragraph(config["brand_tagline"], styles["SmallText"]))

    elements.append(PageBreak())
    return elements


def make_table(headers, rows, config, col_widths=None):
    """Create a styled table."""
    primary = hex_to_color(config.get("primary_color", "#000000"))
    accent = hex_to_color(config.get("accent_color", "#4A90D9"))

    data = [headers] + rows
    if col_widths is None:
        col_widths = [None] * len(headers)

    table = Table(data, colWidths=col_widths, repeatRows=1)
    table.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), accent),
        ("TEXTCOLOR", (0, 0), (-1, 0), white),
        ("FONTNAME", (0, 0), (-1, 0), "Helvetica-Bold"),
        ("FONTSIZE", (0, 0), (-1, 0), 11),
        ("FONTNAME", (0, 1), (-1, -1), "Helvetica"),
        ("FONTSIZE", (0, 1), (-1, -1), 10),
        ("ALIGN", (0, 0), (-1, -1), "CENTER"),
        ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
        ("GRID", (0, 0), (-1, -1), 0.5, HexColor("#CCCCCC")),
        ("ROWBACKGROUNDS", (0, 1), (-1, -1), [white, HexColor("#F5F5F5")]),
        ("TOPPADDING", (0, 0), (-1, -1), 8),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 8),
        ("LEFTPADDING", (0, 0), (-1, -1), 8),
        ("RIGHTPADDING", (0, 0), (-1, -1), 8),
    ]))
    return table


def make_checkbox_list(items, styles):
    """Create a checklist with empty checkboxes."""
    elements = []
    for item in items:
        elements.append(Paragraph(f"☐  {item}", styles["BodyText2"]))
    return elements


# ============================================================
# FITNESS PLANNER GENERATOR
# ============================================================

def generate_fitness_planner(config):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter,
                           topMargin=0.75*inch, bottomMargin=0.75*inch,
                           leftMargin=0.75*inch, rightMargin=0.75*inch)
    styles = build_styles(config)
    elements = []

    # Cover page
    elements.extend(make_cover_page(config, styles))

    # Goals page
    elements.append(Paragraph("My Fitness Goals", styles["SectionTitle"]))
    elements.append(Spacer(1, 10))
    goal_rows = [["", "", ""] for _ in range(6)]
    elements.append(make_table(
        ["Goal", "Target Date", "Status"],
        goal_rows, config,
        col_widths=[3.5*inch, 1.5*inch, 1.5*inch]
    ))
    elements.append(PageBreak())

    # Weekly workout plan
    days = config.get("workout_days", ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"])
    elements.append(Paragraph("Weekly Workout Plan", styles["SectionTitle"]))
    elements.append(Spacer(1, 10))
    workout_rows = [[day, "", "", ""] for day in days]
    elements.append(make_table(
        ["Day", "Workout Type", "Duration", "Notes"],
        workout_rows, config,
        col_widths=[1.3*inch, 2.2*inch, 1.2*inch, 2*inch]
    ))
    elements.append(PageBreak())

    # Exercise log (repeatable pages)
    num_log_pages = config.get("num_log_pages", 4)
    for i in range(num_log_pages):
        elements.append(Paragraph(f"Workout Log — Day ___", styles["SectionTitle"]))
        elements.append(Paragraph("Date: ____________    Mood: ____________    Energy Level: __ /10", styles["BodyText2"]))
        elements.append(Spacer(1, 10))
        exercise_rows = [["", "", "", "", ""] for _ in range(8)]
        elements.append(make_table(
            ["Exercise", "Sets", "Reps", "Weight", "Notes"],
            exercise_rows, config,
            col_widths=[2*inch, 1*inch, 1*inch, 1*inch, 1.7*inch]
        ))
        elements.append(Spacer(1, 15))
        elements.append(Paragraph("Post-Workout Notes:", styles["SubHeading"]))
        elements.append(Paragraph("_" * 80, styles["BodyText2"]))
        elements.append(Paragraph("_" * 80, styles["BodyText2"]))
        elements.append(Paragraph("_" * 80, styles["BodyText2"]))
        if i < num_log_pages - 1:
            elements.append(PageBreak())

    # Meal plan page
    if config.get("include_meal_plan", True):
        elements.append(PageBreak())
        elements.append(Paragraph("Daily Meal Plan", styles["SectionTitle"]))
        elements.append(Spacer(1, 10))
        meal_rows = [
            ["Breakfast", "", "", ""],
            ["Snack", "", "", ""],
            ["Lunch", "", "", ""],
            ["Snack", "", "", ""],
            ["Dinner", "", "", ""],
        ]
        elements.append(make_table(
            ["Meal", "Food / Recipe", "Calories", "Protein (g)"],
            meal_rows, config,
            col_widths=[1.3*inch, 3*inch, 1.2*inch, 1.2*inch]
        ))
        elements.append(Spacer(1, 15))
        elements.append(Paragraph("Water Intake:  ☐ ☐ ☐ ☐ ☐ ☐ ☐ ☐  (8 glasses)", styles["BodyText2"]))
        elements.append(Paragraph(f"Daily Calorie Target: {config.get('calorie_target', '______')}", styles["BodyText2"]))
        elements.append(Paragraph(f"Daily Protein Target: {config.get('protein_target', '______')}g", styles["BodyText2"]))

    # Progress tracker
    if config.get("include_progress", True):
        elements.append(PageBreak())
        elements.append(Paragraph("Progress Tracker", styles["SectionTitle"]))
        elements.append(Spacer(1, 10))
        progress_rows = [["", "", "", "", ""] for _ in range(12)]
        elements.append(make_table(
            ["Week", "Weight", "Body Fat %", "Measurement", "Notes"],
            progress_rows, config,
            col_widths=[1*inch, 1.3*inch, 1.3*inch, 1.7*inch, 1.4*inch]
        ))

    # Footer branding
    if config.get("brand_name"):
        elements.append(Spacer(1, 30))
        elements.append(Paragraph(f"© {config['brand_name']} — {config.get('brand_website', '')}", styles["FooterText"]))

    doc.build(elements)
    return buffer.getvalue()


# ============================================================
# BUDGET SPREADSHEET GENERATOR
# ============================================================

def generate_budget_template(config):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter,
                           topMargin=0.75*inch, bottomMargin=0.75*inch,
                           leftMargin=0.75*inch, rightMargin=0.75*inch)
    styles = build_styles(config)
    elements = []

    # Cover
    elements.extend(make_cover_page(config, styles))

    # Monthly overview
    elements.append(Paragraph("Monthly Budget Overview", styles["SectionTitle"]))
    elements.append(Paragraph("Month: ____________    Year: ____________", styles["BodyText2"]))
    elements.append(Spacer(1, 10))
    overview_rows = [
        ["Total Income", "$", ""],
        ["Total Expenses", "$", ""],
        ["Total Savings", "$", ""],
        ["Net (Income - Expenses)", "$", ""],
    ]
    elements.append(make_table(
        ["Category", "Amount", "Notes"],
        overview_rows, config,
        col_widths=[2.5*inch, 2*inch, 2.2*inch]
    ))
    elements.append(PageBreak())

    # Income tracker
    elements.append(Paragraph("Income Tracker", styles["SectionTitle"]))
    elements.append(Spacer(1, 10))
    income_categories = config.get("income_categories", [
        "Primary Job", "Side Hustle", "TikTok Shop", "Affiliate Income",
        "Digital Products", "Freelance", "Other"
    ])
    income_rows = [[cat, "$", "$", ""] for cat in income_categories]
    elements.append(make_table(
        ["Income Source", "Expected", "Actual", "Notes"],
        income_rows, config,
        col_widths=[2*inch, 1.5*inch, 1.5*inch, 1.7*inch]
    ))
    elements.append(PageBreak())

    # Expense tracker
    elements.append(Paragraph("Expense Tracker", styles["SectionTitle"]))
    elements.append(Spacer(1, 10))
    expense_categories = config.get("expense_categories", [
        "Rent / Mortgage", "Utilities", "Groceries", "Transportation",
        "Insurance", "Phone / Internet", "Subscriptions",
        "Dining Out", "Shopping", "Entertainment",
        "Business Expenses", "Inventory / Products", "Advertising",
        "Health / Fitness", "Personal Care", "Other"
    ])
    expense_rows = [[cat, "$", "$", ""] for cat in expense_categories]
    elements.append(make_table(
        ["Expense", "Budgeted", "Actual", "Difference"],
        expense_rows, config,
        col_widths=[2*inch, 1.5*inch, 1.5*inch, 1.7*inch]
    ))
    elements.append(PageBreak())

    # Savings goals
    elements.append(Paragraph("Savings Goals", styles["SectionTitle"]))
    elements.append(Spacer(1, 10))
    savings_rows = [["", "$", "$", "", ""] for _ in range(5)]
    elements.append(make_table(
        ["Goal", "Target $", "Saved $", "Deadline", "Progress"],
        savings_rows, config,
        col_widths=[1.8*inch, 1.2*inch, 1.2*inch, 1.2*inch, 1.3*inch]
    ))

    # Debt payoff
    if config.get("include_debt_tracker", True):
        elements.append(PageBreak())
        elements.append(Paragraph("Debt Payoff Tracker", styles["SectionTitle"]))
        elements.append(Spacer(1, 10))
        debt_rows = [["", "$", "", "$", ""] for _ in range(5)]
        elements.append(make_table(
            ["Debt Name", "Balance", "APR %", "Min Payment", "Target Payoff"],
            debt_rows, config,
            col_widths=[1.8*inch, 1.2*inch, 1*inch, 1.3*inch, 1.4*inch]
        ))

    # Daily expense log
    num_daily_pages = config.get("num_daily_pages", 4)
    for i in range(num_daily_pages):
        elements.append(PageBreak())
        elements.append(Paragraph("Daily Expense Log", styles["SectionTitle"]))
        elements.append(Paragraph("Date: ____________", styles["BodyText2"]))
        elements.append(Spacer(1, 10))
        daily_rows = [["", "", "$", ""] for _ in range(12)]
        elements.append(make_table(
            ["Item", "Category", "Amount", "Payment Method"],
            daily_rows, config,
            col_widths=[2.5*inch, 1.5*inch, 1.2*inch, 1.5*inch]
        ))

    if config.get("brand_name"):
        elements.append(Spacer(1, 30))
        elements.append(Paragraph(f"© {config['brand_name']} — {config.get('brand_website', '')}", styles["FooterText"]))

    doc.build(elements)
    return buffer.getvalue()


# ============================================================
# SOCIAL MEDIA KIT GENERATOR
# ============================================================

def generate_social_media_kit(config):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter,
                           topMargin=0.75*inch, bottomMargin=0.75*inch,
                           leftMargin=0.75*inch, rightMargin=0.75*inch)
    styles = build_styles(config)
    elements = []

    # Cover
    elements.extend(make_cover_page(config, styles))

    # Content calendar
    elements.append(Paragraph("Weekly Content Calendar", styles["SectionTitle"]))
    elements.append(Paragraph("Week of: ____________", styles["BodyText2"]))
    elements.append(Spacer(1, 10))
    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    cal_rows = [[day, "", "", "", ""] for day in days]
    elements.append(make_table(
        ["Day", "Platform", "Content Type", "Topic / Hook", "Hashtags"],
        cal_rows, config,
        col_widths=[1.1*inch, 1*inch, 1.2*inch, 2*inch, 1.4*inch]
    ))
    elements.append(PageBreak())

    # Content ideas bank
    elements.append(Paragraph("Content Ideas Bank", styles["SectionTitle"]))
    elements.append(Paragraph("Brainstorm and save your best content ideas here.", styles["SmallText"]))
    elements.append(Spacer(1, 10))
    ideas_rows = [["", "", "", ""] for _ in range(15)]
    elements.append(make_table(
        ["Idea / Hook", "Format", "Product to Feature", "Priority"],
        ideas_rows, config,
        col_widths=[2.5*inch, 1.3*inch, 1.8*inch, 1.1*inch]
    ))
    elements.append(PageBreak())

    # Hashtag sets
    elements.append(Paragraph("Hashtag Sets", styles["SectionTitle"]))
    elements.append(Paragraph("Save your go-to hashtag groups here for quick copy-paste.", styles["SmallText"]))
    elements.append(Spacer(1, 10))
    niche_names = config.get("hashtag_niches", ["Niche 1", "Niche 2", "Niche 3", "Niche 4"])
    for niche in niche_names:
        elements.append(Paragraph(f"{niche}:", styles["SubHeading"]))
        elements.append(Paragraph("_" * 90, styles["BodyText2"]))
        elements.append(Paragraph("_" * 90, styles["BodyText2"]))
        elements.append(Spacer(1, 8))
    elements.append(PageBreak())

    # Post performance tracker
    elements.append(Paragraph("Post Performance Tracker", styles["SectionTitle"]))
    elements.append(Spacer(1, 10))
    perf_rows = [["", "", "", "", "", ""] for _ in range(12)]
    elements.append(make_table(
        ["Date", "Platform", "Content", "Views", "Likes", "Sales"],
        perf_rows, config,
        col_widths=[1*inch, 1*inch, 2*inch, 1*inch, 0.9*inch, 0.8*inch]
    ))
    elements.append(PageBreak())

    # Bio templates
    elements.append(Paragraph("Bio Templates", styles["SectionTitle"]))
    elements.append(Paragraph("Write multiple bio options and test which converts best.", styles["SmallText"]))
    elements.append(Spacer(1, 10))
    for i in range(1, 4):
        elements.append(Paragraph(f"Bio Option {i}:", styles["SubHeading"]))
        elements.append(Paragraph("_" * 90, styles["BodyText2"]))
        elements.append(Paragraph("_" * 90, styles["BodyText2"]))
        elements.append(Paragraph("_" * 90, styles["BodyText2"]))
        elements.append(Spacer(1, 10))

    # Monthly analytics
    elements.append(PageBreak())
    elements.append(Paragraph("Monthly Analytics Summary", styles["SectionTitle"]))
    elements.append(Paragraph("Month: ____________", styles["BodyText2"]))
    elements.append(Spacer(1, 10))
    platforms = config.get("platforms", ["TikTok", "Instagram", "YouTube", "Pinterest"])
    analytics_rows = [[p, "", "", "", "", ""] for p in platforms]
    elements.append(make_table(
        ["Platform", "Followers", "Views", "Engagement %", "Link Clicks", "Revenue"],
        analytics_rows, config,
        col_widths=[1.2*inch, 1*inch, 1*inch, 1.2*inch, 1.1*inch, 1.2*inch]
    ))

    if config.get("brand_name"):
        elements.append(Spacer(1, 30))
        elements.append(Paragraph(f"© {config['brand_name']} — {config.get('brand_website', '')}", styles["FooterText"]))

    doc.build(elements)
    return buffer.getvalue()


# ============================================================
# RECIPE / MEAL PREP GUIDE GENERATOR
# ============================================================

def generate_recipe_book(config):
    buffer = io.BytesIO()
    doc = SimpleDocTemplate(buffer, pagesize=letter,
                           topMargin=0.75*inch, bottomMargin=0.75*inch,
                           leftMargin=0.75*inch, rightMargin=0.75*inch)
    styles = build_styles(config)
    elements = []

    # Cover
    elements.extend(make_cover_page(config, styles))

    # Meal prep overview
    elements.append(Paragraph("Weekly Meal Prep Plan", styles["SectionTitle"]))
    elements.append(Paragraph("Week of: ____________", styles["BodyText2"]))
    elements.append(Spacer(1, 10))
    days = ["Monday", "Tuesday", "Wednesday", "Thursday", "Friday", "Saturday", "Sunday"]
    meal_rows = [[day, "", "", "", ""] for day in days]
    elements.append(make_table(
        ["Day", "Breakfast", "Lunch", "Dinner", "Snacks"],
        meal_rows, config,
        col_widths=[1.1*inch, 1.5*inch, 1.5*inch, 1.5*inch, 1.1*inch]
    ))
    elements.append(PageBreak())

    # Shopping list
    elements.append(Paragraph("Shopping List", styles["SectionTitle"]))
    elements.append(Spacer(1, 10))
    categories = config.get("grocery_categories", [
        "Produce (Fruits & Veggies)", "Proteins (Meat, Fish, Tofu)",
        "Dairy & Eggs", "Grains & Bread", "Pantry Staples",
        "Frozen Foods", "Snacks", "Beverages", "Other"
    ])
    for cat in categories:
        elements.append(Paragraph(cat, styles["SubHeading"]))
        items = ["________________" for _ in range(4)]
        elements.extend(make_checkbox_list(items, styles))
        elements.append(Spacer(1, 6))
    elements.append(PageBreak())

    # Recipe pages
    num_recipes = config.get("num_recipe_pages", 8)
    for i in range(num_recipes):
        elements.append(Paragraph(f"Recipe #{i+1}", styles["SectionTitle"]))
        elements.append(Paragraph("Recipe Name: ______________________________", styles["BodyText2"]))
        elements.append(Paragraph("Prep Time: ________    Cook Time: ________    Servings: ________", styles["BodyText2"]))
        elements.append(Spacer(1, 10))

        # Nutrition
        elements.append(Paragraph("Nutrition per Serving:", styles["SubHeading"]))
        nutri_rows = [["", "", "", ""]]
        elements.append(make_table(
            ["Calories", "Protein (g)", "Carbs (g)", "Fat (g)"],
            nutri_rows, config,
            col_widths=[1.7*inch, 1.7*inch, 1.7*inch, 1.6*inch]
        ))
        elements.append(Spacer(1, 10))

        # Ingredients
        elements.append(Paragraph("Ingredients:", styles["SubHeading"]))
        ingredients = ["________________________________" for _ in range(8)]
        elements.extend(make_checkbox_list(ingredients, styles))
        elements.append(Spacer(1, 10))

        # Instructions
        elements.append(Paragraph("Instructions:", styles["SubHeading"]))
        for step in range(1, 7):
            elements.append(Paragraph(f"{step}. ________________________________________________________________", styles["BodyText2"]))

        elements.append(Spacer(1, 10))
        elements.append(Paragraph("Notes: ________________________________________________________________", styles["BodyText2"]))

        if i < num_recipes - 1:
            elements.append(PageBreak())

    if config.get("brand_name"):
        elements.append(Spacer(1, 30))
        elements.append(Paragraph(f"© {config['brand_name']} — {config.get('brand_website', '')}", styles["FooterText"]))

    doc.build(elements)
    return buffer.getvalue()


# ============================================================
# DISPATCH
# ============================================================

GENERATORS = {
    "Fitness Planner": generate_fitness_planner,
    "Budget Template": generate_budget_template,
    "Social Media Kit": generate_social_media_kit,
    "Recipe / Meal Prep Guide": generate_recipe_book,
}


def generate_pdf(template_type, config):
    generator = GENERATORS.get(template_type)
    if not generator:
        raise ValueError(f"Unknown template type: {template_type}")
    return generator(config)
