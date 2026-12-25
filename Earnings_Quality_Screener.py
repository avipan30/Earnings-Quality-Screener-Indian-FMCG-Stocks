#!/usr/bin/env python
# coding: utf-8

# In[1]:


get_ipython().run_line_magic('pip', 'install yfinance')


# In[3]:


import yfinance as yf


# In[87]:


import pandas as pd
import sqlite3

tickers = ["HINDUNILVR", "NESTLEIND", "BRITANNIA", "DABUR", "MARICO",
           "GODREJCP", "COLPAL", "TATACONSUM", "VBL", "EMAMILTD",
           "JYOTHYLAB", "PGHH", "GILLETTE", "BAJAJCON","LTFOODS"]

names = {"Total Revenue": "revenue",
         "Net Income Including Noncontrolling Interests": "net_profit",
         "Net Income": "parent_profit",
         "Accounts Receivable": "receivables",
         "Total Assets": "total_assets",
         "Total Debt": "total_debt",
         "Stockholders Equity": "equity",
         "Operating Cash Flow": "cfo"}

frames = []
for name in tickers:
    t = yf.Ticker(name + ".NS")
    df = pd.concat([
        t.financials.reindex(["Total Revenue",
            "Net Income Including Noncontrolling Interests", "Net Income"]),
        t.balance_sheet.reindex(["Accounts Receivable", "Total Assets",
            "Total Debt", "Stockholders Equity"]),
        t.cashflow.reindex(["Operating Cash Flow"])
    ]).T / 1e7                       # years become rows, values in crore

    df = df.rename(columns=names)
    df["net_profit"] = df["net_profit"].fillna(df["parent_profit"])
    df["year_end"] = df.index.strftime("%Y-%m-%d")
    df["company"] = name
    df["pe"] = t.info.get("trailingPE")
    df["currency"] = t.info.get("financialCurrency")
    frames.append(df)
    print(name, "done")

data = pd.concat(frames, ignore_index=True)

con = sqlite3.connect("fmcg.db")
data.to_sql("financials", con, if_exists="replace", index=False)

pd.read_sql("""
    SELECT company, COUNT(*) AS years, COUNT(cfo) AS cfo_years,
           COUNT(receivables) AS rec_years, currency
    FROM financials
    GROUP BY company
""", con)


# In[88]:


pd.read_sql("Select* from financials", con)


# In[90]:


pd.read_sql("SELECT name FROM sqlite_master WHERE type='table'", con)


# In[91]:


data[data["company"].isin(["GODREJCP", "NESTLEIND"])][
    ["company", "year_end", "revenue", "net_profit", "cfo", "receivables","year_end"]]

# Even though there was no profit in FY 24, there still was a cash flow that existed that year
# Nestle Jumped 2 years , missing 23,24 data ,we dropped it
# "Godrej Consumer's FY24 was excluded from cash conversion, 
# accruals and ROE because of one-off exceptional charges from its Africa restructuring.
# Hence, we are removing the FY 24 as this is a one time thing , not every year"


# In[92]:


t = yf.Ticker("VBL.NS")
print(t.info.get("trailingPE"), t.info.get("trailingEps"), t.info.get("currentPrice"))
# Since we can see the PE Of VBL in inflated, we will enter this manually


# In[93]:


data = data.sort_values(["company", "year_end"])   # oldest year first

g = data.groupby("company")

# 1. Is profit turning into cash?
data["cfo_to_profit"] = data["cfo"] / data["net_profit"]

# 2. Are receivables growing faster than sales?
data["rec_gap"] = (g["receivables"].pct_change(fill_method=None)
                   - g["revenue"].pct_change(fill_method=None))

# 3. How much profit is not backed by cash?
data["accruals"] = (data["net_profit"] - data["cfo"]) / data["total_assets"]

# 4. Returns and borrowing
data["roe"] = data["parent_profit"] / data["equity"]
data["debt_to_equity"] = data["total_debt"] / data["equity"]


nan = float("nan")
bad = (data["company"] == "GODREJCP") & (data["year_end"] == "2024-03-31")
data.loc[bad, ["cfo_to_profit", "accruals", "roe"]] = nan
gap = (data["company"] == "NESTLEIND") & (data["year_end"] == "2025-03-31")
data.loc[gap, "rec_gap"] = nan

cols = ["cfo_to_profit", "rec_gap", "accruals", "roe", "debt_to_equity"]
ratios = data.groupby("company")[cols].mean().round(2)
ratios


# In[ ]:





# In[94]:


# score
direction = {"cfo_to_profit": 1, "rec_gap": -1, "accruals": -1,
             "roe": 1, "debt_to_equity": -1}
points = pd.DataFrame(index=ratios.index)
for col, d in direction.items():
    points[col] = (ratios[col] * d).rank(pct=True)
ratios["score"] = (points.mean(axis=1) * 100).round(0)

# 3. live P/E
def live_pe(name):
    t = yf.Ticker(name + ".NS")
    q = t.quarterly_financials.reindex(["Diluted EPS"]).T.sort_index(ascending=False)
    eps = q["Diluted EPS"].head(4).sum(min_count=4)
    price = t.info.get("currentPrice")
    if price is None or not eps > 0:
        return float("nan")
    return round(price / eps, 1)

ratios["pe"] = pd.Series({name: live_pe(name) for name in ratios.index})

# 4. show
ratios.sort_values("score", ascending=False)


# In[95]:


import numpy as np
import matplotlib.pyplot as plt
from matplotlib.transforms import Bbox

plot = ratios.dropna(subset=["score", "pe"])
x, y = plot["score"], plot["pe"]

fig, ax = plt.subplots(figsize=(13, 8), dpi=120)
ax.scatter(x, y, s=90, color="#1f5fa8", edgecolor="white", linewidth=1.5, zorder=3)
ax.axvline(x.median(), ls="--", color="#999", lw=1)
ax.axhline(y.median(), ls="--", color="#999", lw=1)
ax.margins(0.15)
ax.spines[["top", "right"]].set_visible(False)
ax.grid(alpha=0.2)
ax.set_xlabel("Earnings quality score (higher is better)")
ax.set_ylabel("P/E")
ax.set_title("Quality vs valuation: Indian FMCG", fontsize=15, pad=30)

# corner labels, outside the plot area
for px, py, ha, va, text in [
        (0, 1.01, "left", "bottom", "Lower quality, higher P/E"),
        (1, 1.01, "right", "bottom", "Higher quality, higher P/E"),
        (0, -0.09, "left", "top", "Lower quality, lower P/E"),
        (1, -0.09, "right", "top", "Higher quality, lower P/E")]:
    ax.text(px, py, text, transform=ax.transAxes, ha=ha, va=va, color="#777", fontsize=9)

# place each name where it touches no other name or dot
fig.canvas.draw()
r = fig.canvas.get_renderer()
pts = ax.transData.transform(np.column_stack([x, y]))
dots = [Bbox.from_bounds(a - 8, b - 8, 16, 16) for a, b in pts]
placed = []

for name, row in plot.iterrows():
    found = False
    for dist in range(10, 200, 6):
        for ang in [0, 180, 90, 270, 35, 145, 215, 325]:
            dx = dist * np.cos(np.radians(ang))
            dy = dist * np.sin(np.radians(ang))
            label = ax.annotate(
                name, (row["score"], row["pe"]), xytext=(dx, dy),
                textcoords="offset points", fontsize=9,
                ha="left" if dx > 1 else "right" if dx < -1 else "center",
                va="bottom" if dy > 1 else "top" if dy < -1 else "center")
            box = label.get_window_extent(r).expanded(1.05, 1.15)
            inside = ax.bbox.contains(box.x0, box.y0) and ax.bbox.contains(box.x1, box.y1)
            if inside and not any(box.overlaps(b) for b in placed + dots):
                placed.append(box)
                found = True
                if dist > 16:      # thin line back to its dot
                    ax.annotate("", (row["score"], row["pe"]), xytext=(dx, dy),
                                textcoords="offset points",
                                arrowprops=dict(arrowstyle="-", color="#aaa", lw=0.7))
                break
            label.remove()
        if found:
            break
    if not found:
        print("Could not place:", name)

plt.savefig("quality_vs_pe.png", dpi=150, bbox_inches="tight")
plt.show()


# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:





# In[ ]:




