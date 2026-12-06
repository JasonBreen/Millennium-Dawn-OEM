# Export the Indian market history

In a fresh 2000 campaign, open **Decisions → Indian stock exchanges** from January 3. Select a basket or an Infosys listing, choose a quantity, then buy or sell. Both Infosys listings use the same holdings. The desk shows holdings in lots of 200,000 units. Weekend orders settle at the next Monday opening quote.

The January 3 opening sets the week's trading quotes. The desk publishes the January 7 closing prices on Friday afternoon in game time and archives them on Saturday. On January 10 it applies the next opening prices before filling queued orders. The pilot holds those last prices for subsequent trading and archives.

After the first Saturday archive, select **Latest week** to see the Friday close and weekly percentage change. Select **Export history** to write all completed weeks for the current campaign. Open `logs/variable_dumps/` inside the HOI4 user folder and find the `md_indian_market` log. Convert it before exporting another campaign.

From the mod folder, run the converter with Python 3.10 or newer. It uses the standard library.

```sh
python market_tools/export_market_history.py "path/to/md_indian_market.log" "market-history.csv"
```

The CSV has one row for each exchange basket and one for Infosys in weeks when a portfolio held the shares. The return column is in percentage points. A value of 10 means a 10% gain.

## Historical observations

The Mumbai basket follows the BSE SENSEX. The NSE basket follows the S&P CNX Nifty. Each game basket unit represents one rupee per index point. Infosys uses the unadjusted price of one ordinary share from NSE's `INFOSYSTCH`, series `EQ`, for both listings. The December 30 close was the last trading close of 1999. [NSE year-end benchmark levels, Table 5](https://nsearchives.nseindia.com/web/sites/default/files/inline-files/ismr1999ch4a.pdf) · [SEBI year-end trading calendar](https://www.sebi.gov.in/sebi_data/commondocs/ar9900_p.pdf)

| Observation | SENSEX points | Nifty points | Infosys INR per share | Infosys source |
| --- | ---: | ---: | ---: | --- |
| December 30, 1999 close | 5,005.82 | 1,480.45 | 14,467.75 | [NSE trading file](https://nsearchives.nseindia.com/content/historical/EQUITIES/1999/DEC/cm30DEC1999bhav.csv.zip) |
| January 3, 2000 open | 5,209.54 | 1,482.15 | 15,625.00 | [NSE trading file](https://nsearchives.nseindia.com/content/historical/EQUITIES/2000/JAN/cm03JAN2000bhav.csv.zip) |
| January 7, 2000 close | 5,414.48 | 1,613.30 | 13,125.50 | [NSE trading file](https://nsearchives.nseindia.com/content/historical/EQUITIES/2000/JAN/cm07JAN2000bhav.csv.zip) |
| January 10, 2000 open | 5,617.59 | 1,615.65 | 13,125.50 | [NSE trading file](https://nsearchives.nseindia.com/content/historical/EQUITIES/2000/JAN/cm10JAN2000bhav.csv.zip) |

The January index opens and closes come from SEBI's January 2000 bulletin, tables 15 and 17. The Federal Reserve reports ₹43.55 per US dollar on all four observation dates. The game divides by 43.55 and rounds to the nearest US cent for display, execution, and export. Weekly percentage returns use the original unrounded local observations, measured from the previous trading week's close. [SEBI January bulletin](https://www.sebi.gov.in/sebi_data/attachdocs/1293437125945.pdf) · [Federal Reserve daily INR/USD series](https://fred.stlouisfed.org/data/DEXINUS)

To replay the shared position, buy 1,000,000 Infosys shares through Mumbai after the Friday quote changes to $301.39. Queue a sale of 400,000 through NSE on Sunday, then save and reload. The Monday opening is also $301.39. The sale is worth $120,556,000 and leaves 600,000 shares. The Friday archive should show Mumbai at +8.164%, NSE at +8.974%, and one Infosys entry at −9.278%.
