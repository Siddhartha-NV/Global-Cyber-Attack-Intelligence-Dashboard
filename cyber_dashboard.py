import pandas as pd
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
import matplotlib.patches as mpatches
from matplotlib.colors import LinearSegmentedColormap
import seaborn as sns
import warnings, os
warnings.filterwarnings("ignore")

# ── 0. Config ─────────────────────────────────────────────────────
DATASET = "cyber_attack_dataset.csv"
PALETTE = {
    "bg":       "#0D1117",
    "card":     "#161B22",
    "accent":   "#00D4FF",
    "red":      "#FF4444",
    "orange":   "#FF8C00",
    "green":    "#00FF88",
    "yellow":   "#FFD700",
    "text":     "#E6EDF3",
    "subtext":  "#8B949E",
    "grid":     "#21262D",
}

SEVERITY_COLORS = {
    "Critical": "#FF4444", "High": "#FF8C00",
    "Medium": "#FFD700",   "Low":  "#00FF88",
}
ATTACK_COLORS = [
    "#00D4FF","#FF4444","#FF8C00","#FFD700","#00FF88",
    "#AA44FF","#FF69B4","#00BFFF","#FF6347",
]

# ── 1. Load & validate data ────────────────────────────────────────
print("📂  Loading dataset …")
df = pd.read_csv(DATASET)
print(f"    {len(df):,} records  |  {df['Year'].min()}–{df['Year'].max()}")

# ── 2. KPI calculations ────────────────────────────────────────────
total_attacks       = len(df)
total_loss_m        = df["Financial_Loss_USD_K"].sum() / 1_000           # $M
total_records_lost  = df["Data_Records_Lost"].sum()
top_country         = df["Country"].value_counts().idxmax()
top_attack          = df["Attack_Type"].value_counts().idxmax()
top_industry        = df["Target_Industry"].value_counts().idxmax()
critical_pct        = (df["Severity_Level"] == "Critical").mean() * 100
avg_duration        = df["Attack_Duration_Hrs"].mean()

kpis = {
    "Total Attacks":     f"{total_attacks:,}",
    "Financial Loss":    f"${total_loss_m:,.0f}M",
    "Records Breached":  f"{total_records_lost/1e9:.2f}B",
    "Critical Attacks":  f"{critical_pct:.1f}%",
    "Top Target":        top_country,
    "Avg Duration":      f"{avg_duration:.1f} hrs",
}

# ── 3. Aggregations ────────────────────────────────────────────────
yearly      = df.groupby("Year").agg(
                  Attacks=("Attack_ID","count"),
                  Loss_M =("Financial_Loss_USD_K", lambda x: x.sum()/1000)
              ).reset_index()

attack_dist = df["Attack_Type"].value_counts().reset_index()
attack_dist.columns = ["Attack_Type","Count"]

industry_g  = df.groupby("Target_Industry").agg(
                  Attacks=("Attack_ID","count"),
                  Loss_M =("Financial_Loss_USD_K", lambda x: x.sum()/1000)
              ).sort_values("Attacks", ascending=True).reset_index()

severity_d  = df["Severity_Level"].value_counts().reindex(
                  ["Critical","High","Medium","Low"]).reset_index()
severity_d.columns = ["Severity","Count"]

heatmap_df  = df.groupby(["Target_Industry","Severity_Level"])["Attack_ID"] \
                .count().unstack(fill_value=0)
heatmap_df  = heatmap_df.reindex(columns=["Critical","High","Medium","Low"], fill_value=0)

country_g   = df.groupby("Country").agg(
                  Attacks=("Attack_ID","count"),
                  Loss_M =("Financial_Loss_USD_K", lambda x: x.sum()/1000)
              ).sort_values("Attacks", ascending=False).head(10).reset_index()

monthly_heat= df.groupby(["Year","Month"])["Attack_ID"].count().unstack(fill_value=0)

vector_d    = df["Attack_Vector"].value_counts().reset_index()
vector_d.columns = ["Vector","Count"]

patch_d     = df["Patch_Status"].value_counts().reset_index()
patch_d.columns = ["Status","Count"]

# ── 4. Figure setup ────────────────────────────────────────────────
print("🎨  Building dashboard …")
plt.rcParams.update({
    "font.family":      "DejaVu Sans",
    "font.size":        9,
    "axes.facecolor":   PALETTE["card"],
    "figure.facecolor": PALETTE["bg"],
    "axes.edgecolor":   PALETTE["grid"],
    "axes.labelcolor":  PALETTE["text"],
    "xtick.color":      PALETTE["subtext"],
    "ytick.color":      PALETTE["subtext"],
    "text.color":       PALETTE["text"],
    "grid.color":       PALETTE["grid"],
    "grid.alpha":       0.6,
})

fig = plt.figure(figsize=(24, 30), facecolor=PALETTE["bg"])

# Master grid: title + KPIs + 3 rows of charts
outer = gridspec.GridSpec(
    5, 1, figure=fig,
    height_ratios=[0.6, 0.9, 3.5, 3.5, 3.5],
    hspace=0.45
)

# ── 5. Header / Title ──────────────────────────────────────────────
ax_title = fig.add_subplot(outer[0])
ax_title.set_facecolor(PALETTE["bg"])
ax_title.axis("off")
ax_title.text(0.5, 0.72,
    "🛡  GLOBAL CYBER ATTACK INTELLIGENCE DASHBOARD",
    ha="center", va="center", fontsize=22, fontweight="bold",
    color=PALETTE["accent"], transform=ax_title.transAxes)
ax_title.text(0.5, 0.22,
    "Worldwide Cybersecurity Threat Analysis  |  2015 – 2024  |  10,000 Incidents",
    ha="center", va="center", fontsize=11, color=PALETTE["subtext"],
    transform=ax_title.transAxes)
ax_title.axhline(y=0.02, xmin=0.05, xmax=0.95,
    color=PALETTE["accent"], linewidth=1.5, alpha=0.5)

# ── 6. KPI Row ────────────────────────────────────────────────────
kpi_grid = gridspec.GridSpecFromSubplotSpec(
    1, 6, subplot_spec=outer[1], wspace=0.05)

kpi_colors = [PALETTE["accent"], PALETTE["red"], PALETTE["orange"],
              PALETTE["yellow"], PALETTE["green"], PALETTE["subtext"]]
kpi_icons  = ["🔴","💰","📋","⚠️","🌍","⏱"]

for i, (label, value) in enumerate(kpis.items()):
    ax_k = fig.add_subplot(kpi_grid[i])
    ax_k.set_facecolor(PALETTE["card"])
    for spine in ax_k.spines.values():
        spine.set_edgecolor(kpi_colors[i])
        spine.set_linewidth(1.5)
    ax_k.set_xticks([]); ax_k.set_yticks([])
    ax_k.text(0.5, 0.70, kpi_icons[i], ha="center", va="center",
              fontsize=22, transform=ax_k.transAxes)
    ax_k.text(0.5, 0.42, value, ha="center", va="center",
              fontsize=14, fontweight="bold", color=kpi_colors[i],
              transform=ax_k.transAxes)
    ax_k.text(0.5, 0.16, label, ha="center", va="center",
              fontsize=8, color=PALETTE["subtext"],
              transform=ax_k.transAxes)

# ── 7. Row 1: Yearly trend + Attack distribution + Severity donut ─
row1 = gridspec.GridSpecFromSubplotSpec(
    1, 3, subplot_spec=outer[2], wspace=0.32)

# 7a. Yearly trend (dual axis)
ax1 = fig.add_subplot(row1[0])
ax1.set_title("📈  Yearly Attack Trends", color=PALETTE["text"],
              fontsize=11, fontweight="bold", pad=10)
color_bar  = PALETTE["accent"]
color_line = PALETTE["red"]
bars = ax1.bar(yearly["Year"], yearly["Attacks"],
               color=color_bar, alpha=0.7, width=0.6, label="Attacks")
ax1.set_ylabel("Number of Attacks", color=color_bar)
ax1.tick_params(axis="y", colors=color_bar)
ax2 = ax1.twinx()
ax2.plot(yearly["Year"], yearly["Loss_M"], color=color_line,
         linewidth=2.5, marker="o", markersize=5, label="Financial Loss ($M)")
ax2.set_ylabel("Financial Loss ($M)", color=color_line)
ax2.tick_params(axis="y", colors=color_line)
ax2.set_facecolor(PALETTE["card"])
ax1.grid(axis="y", alpha=0.3)
ax1.tick_params(axis="x", rotation=45)
lines1, labels1 = ax1.get_legend_handles_labels()
lines2, labels2 = ax2.get_legend_handles_labels()
ax1.legend(lines1+lines2, labels1+labels2, loc="upper left",
           facecolor=PALETTE["bg"], edgecolor=PALETTE["grid"],
           fontsize=7, labelcolor=PALETTE["text"])

# 7b. Attack type horizontal bar
ax3 = fig.add_subplot(row1[1])
ax3.set_title("⚡  Attack Type Distribution", color=PALETTE["text"],
              fontsize=11, fontweight="bold", pad=10)
bars3 = ax3.barh(attack_dist["Attack_Type"], attack_dist["Count"],
                 color=ATTACK_COLORS[:len(attack_dist)], alpha=0.85, height=0.65)
ax3.set_xlabel("Number of Attacks")
ax3.grid(axis="x", alpha=0.3)
ax3.invert_yaxis()
for bar, val in zip(bars3, attack_dist["Count"]):
    ax3.text(val + 20, bar.get_y() + bar.get_height()/2,
             f"{val:,}", va="center", fontsize=7.5,
             color=PALETTE["subtext"])

# 7c. Severity donut
ax4 = fig.add_subplot(row1[2])
ax4.set_title("🔵  Attack Severity Breakdown", color=PALETTE["text"],
              fontsize=11, fontweight="bold", pad=10)
colors_sev = [SEVERITY_COLORS[s] for s in severity_d["Severity"]]
wedges, texts, autotexts = ax4.pie(
    severity_d["Count"],
    labels=severity_d["Severity"],
    autopct="%1.1f%%",
    colors=colors_sev,
    startangle=90,
    wedgeprops={"width": 0.5, "edgecolor": PALETTE["bg"], "linewidth": 2},
    pctdistance=0.75,
)
for text in texts:
    text.set_color(PALETTE["text"]); text.set_fontsize(9)
for autotext in autotexts:
    autotext.set_color(PALETTE["bg"]); autotext.set_fontsize(8)
    autotext.set_fontweight("bold")
ax4.text(0, 0, f"{total_attacks:,}\nAttacks", ha="center", va="center",
         fontsize=10, fontweight="bold", color=PALETTE["text"])

# ── 8. Row 2: Industry bar + Heatmap + Attack vector ─────────────
row2 = gridspec.GridSpecFromSubplotSpec(
    1, 3, subplot_spec=outer[3], wspace=0.38)

# 8a. Industry attacks horizontal bar
ax5 = fig.add_subplot(row2[0])
ax5.set_title("🏭  Attacks by Industry", color=PALETTE["text"],
              fontsize=11, fontweight="bold", pad=10)
bar_colors = plt.cm.plasma(np.linspace(0.2, 0.9, len(industry_g)))
hbars = ax5.barh(industry_g["Target_Industry"], industry_g["Attacks"],
                 color=bar_colors, alpha=0.85, height=0.6)
ax5.set_xlabel("Number of Attacks")
ax5.grid(axis="x", alpha=0.3)
for bar, val in zip(hbars, industry_g["Attacks"]):
    ax5.text(val + 10, bar.get_y() + bar.get_height()/2,
             f"{val:,}", va="center", fontsize=7.5, color=PALETTE["subtext"])

# 8b. Heatmap — industry × severity
ax6 = fig.add_subplot(row2[1])
ax6.set_title("🌡  Severity Heatmap by Industry", color=PALETTE["text"],
              fontsize=11, fontweight="bold", pad=10)
cmap_custom = LinearSegmentedColormap.from_list(
    "cyber", ["#0D1117","#00D4FF","#FF8C00","#FF4444"])
sns.heatmap(heatmap_df, ax=ax6, cmap=cmap_custom, annot=True, fmt="d",
            linewidths=0.5, linecolor=PALETTE["bg"],
            cbar_kws={"shrink": 0.8},
            annot_kws={"size": 7, "color": "white"})
ax6.tick_params(axis="x", rotation=30, colors=PALETTE["text"])
ax6.tick_params(axis="y", rotation=0, colors=PALETTE["text"])
ax6.set_xlabel("")
ax6.set_ylabel("")
ax6.figure.axes[-1].tick_params(colors=PALETTE["subtext"])

# 8c. Attack vector pie
ax7 = fig.add_subplot(row2[2])
ax7.set_title("🔗  Attack Vectors", color=PALETTE["text"],
              fontsize=11, fontweight="bold", pad=10)
v_colors = ["#00D4FF","#FF4444","#FF8C00","#FFD700","#00FF88","#AA44FF"]
wedges7, texts7, autotexts7 = ax7.pie(
    vector_d["Count"],
    labels=vector_d["Vector"],
    autopct="%1.1f%%",
    colors=v_colors[:len(vector_d)],
    startangle=140,
    wedgeprops={"edgecolor": PALETTE["bg"], "linewidth": 1.5},
    pctdistance=0.80,
)
for t in texts7:
    t.set_color(PALETTE["text"]); t.set_fontsize(8.5)
for at in autotexts7:
    at.set_fontsize(7.5); at.set_color(PALETTE["bg"])

# ── 9. Row 3: Top countries + Monthly heatmap + Patch status ─────
row3 = gridspec.GridSpecFromSubplotSpec(
    1, 3, subplot_spec=outer[4], wspace=0.35)

# 9a. Top 10 countries
ax8 = fig.add_subplot(row3[0])
ax8.set_title("🌍  Top 10 Targeted Countries", color=PALETTE["text"],
              fontsize=11, fontweight="bold", pad=10)
c_colors = plt.cm.cool(np.linspace(0.2, 0.9, len(country_g)))
hbars8 = ax8.barh(country_g["Country"][::-1], country_g["Attacks"][::-1],
                  color=c_colors, alpha=0.85, height=0.65)
ax8.set_xlabel("Number of Attacks")
ax8.grid(axis="x", alpha=0.3)
for bar, val in zip(hbars8, country_g["Attacks"][::-1]):
    ax8.text(val + 5, bar.get_y() + bar.get_height()/2,
             f"{val:,}", va="center", fontsize=7.5, color=PALETTE["subtext"])

# 9b. Monthly attack heatmap (year × month)
ax9 = fig.add_subplot(row3[1])
ax9.set_title("📅  Monthly Attack Frequency Heatmap", color=PALETTE["text"],
              fontsize=11, fontweight="bold", pad=10)
month_labels = ["Jan","Feb","Mar","Apr","May","Jun",
                "Jul","Aug","Sep","Oct","Nov","Dec"]
monthly_heat.columns = month_labels[:len(monthly_heat.columns)]
cmap2 = LinearSegmentedColormap.from_list(
    "monthly", ["#0D1117","#1e3a5f","#00D4FF","#FF4444"])
sns.heatmap(monthly_heat, ax=ax9, cmap=cmap2, annot=True, fmt="d",
            linewidths=0.4, linecolor=PALETTE["bg"],
            cbar_kws={"shrink": 0.8},
            annot_kws={"size": 6.5, "color": "white"})
ax9.tick_params(axis="x", rotation=30, colors=PALETTE["text"], labelsize=7.5)
ax9.tick_params(axis="y", rotation=0, colors=PALETTE["text"], labelsize=7.5)
ax9.set_xlabel("Month", color=PALETTE["subtext"])
ax9.set_ylabel("Year",  color=PALETTE["subtext"])
ax9.figure.axes[-1].tick_params(colors=PALETTE["subtext"])

# 9c. Patch status + financial loss stacked context
ax10 = fig.add_subplot(row3[2])
ax10.set_title("🛠  Patch Status & Financial Impact", color=PALETTE["text"],
               fontsize=11, fontweight="bold", pad=10)
patch_loss = df.groupby("Patch_Status")["Financial_Loss_USD_K"] \
               .sum().div(1000).reset_index()
patch_loss.columns = ["Status","Loss_M"]
p_colors = [PALETTE["red"], PALETTE["orange"], PALETTE["green"]]
bars10 = ax10.bar(patch_loss["Status"], patch_loss["Loss_M"],
                  color=p_colors[:len(patch_loss)], alpha=0.85, width=0.5)
ax10.set_ylabel("Financial Loss ($M)", color=PALETTE["text"])
ax10.grid(axis="y", alpha=0.3)
for bar, val in zip(bars10, patch_loss["Loss_M"]):
    ax10.text(bar.get_x() + bar.get_width()/2, val + 5,
              f"${val:,.0f}M", ha="center", va="bottom",
              fontsize=9, fontweight="bold", color=PALETTE["text"])
# Add count labels inside bars
patch_cnt = df["Patch_Status"].value_counts().reindex(patch_loss["Status"]).fillna(0)
for bar, cnt in zip(bars10, patch_cnt):
    ax10.text(bar.get_x() + bar.get_width()/2,
              bar.get_height() * 0.5,
              f"{int(cnt):,} attacks", ha="center", va="center",
              fontsize=8, color=PALETTE["bg"], fontweight="bold")

# ── 10. Footer ────────────────────────────────────────────────────
fig.text(0.5, 0.005,
    "Global Cyber Attack Intelligence Dashboard  •  Python Analytics Module  •  Data: 2015–2024  •  10,000 Simulated Incidents",
    ha="center", fontsize=8, color=PALETTE["subtext"])

# ── 11. Save ──────────────────────────────────────────────────────
OUT_PNG  = "cyber_attack_dashboard.png"
fig.savefig(OUT_PNG, dpi=200, bbox_inches="tight",
            facecolor=PALETTE["bg"], edgecolor="none")
print(f"✅  Dashboard saved → {OUT_PNG}")

# ── 12. Export summary Excel ──────────────────────────────────────
print("📊  Exporting summary Excel …")
with pd.ExcelWriter("cyber_attack_report.xlsx", engine="openpyxl") as writer:
    df.to_excel(writer, sheet_name="Raw Data", index=False)
    yearly.to_excel(writer, sheet_name="Yearly Trends", index=False)
    attack_dist.to_excel(writer, sheet_name="Attack Types", index=False)
    industry_g.to_excel(writer, sheet_name="Industries", index=False)
    severity_d.to_excel(writer, sheet_name="Severity", index=False)
    country_g.to_excel(writer, sheet_name="Top Countries", index=False)
    patch_loss.to_excel(writer, sheet_name="Patch Status", index=False)
    heatmap_df.to_excel(writer, sheet_name="Severity Heatmap")
print("✅  Report saved → cyber_attack_report.xlsx")

# ── 13. Print KPI summary ─────────────────────────────────────────
print("\n" + "═"*55)
print("  KEY PERFORMANCE INDICATORS")
print("═"*55)
for k, v in kpis.items():
    print(f"  {k:<22} {v}")
print("═"*55)
print(f"  Most Common Attack Type  {top_attack}")
print(f"  Most Targeted Industry   {top_industry}")
print(f"  Total Avg Duration       {avg_duration:.1f} hrs")
print("═"*55)
print("\n✅  All done! Open cyber_attack_dashboard.png")
