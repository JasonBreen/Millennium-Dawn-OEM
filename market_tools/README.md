# Export the Indian market history

In a fresh 2000 campaign, open **Decisions → Indian stock exchanges** from January 3. Select a basket or an Infosys listing, choose a quantity, then buy or sell. Both Infosys listings use the same holdings. The desk shows holdings in lots of 200,000 units. Weekend orders settle at the next Monday opening quote.

The pilot uses illustrative dollar quotes. January 10 supplies the last quote change in the sample. Trading, settlement, and weekly archiving continue at those prices.

After the first Saturday archive, select **Latest week** to see the Friday close and weekly percentage change. Select **Export history** to write all completed weeks for the current campaign. Find the file named `md_indian_market` with its game-generated extension under the HOI4 user folder. Use the file from the desired campaign before exporting another.

From the mod folder, run the converter with Python 3.10 or newer. It uses the standard library.

```sh
python market_tools/export_market_history.py "path/to/md_indian_market.log" "market-history.csv"
```

The CSV has one row for each exchange basket and one for Infosys in weeks when a portfolio held the shares. The return column is in percentage points. A value of 10 means a 10% gain.
