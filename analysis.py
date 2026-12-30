
import os
import pandas as pd
import matplotlib.pyplot as plt

from reportlab.lib.pagesizes import A4, landscape
from reportlab.lib.styles import getSampleStyleSheet
from reportlab.lib.units import mm
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Image,
    PageBreak,
    Spacer
)

# --------------------------------------------------
# 1. LOAD AND CLEAN DATA
# --------------------------------------------------

os.makedirs("images", exist_ok=True)

df = pd.read_csv("data/superstore.csv", encoding="latin-1")

df = df.dropna(subset=["Order ID", "Sales", "Profit"]).copy()

df["Order Date"] = pd.to_datetime(
    df["Order Date"], errors="coerce"
)

df = df.dropna(subset=["Order Date"])

# --------------------------------------------------
# 2. BUSINESS SUMMARY
# --------------------------------------------------

total_records = len(df)
total_orders = df["Order ID"].nunique()
total_sales = df["Sales"].sum()
total_profit = df["Profit"].sum()

overall_margin = (
    total_profit / total_sales * 100
    if total_sales != 0 else 0
)

print("\n========== SUPERSTORE SUMMARY ==========")
print("Total Records:", total_records)
print("Total Orders:", total_orders)
print("Total Sales: $", round(total_sales, 2))
print("Total Profit: $", round(total_profit, 2))
print("Profit Margin:", round(overall_margin, 2), "%")
print("========================================\n")

# --------------------------------------------------
# 3. CHART FORMATTING FUNCTION
# --------------------------------------------------

plt.style.use("default")

def save(name, title, ylabel):
    plt.title(title, fontsize=14, fontweight="bold")
    plt.ylabel(ylabel, fontsize=11)
    plt.xlabel("")
    plt.grid(axis="y", alpha=0.25)
    plt.tight_layout()
    plt.savefig(
        f"images/{name}.png",
        dpi=200,
        bbox_inches="tight"
    )
    plt.close()

# --------------------------------------------------
# 4. SALES TREND - BLUE
# --------------------------------------------------

monthly_sales = (
    df.set_index("Order Date")
      .resample("MS")["Sales"]
      .sum()
)

monthly_sales.plot(
    figsize=(10, 5),
    marker="o",
    color="#2563EB",
    linewidth=2.5
)

save(
    "trend",
    "Monthly Sales Trend",
    "Sales ($)"
)

peak_month = monthly_sales.idxmax().strftime("%B %Y")

# --------------------------------------------------
# 5. CATEGORY PROFIT MARGIN - PURPLE
# --------------------------------------------------

category = df.groupby("Category").agg(
    Sales=("Sales", "sum"),
    Profit=("Profit", "sum")
)

category["Profit Margin (%)"] = (
    category["Profit"] / category["Sales"] * 100
)

category["Profit Margin (%)"].plot.bar(
    figsize=(9, 5),
    rot=0,
    color=["#8B5CF6", "#A78BFA", "#C4B5FD"]
)

save(
    "category",
    "Profit Margin by Category",
    "Profit Margin (%)"
)

lowest_category = category["Profit Margin (%)"].idxmin()

# --------------------------------------------------
# 6. SUB-CATEGORY PROFIT - TEAL
# --------------------------------------------------

subcategory = (
    df.groupby("Sub-Category")["Profit"]
      .sum()
      .sort_values()
)

subcategory.plot.barh(
    figsize=(10, 7),
    color="#0D9488"
)

save(
    "subcategory",
    "Profit by Sub-Category",
    "Profit ($)"
)

loss_making = subcategory[subcategory < 0].index.tolist()

# --------------------------------------------------
# 7. DISCOUNT IMPACT - ORANGE
# --------------------------------------------------

band = pd.cut(
    df["Discount"],
    bins=[-0.001, 0, 0.2, 1],
    labels=["No Discount", "1-20%", "Over 20%"]
)

discount_summary = df.assign(
    Discount_Band=band
).groupby(
    "Discount_Band", observed=False
).agg(
    Sales=("Sales", "sum"),
    Profit=("Profit", "sum")
)

discount_summary["Profit Margin (%)"] = (
    discount_summary["Profit"] /
    discount_summary["Sales"] * 100
)

discount_summary["Profit Margin (%)"].plot.bar(
    figsize=(9, 5),
    rot=0,
    color=["#F59E0B", "#FB923C", "#EA580C"]
)

save(
    "discount",
    "Discount Impact on Profit Margin",
    "Profit Margin (%)"
)

lowest_discount_group = (
    discount_summary["Profit Margin (%)"].idxmin()
)

# --------------------------------------------------
# 8. REGIONAL PROFIT - GREEN
# --------------------------------------------------

region_profit = (
    df.groupby("Region")["Profit"]
      .sum()
      .sort_values()
)

region_profit.plot.bar(
    figsize=(9, 5),
    rot=0,
    color=["#86A789", "#4D9B76", "#238B57", "#166534"]
)

save(
    "region",
    "Profit by Region",
    "Profit ($)"
)

best_region = region_profit.idxmax()
lowest_region = region_profit.idxmin()

# --------------------------------------------------
# 9. BUSINESS INSIGHTS
# --------------------------------------------------

if loss_making:
    loss_text = (
        "Loss-making sub-categories include: "
        + ", ".join(loss_making) + "."
    )
else:
    loss_text = "No sub-category recorded an overall loss."

story_text = [
    f"Total sales were ${total_sales:,.2f}, "
    f"with a total profit of ${total_profit:,.2f}.",

    f"The highest monthly sales occurred in {peak_month}.",

    f"{lowest_category} recorded the lowest profit margin "
    f"among the product categories.",

    f"The {lowest_discount_group} discount group "
    f"recorded the lowest profit margin.",

    f"{best_region} generated the highest regional profit, "
    f"while {lowest_region} generated the lowest.",

    loss_text
]

# --------------------------------------------------
# 10. CREATE PDF REPORT
# --------------------------------------------------

styles = getSampleStyleSheet()

doc = SimpleDocTemplate(
    "Superstore_Report.pdf",
    pagesize=landscape(A4),
    rightMargin=15 * mm,
    leftMargin=15 * mm,
    topMargin=12 * mm,
    bottomMargin=12 * mm
)

story = []

story.append(
    Paragraph("SUPERSTORE SALES ANALYSIS", styles["Title"])
)

story.append(Spacer(1, 12))

story.append(
    Paragraph("Business Performance Summary", styles["Heading2"])
)

summary = (
    f"Total Records: {total_records:,}<br/>"
    f"Total Orders: {total_orders:,}<br/>"
    f"Total Sales: ${total_sales:,.2f}<br/>"
    f"Total Profit: ${total_profit:,.2f}<br/>"
    f"Overall Profit Margin: {overall_margin:.2f}%"
)

story.append(Paragraph(summary, styles["BodyText"]))

story.append(Spacer(1, 15))

story.append(
    Paragraph("Key Business Insights", styles["Heading2"])
)

for insight in story_text:
    story.append(
        Paragraph("&#8226; " + insight, styles["BodyText"])
    )
    story.append(Spacer(1, 8))

# --------------------------------------------------
# 11. ADD CHARTS TO PDF
# --------------------------------------------------

charts = [
    (
        "trend",
        "Monthly Sales Trend",
        "Plan inventory and marketing around monthly sales patterns."
    ),
    (
        "category",
        "Category Profit Margin",
        "Review pricing and costs in the category with the lowest margin."
    ),
    (
        "subcategory",
        "Sub-Category Profit",
        "Investigate sub-categories with negative total profit."
    ),
    (
        "discount",
        "Discount Impact",
        "Review discount groups with lower profit margins."
    ),
    (
        "region",
        "Regional Profit",
        "Study the performance gap between the strongest and weakest regions."
    )
]

for name, title, note in charts:

    story.append(PageBreak())

    story.append(
        Paragraph(title, styles["Heading2"])
    )

    story.append(Spacer(1, 8))

    story.append(
        Image(
            f"images/{name}.png",
            width=240 * mm,
            height=125 * mm
        )
    )

    story.append(Spacer(1, 10))

    story.append(
        Paragraph(
            "<b>Business Recommendation:</b> " + note,
            styles["BodyText"]
        )
    )

# --------------------------------------------------
# 12. SAVE FINAL REPORT
# --------------------------------------------------

doc.build(story)

print("\nAll charts saved successfully!")
print("PDF report created: Superstore_Report.pdf")
print("Analysis completed successfully!")
