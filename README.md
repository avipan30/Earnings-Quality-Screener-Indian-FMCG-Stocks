Earnings Quality Screener: Indian FMCG Stocks

Are reported profits backed by cash, and what is the market paying for them?

This project compares 15 listed Indian FMCG companies on earnings quality and sets the results against their price-to-earnings (P/E) ratios. It is a screen to decide which companies deserve closer research, not a buy or sell recommendation.

Status: In progress

Companies

HINDUNILVR, NESTLEIND, BRITANNIA, DABUR, MARICO, GODREJCP, COLPAL, TATACONSUM, VBL, EMAMILTD, JYOTHYLAB, PGHH, GILLETTE, BAJAJCON, LTFOODS

ITC is excluded because its diversified businesses make peer comparison less meaningful.

Method
Fetch annual financial statements with yfinance.
Clean the data with Pandas and store it in SQLite (fmcg.db).
Calculate five ratios for each year and average them for each company.
Rank companies on each ratio. The score is the equal-weighted average of percentile ranks, out of 100.
Compare the score with P/E.
Ratio	Question	Better when
Operating cash flow / net profit	Is profit turning into cash?	Higher
Receivables growth minus revenue growth	Are receivables growing faster than sales?	Lower
(Net profit - operating cash flow) / total assets	How much profit is not backed by cash?	Lower
Return on equity	How well is shareholders' money used?	Higher
Debt / equity	How much does the company borrow?	Lower
Data adjustments
Godrej Consumer, FY24: excluded from cash conversion, accruals and return on equity because one-off charges from its Africa restructuring caused a loss.
Nestle India: the receivables comparison across the missing period (Dec 2022 to Mar 2025) is ignored, so its receivables measure rests on limited data.
P/E: calculated as current price divided by the sum of the latest four quarters of diluted EPS, after the data feed showed 147.8 for Varun Beverages against about 41 from other sources.
Limitations
Data comes from Yahoo Finance and was only spot-checked.
Only a few years of data are available, and year-ends differ across companies.
Cash conversion and accruals both measure cash backing, so cash carries extra weight.
Scores are relative to this group of companies only.
P/E reflects today's price and expected growth; the score uses past data.
Where total profit was missing, profit attributable to owners was used.
How to run
pip install yfinance pandas matplotlib

Open the notebook in Jupyter and choose Kernel > Restart & Run All. Results can change between runs as prices and source data update.

Tools

Python, Pandas, SQLite, yfinance, Jupyter, Matplotlib

AI assistance was used for code and explanations.
