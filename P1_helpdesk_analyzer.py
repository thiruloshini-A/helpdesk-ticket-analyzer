"""
IT Helpdesk Ticket Analyzer
===========================
Generates sample helpdesk ticket data and analyzes:
- Ticket volume by category
- Average resolution time by priority
- Agent performance metrics
- Monthly trend analysis

Author: Thiruloshini Arasalingam
GitHub: github.com/thiruloshini
"""

import pandas as pd
import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from datetime import datetime, timedelta
import random
import os

# ── Reproducibility ──────────────────────────────────────────
random.seed(42)
np.random.seed(42)

# ── Generate synthetic helpdesk data ─────────────────────────
def generate_tickets(n=500):
    categories   = ["Login Issue", "Password Reset", "Software Bug",
                     "Hardware Failure", "Network Issue", "Account Access",
                     "Email Problem", "Billing Query"]
    priorities   = ["Low", "Medium", "High", "Critical"]
    statuses     = ["Resolved", "Pending", "Escalated"]
    agents       = ["Priya", "Arjun", "Meena", "Karthik", "Divya"]

    priority_weights = [0.35, 0.35, 0.20, 0.10]
    status_weights   = [0.70, 0.20, 0.10]

    resolution_map = {"Low": (24, 72), "Medium": (8, 24),
                      "High": (2, 8),  "Critical": (0.5, 2)}

    base_date = datetime(2024, 1, 1)
    rows = []
    for i in range(1, n + 1):
        priority = random.choices(priorities, weights=priority_weights)[0]
        lo, hi   = resolution_map[priority]
        res_time = round(random.uniform(lo, hi), 2)
        created  = base_date + timedelta(days=random.randint(0, 364),
                                         hours=random.randint(0, 23))
        rows.append({
            "ticket_id":       f"TKT{i:04d}",
            "created_date":    created,
            "category":        random.choice(categories),
            "priority":        priority,
            "status":          random.choices(statuses, weights=status_weights)[0],
            "assigned_agent":  random.choice(agents),
            "resolution_hours": res_time,
            "customer_rating": random.randint(1, 5),
        })
    df = pd.DataFrame(rows)
    df["month"] = df["created_date"].dt.strftime("%b")
    df["month_num"] = df["created_date"].dt.month
    return df

# ── Analysis functions ────────────────────────────────────────
def analyze(df):
    print("=" * 55)
    print("   IT HELPDESK TICKET ANALYSIS REPORT")
    print("=" * 55)

    print(f"\n📋 Total Tickets : {len(df)}")
    print(f"✅ Resolved      : {(df['status']=='Resolved').sum()}")
    print(f"⏳ Pending       : {(df['status']=='Pending').sum()}")
    print(f"🚨 Escalated     : {(df['status']=='Escalated').sum()}")

    print("\n── Volume by Category ──────────────────────────────")
    cat = df["category"].value_counts()
    for c, v in cat.items():
        print(f"  {c:<22} : {v}")

    print("\n── Avg Resolution Time (hrs) by Priority ──────────")
    rt = df.groupby("priority")["resolution_hours"].mean().round(2)
    for p, t in rt.items():
        print(f"  {p:<10} : {t} hrs")

    print("\n── Agent Performance ───────────────────────────────")
    ag = df.groupby("assigned_agent").agg(
        tickets=("ticket_id", "count"),
        avg_resolution=("resolution_hours", "mean"),
        avg_rating=("customer_rating", "mean")
    ).round(2)
    print(ag.to_string())

    print("\n── Top Issue : ", df["category"].mode()[0])
    print("── Best Agent: ", ag["avg_rating"].idxmax())
    print("=" * 55)
    return cat, rt, ag

# ── Dashboard plot ────────────────────────────────────────────
def plot_dashboard(df, cat, rt, ag):
    fig = plt.figure(figsize=(16, 10))
    fig.patch.set_facecolor("#0f0f1a")
    gs  = gridspec.GridSpec(2, 3, figure=fig, hspace=0.45, wspace=0.35)

    ACCENT = "#e94560"
    BLUE   = "#4ecdc4"
    GOLD   = "#f7b731"
    BG     = "#1a1a2e"
    TXT    = "#e0e0e0"

    def style_ax(ax, title):
        ax.set_facecolor(BG)
        ax.set_title(title, color=TXT, fontsize=10, fontweight="bold", pad=8)
        ax.tick_params(colors=TXT, labelsize=8)
        for spine in ax.spines.values():
            spine.set_edgecolor("#333355")

    # 1. Ticket volume by category (horizontal bar)
    ax1 = fig.add_subplot(gs[0, :2])
    colors_bar = [ACCENT if i == 0 else BLUE for i in range(len(cat))]
    bars = ax1.barh(cat.index, cat.values, color=colors_bar, height=0.6, edgecolor="none")
    for bar, val in zip(bars, cat.values):
        ax1.text(val + 2, bar.get_y() + bar.get_height()/2,
                 str(val), va="center", color=TXT, fontsize=8)
    style_ax(ax1, "🎫 Ticket Volume by Category")
    ax1.set_xlabel("Tickets", color=TXT, fontsize=8)

    # 2. Priority distribution (pie)
    ax2 = fig.add_subplot(gs[0, 2])
    pri_counts = df["priority"].value_counts()
    wedge_colors = [ACCENT, BLUE, GOLD, "#a29bfe"]
    wedges, texts, autotexts = ax2.pie(
        pri_counts.values, labels=pri_counts.index,
        colors=wedge_colors, autopct="%1.0f%%",
        startangle=90, pctdistance=0.75,
        wedgeprops=dict(edgecolor="#0f0f1a", linewidth=1.5))
    for t in texts + autotexts:
        t.set_color(TXT); t.set_fontsize(8)
    ax2.set_facecolor(BG)
    ax2.set_title("🔴 Priority Distribution", color=TXT, fontsize=10,
                  fontweight="bold", pad=8)

    # 3. Avg resolution time by priority
    ax3 = fig.add_subplot(gs[1, 0])
    priority_order = ["Critical", "High", "Medium", "Low"]
    rt_ordered = rt.reindex(priority_order)
    bar_colors  = [ACCENT, "#ff6b6b", GOLD, BLUE]
    ax3.bar(rt_ordered.index, rt_ordered.values, color=bar_colors, edgecolor="none", width=0.5)
    for i, v in enumerate(rt_ordered.values):
        ax3.text(i, v + 0.3, f"{v:.1f}h", ha="center", color=TXT, fontsize=8)
    style_ax(ax3, "⏱ Avg Resolution Time (hrs)")
    ax3.set_ylabel("Hours", color=TXT, fontsize=8)

    # 4. Agent ticket count + rating
    ax4 = fig.add_subplot(gs[1, 1])
    x   = np.arange(len(ag))
    b1  = ax4.bar(x - 0.2, ag["tickets"], 0.35, label="Tickets", color=BLUE, edgecolor="none")
    ax4b = ax4.twinx()
    ax4b.plot(x, ag["avg_rating"], color=GOLD, marker="o",
              linewidth=2, markersize=6, label="Avg Rating")
    ax4b.set_ylim(0, 6)
    ax4b.tick_params(colors=TXT, labelsize=8)
    ax4b.set_ylabel("Rating (1-5)", color=GOLD, fontsize=8)
    ax4.set_xticks(x); ax4.set_xticklabels(ag.index, rotation=20, fontsize=8)
    style_ax(ax4, "👤 Agent Performance")
    ax4.set_ylabel("Tickets", color=TXT, fontsize=8)
    lines1, labels1 = ax4.get_legend_handles_labels()
    lines2, labels2 = ax4b.get_legend_handles_labels()
    ax4.legend(lines1 + lines2, labels1 + labels2,
               facecolor=BG, labelcolor=TXT, fontsize=7, loc="upper right")

    # 5. Monthly trend
    ax5 = fig.add_subplot(gs[1, 2])
    monthly = df.groupby("month_num").size().reset_index(name="count")
    month_labels = ["Jan","Feb","Mar","Apr","May","Jun",
                    "Jul","Aug","Sep","Oct","Nov","Dec"]
    monthly["label"] = monthly["month_num"].apply(lambda x: month_labels[x-1])
    ax5.plot(monthly["label"], monthly["count"], color=ACCENT,
             marker="o", linewidth=2, markersize=5)
    ax5.fill_between(range(len(monthly)), monthly["count"],
                     alpha=0.15, color=ACCENT)
    ax5.set_xticks(range(len(monthly)))
    ax5.set_xticklabels(monthly["label"], rotation=45, fontsize=7)
    style_ax(ax5, "📈 Monthly Ticket Trend")
    ax5.set_ylabel("Tickets", color=TXT, fontsize=8)

    # Title
    fig.suptitle("IT Helpdesk Ticket Analyzer — Dashboard",
                 color=TXT, fontsize=14, fontweight="bold", y=0.98)

    os.makedirs("output", exist_ok=True)
    path = "output/helpdesk_dashboard.png"
    plt.savefig(path, dpi=150, bbox_inches="tight", facecolor=fig.get_facecolor())
    print(f"\n📊 Dashboard saved → {path}")
    plt.show()

# ── Main ──────────────────────────────────────────────────────
if __name__ == "__main__":
    print("Generating ticket data...")
    df = generate_tickets(500)
    df.to_csv("output/tickets.csv", index=False) if os.path.exists("output") \
        else (os.makedirs("output"), df.to_csv("output/tickets.csv", index=False))

    cat, rt, ag = analyze(df)
    plot_dashboard(df, cat, rt, ag)
