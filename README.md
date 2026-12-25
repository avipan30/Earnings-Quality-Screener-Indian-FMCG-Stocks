<div align="center">

# 📊 Earnings Quality Screener

### Indian FMCG Stocks

**Profit is an opinion until the cash shows up. Which companies' profits are backed by it?**

![Python](https://img.shields.io/badge/Python-3776AB?logo=python&logoColor=white)
![Pandas](https://img.shields.io/badge/Pandas-150458?logo=pandas&logoColor=white)
![SQLite](https://img.shields.io/badge/SQLite-003B57?logo=sqlite&logoColor=white)
![Jupyter](https://img.shields.io/badge/Jupyter-F37626?logo=jupyter&logoColor=white)
![Status](https://img.shields.io/badge/status-in%20progress-yellow)

</div>

---

## 🎯 At a glance

| | |
|---|---|
| **Universe** | 15 listed Indian FMCG companies |
| **Checks** | 5 earnings quality ratios |
| **Output** | Quality score out of 100, compared with P/E |
| **Purpose** | Shortlist companies for deeper research (not investment advice) |

## ⚙️ How it works

```mermaid
flowchart LR
    A[Fetch statements<br/>yfinance] --> B[Clean<br/>Pandas] --> C[Store<br/>SQLite] --> D[5 quality ratios] --> E[Rank and score] --> F[Compare with P/E]
```

## 🔍 The five checks

| Check | The question it asks | Better |
|---|---|:---:|
| **Cash conversion** (operating cash flow / net profit) | Is profit turning into cash? | ⬆️ |
| **Receivables gap** (receivables growth − revenue growth) | Are customers owing more than sales explain? | ⬇️ |
| **Accruals** ((net profit − operating cash flow) / total assets) | How much profit is not backed by cash? | ⬇️ |
| **Return on equity** | How well is shareholders' money used? | ⬆️ |
| **Debt to equity** | How much is borrowed? | ⬇️ |

Each company is ranked on every check. The score is the equal-weighted average of its percentile ranks.

## 🧹 Data problems I handled

| Problem | What I did |
|---|---|
| **Godrej Consumer** reported a FY24 loss after one-off Africa restructuring charges | Left FY24 out of cash conversion, accruals and ROE |
| **Nestlé India** had a gap between Dec 2022 and Mar 2025 | Ignored that receivables comparison |
| **Varun Beverages** showed a P/E of 147.8, against about 41 elsewhere | Calculated P/E from price and four quarters of diluted EPS |

## 🏢 Companies covered

`HINDUNILVR` `NESTLEIND` `BRITANNIA` `DABUR` `MARICO` `GODREJCP` `COLPAL` `TATACONSUM` `VBL` `EMAMILTD` `JYOTHYLAB` `PGHH` `GILLETTE` `BAJAJCON` `LTFOODS`

ITC is excluded because its diversified businesses make peer comparison less meaningful.

## 🚀 Run it

```bash
pip install yfinance pandas matplotlib
```

Open the notebook in Jupyter and choose **Kernel → Restart & Run All**. Results can change between runs as prices and source data update.

## ⚠️ Limitations

- Yahoo Finance data, only spot-checked
- Few years of history, with differing year-ends
- Cash conversion and accruals both measure cash, so cash carries extra weight
- Scores are relative to these companies only
- P/E reflects today's price and expected growth; the score looks backwards
- Where total profit was missing, profit attributable to owners was used

---

*AI assistance was used for code and explanations.*
