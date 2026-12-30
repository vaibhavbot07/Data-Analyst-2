import pandas as pd
import matplotlib.pyplot as plt

df = pd.read_csv("data/superstore.csv", encoding="latin-1")
df = df.dropna(subset=["Order ID", "Sales"])   # remove blank rows
df["Order Date"] = pd.to_datetime(df["Order Date"], format="%m/%d/%Y")

print(len(df), round(df["Sales"].sum()), round(df["Profit"].sum()))
def save(name, title):
    plt.title(title)
    plt.tight_layout()
    plt.savefig(f"images/{name}.png", dpi=150)
    plt.close()

# 1. Sales trend
df.set_index("Order Date").resample("MS")["Sales"].sum().plot(figsize=(10, 5))
save("trend", "Sales peak late in the year")

# 2. Category margin
cat = df.groupby("Category")[["Sales", "Profit"]].sum()
(cat["Profit"] / cat["Sales"] * 100).plot.bar(figsize=(10, 5), rot=0, ylabel="Margin %")
save("category", "Furniture has a very low margin")

# 3. Sub-category profit
df.groupby("Sub-Category")["Profit"].sum().sort_values().plot.barh(figsize=(10, 5))
save("subcategory", "Tables, Bookcases and Supplies lose money")

# 4. Discount effect
band = pd.cut(df["Discount"], [-1, 0, 0.2, 1], labels=["None", "1-20%", "Over 20%"])
df.groupby(band, observed=False)["Profit"].sum().plot.bar(figsize=(10, 5), rot=0)
save("discount", "Discounts over 20% lead to losses")

# 5. Region profit
df.groupby("Region")["Profit"].sum().sort_values().plot.bar(figsize=(10, 5), rot=0)
save("region", "West and East earn the most")
from reportlab.lib.pagesizes import A4, landscape
from reportlab.platypus import SimpleDocTemplate, Paragraph, Image, PageBreak
from reportlab.lib.styles import getSampleStyleSheet

st = getSampleStyleSheet()
story = [Paragraph("Superstore Sales Story", st["Title"])]
for line in ["Total sales: $2,297,201. Total profit: $286,397.",
             "Problem: discounts over 20% lost about $135,000.",
             "Action: limit large discounts and review Tables pricing."]:
    story.append(Paragraph(line, st["Heading2"]))

notes = {"trend": "Plan stock early for year-end demand.",
         "category": "Furniture needs better pricing.",
         "subcategory": "Review the loss-making products.",
         "discount": "Approve big discounts only when needed.",
         "region": "Improve Central and South."}
for name, text in notes.items():
    story += [PageBreak(), Image(f"images/{name}.png", width=700, height=350),
              Paragraph(text, st["Heading3"])]

SimpleDocTemplate("Superstore_Report.pdf", pagesize=landscape(A4)).build(story)
print("Report created")