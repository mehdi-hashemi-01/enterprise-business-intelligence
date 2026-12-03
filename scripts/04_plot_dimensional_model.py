from pathlib import Path

import pandas as pd
import matplotlib.pyplot as plt
from matplotlib.patches import Rectangle

ROOT = Path(__file__).resolve().parents[1]
FIGURE_DIR = ROOT / "assets" / "figures"
FIGURE_DIR.mkdir(parents=True, exist_ok=True)
relationships = pd.read_csv(ROOT / "docs" / "04_model_relationships.csv")
grains = pd.read_csv(ROOT / "docs" / "04_model_grains.csv")

NAVY = "#19364D"
TEAL = "#158A87"
MUTED = "#527083"
PALE = "#E8F4F2"
GREY = "#E5EDF2"
GOLD = "#D49B48"

# A bus matrix is more readable than crossing lines between 21 tables.
facts = grains.loc[grains["table_type"].eq("fact"), "table"].tolist()
direct = relationships[relationships["child_table"].isin(facts)]
dims = ["DimDate", "DimProduct", "DimCustomer", "DimReseller",
        "DimEmployee", "DimPromotion", "DimCurrency", "DimSalesTerritory",
        "DimOrganization", "DimDepartmentGroup", "DimAccount", "DimScenario"]
labels = ["Date", "Product", "Customer", "Reseller", "Employee", "Promotion",
          "Currency", "Sales territory", "Organization", "Department", "Account", "Scenario"]
fact_labels = ["Internet sales", "Reseller sales", "Finance", "Sales quota", "Product inventory", "Currency rates"]
matrix = pd.crosstab(direct["child_table"], direct["parent_table"]).reindex(
    index=facts, columns=dims, fill_value=0
)
assert matrix.to_numpy().sum() == len(direct)

fig, ax = plt.subplots(figsize=(15, 8.6))
fig.subplots_adjust(left=0.18, right=0.96, top=0.65, bottom=0.27)
for i in range(len(facts)):
    for j in range(len(dims)):
        n = int(matrix.iloc[i, j])
        color = GOLD if n > 1 else TEAL if n else "#F3F6F8"
        ax.add_patch(Rectangle((j-0.45, i-0.42), 0.90, 0.84,
                               facecolor=color, edgecolor="white", linewidth=1.2))
        if n:
            ax.text(j, i, str(n), ha="center", va="center",
                    fontsize=13, fontweight="bold", color="white")
ax.set_xticks(range(len(dims)), labels, rotation=38, ha="left", fontsize=11, color=NAVY)
ax.xaxis.tick_top()
ax.set_yticks(range(len(facts)), fact_labels, fontsize=11, color=NAVY)
ax.set_xlim(-0.5, len(dims)-0.5)
ax.set_ylim(len(facts)-0.5, -0.5)
ax.tick_params(length=0)
for spine in ax.spines.values():
    spine.set_visible(False)

fig.text(0.055, 0.94, "Enterprise BI | dimensional bus matrix", fontsize=25, color=NAVY, fontweight="bold")
fig.text(0.055, 0.885, f"15 dimensions • six facts • {len(relationships)} planned foreign-key constraints",
         fontsize=13, color=MUTED)
fig.text(0.055, 0.185, f"{len(direct)} direct fact-to-dimension relationships", color=TEAL,
         fontsize=13, fontweight="bold")
fig.text(0.51, 0.185, f"{len(relationships)-len(direct)} dimension and hierarchy relationships",
         color=NAVY, fontsize=13, fontweight="bold")
fig.text(0.055, 0.135, "Gold cells indicate three date roles: order, due and ship date.", color=MUTED, fontsize=10)
fig.text(0.055, 0.094, "Product category and subcategory and geography connect through dimension hierarchies.",
         color=MUTED, fontsize=10)
fig.text(0.055, 0.045, "Design derived from validated reporting grains. SQL deployment and reconciliation are performed locally.",
         color=MUTED, fontsize=9)
fig.savefig(FIGURE_DIR / "04_dimensional_bus_matrix.png", dpi=170, facecolor="white", bbox_inches="tight", pad_inches=0.25)
plt.close(fig)
print("Saved: 04_dimensional_bus_matrix.png")
