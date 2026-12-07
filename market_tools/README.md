# Export the Indian market history

In a fresh 2000 campaign, open **Decisions → Indian stock exchanges** from January 3. Select a basket or an Infosys listing, choose a quantity, then buy or sell. Both Infosys listings use the same holdings. The desk shows holdings in lots of 200,000 units. Weekend orders settle at the next Monday opening quote.

Each January trading week opens at Monday's historical quotes before queued orders settle. Friday afternoon brings the closing quotes, and Saturday archives the completed week. There are four January archives, ending on January 7, 14, 21, and 28. Monday, January 31 opens the next week. The desk publishes the January 31 close that afternoon and holds those quotes until more history is available.

After the first Saturday archive, select **Latest week** to see the Friday close and weekly percentage change. Select **Export history** to write all completed weeks for the current campaign. Open `logs/variable_dumps/` inside the HOI4 user folder and find the `md_indian_market` log. Convert it before exporting another campaign.

From the mod folder, run the converter with Python 3.10 or newer. It uses the standard library.

```sh
python market_tools/export_market_history.py "path/to/md_indian_market.log" "market-history.csv"
```

The CSV has one row for each exchange basket and one for Infosys in weeks when a portfolio held the shares. The return column is in percentage points. A value of 10 means a 10% gain.

## Historical observations

The Mumbai basket follows the BSE SENSEX. The NSE basket follows the S&P CNX Nifty. Each game basket unit represents one rupee per index point. Infosys uses the unadjusted price of one ordinary share from NSE's `INFOSYSTCH`, series `EQ`, for both listings. The December 30 close was the last trading close of 1999. [NSE year-end benchmark levels, Table 5](https://nsearchives.nseindia.com/web/sites/default/files/inline-files/ismr1999ch4a.pdf) · [SEBI year-end trading calendar](https://www.sebi.gov.in/sebi_data/commondocs/ar9900_p.pdf)

| Observation | SENSEX points | Nifty points | Infosys INR per share | INR per USD | Infosys source |
| --- | ---: | ---: | ---: | ---: | --- |
| December 30, 1999 close | 5,005.82 | 1,480.45 | 14,467.75 | 43.55 | [NSE trading file](https://nsearchives.nseindia.com/content/historical/EQUITIES/1999/DEC/cm30DEC1999bhav.csv.zip) |
| January 3, 2000 open | 5,209.54 | 1,482.15 | 15,625.00 | 43.55 | [NSE trading file](https://nsearchives.nseindia.com/content/historical/EQUITIES/2000/JAN/cm03JAN2000bhav.csv.zip) |
| January 7, 2000 close | 5,414.48 | 1,613.30 | 13,125.50 | 43.55 | [NSE trading file](https://nsearchives.nseindia.com/content/historical/EQUITIES/2000/JAN/cm07JAN2000bhav.csv.zip) |
| January 10, 2000 open | 5,617.59 | 1,615.65 | 13,125.50 | 43.55 | [NSE trading file](https://nsearchives.nseindia.com/content/historical/EQUITIES/2000/JAN/cm10JAN2000bhav.csv.zip) |
| January 14, 2000 close | 5,471.27 | 1,622.75 | 12,176.40 | 43.55 | [NSE trading file](https://nsearchives.nseindia.com/content/historical/EQUITIES/2000/JAN/cm14JAN2000bhav.csv.zip) |
| January 17, 2000 open | 5,617.70 | 1,623.50 | 12,200.00 | 43.55 | [NSE trading file](https://nsearchives.nseindia.com/content/historical/EQUITIES/2000/JAN/cm17JAN2000bhav.csv.zip) |
| January 21, 2000 close | 5,423.05 | 1,620.60 | 13,420.20 | 43.60 | [NSE trading file](https://nsearchives.nseindia.com/content/historical/EQUITIES/2000/JAN/cm21JAN2000bhav.csv.zip) |
| January 24, 2000 open | 5,529.38 | 1,623.05 | 13,600.00 | 43.62 | [NSE trading file](https://nsearchives.nseindia.com/content/historical/EQUITIES/2000/JAN/cm24JAN2000bhav.csv.zip) |
| January 27, 2000 split open | n/a | n/a | 7,570.00 | 43.63 | [NSE trading file](https://nsearchives.nseindia.com/content/historical/EQUITIES/2000/JAN/cm27JAN2000bhav.csv.zip) |
| January 28, 2000 close | 5,335.80 | 1,599.10 | 7,611.55 | 43.65 | [NSE trading file](https://nsearchives.nseindia.com/content/historical/EQUITIES/2000/JAN/cm28JAN2000bhav.csv.zip) |
| January 31, 2000 open | 5,338.67 | 1,598.35 | 7,535.50 | 43.65 | [NSE trading file](https://nsearchives.nseindia.com/content/historical/EQUITIES/2000/JAN/cm31JAN2000bhav.csv.zip) |
| January 31, 2000 close | 5,205.29 | 1,546.20 | 7,221.70 | 43.65 | [NSE trading file](https://nsearchives.nseindia.com/content/historical/EQUITIES/2000/JAN/cm31JAN2000bhav.csv.zip) |

January index levels come from SEBI tables 15 and 17. Dollar quotes use the observation day's Federal Reserve rate and round to the nearest cent for display, execution, and export. January 17 uses the January 14 rate because the Fed published no rate for January 17. Weekly returns compare consecutive closes in local currency on the same share basis and round to three decimal places. [SEBI January bulletin](https://www.sebi.gov.in/sebi_data/attachdocs/1293437125945.pdf) · [Federal Reserve daily INR/USD series](https://www.federalreserve.gov/releases/h10/Hist/dat00_in.htm)

Infosys reported a two-for-one split and different start dates for trading the new shares on NSE and Mumbai. The NSE ordinary-share files used for the shared game quote still show ₹14,109.40 at the January 25 close and ₹7,570.00 at the January 27 open. The desk follows that observed price transition for both listings. At the January 27 open it doubles each portfolio's Infosys lots and halves the January 21 comparison price to ₹6,710.10. This gives a January 28 weekly return of +13.434%. The baskets keep their Monday quotes until Friday. [Infosys annual report, stock market data](https://www.infosys.com/investors/reports-filings/annual-report/annual/documents/infosys-ar-2k.pdf#page=175) · [NSE January 25 trading file](https://nsearchives.nseindia.com/content/historical/EQUITIES/2000/JAN/cm25JAN2000bhav.csv.zip) · [NSE January 27 trading file](https://nsearchives.nseindia.com/content/historical/EQUITIES/2000/JAN/cm27JAN2000bhav.csv.zip)

To replay the shared position, buy 1,000,000 Infosys shares through Mumbai after the Friday quote changes to $301.39. Queue a sale of 400,000 through NSE on Sunday, then save and reload. The Monday opening is also $301.39. The sale is worth $120,556,000 and leaves 600,000 shares. The Friday archive should show Mumbai at +8.164%, NSE at +8.974%, and one Infosys entry at −9.278%.
