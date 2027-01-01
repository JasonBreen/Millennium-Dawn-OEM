# MD Markets Wire terminal

For private company financing, see [Venture capital in OEM](venture-capital.md).

From January 3 in a fresh 2000 campaign, open **Trade → Economy → World Markets**. The **Wire** map button and **Decisions → MD Markets Wire** also open the heatmap. Select a company, choose an order size of $10M, $50M, $250M, or $1B, then press **Buy**, **Sell**, or **Sell all**. The treasury settles in US dollars.

The global view shows 58 companies once each. The exchange filters show seven Nasdaq, eight New York, four London, three Frankfurt, five Paris, six Tokyo, three Hong Kong, one Seoul, 17 Mumbai, and 21 NSE companies. A share listed on both Indian exchanges has one executable quote and one portfolio position. The **Exchange desk** button opens the 14 basket tickets and history export. Players who want the rules without the data notes can read the [World Markets guide](../docs/src/content/tutorials/world-markets.md).

![Five exchanges grouped by sector in the running OEM campaign, week ending February 4, 2000](screenshots/global-february-04.png)

In-game exchange views: [Mumbai and Reliance](screenshots/mumbai-reliance.png) · [NSE and Infosys](screenshots/nse-infosys.png) · [Nasdaq and Apple Computer](screenshots/nasdaq-apple.png) · [London and HSBC](screenshots/london-hsbc.png) · [Tokyo and Sony](screenshots/tokyo-sony.png). [Global view for February 25](screenshots/global-february-25.png).

### Reading the heatmap

Sector and company areas use the historical company capitalizations in the [company catalogue](companies.csv). Each ticket shows its capitalization in US dollars and its observation date. Most dates fall in December 1999. Diageo's observation is from October 15. Areas stay fixed at those capitalizations. Small rectangles have hover details and are easier to select in the exchange view.

Color shows the signed percentage change between consecutive local-currency weekly closes. The opening week compares against the last 1999 close. A holiday uses the last local session of the week. Before the first weekend, tiles are neutral. Use **Earlier week**, **Latest week**, and **Later week** to browse the last eight completed weeks. The ticket shows the current executable dollar quote, the selected holding's value in millions of dollars, and its profit or loss against cost. The footer shows the selected company's close for the week on display.

The bundled [session data](company_sessions.csv) contain period opens and closes plus the exchange rate used for dollar settlement. NSE ordinary-share trading files supply the shared Indian prices. The London series use pence and the Federal Reserve's dollars-per-pound rate. Japanese prices use yen, and Indian prices use rupees per dollar. Missing US holiday FX observations use the preceding available rate. US prices are on the share basis traded in 2000. The New York series are the source's split-adjusted prices multiplied back to that basis by the splits the source lists, then set on the sixteenth-dollar grid the exchange quoted in: General Electric ×0.626, Exxon Mobil ×2, Wal-Mart ×3, IBM ×1.046, Citigroup ×0.1333, Bank of America ×2, Chase Manhattan ×1.5, and Chevron ×2. Five of the 656 restored prices land on a thirty-second or sixty-fourth instead. Yahoo files Chase Manhattan and Chevron under their successors' symbols, JPM and CVX. London HSBC and AstraZeneca series are rebased to their issuer-reported year-end price. Each catalogue entry links its capitalization and price sources. [NSE market review](https://nsearchives.nseindia.com/web/sites/default/files/inline-files/ismr1999ch4c.pdf) · [SEBI January bulletin](https://www.sebi.gov.in/sebi_data/attachdocs/1293437125945.pdf) · [Federal Reserve historical exchange rates](https://www.federalreserve.gov/releases/h10/hist/)

To rebuild the bundled game files after updating the tables, run `python market_tools/build_company_quotes.py` and `python market_tools/build_company_heatmap.py` from the checkout. `python market_tools/build_wire_chrome.py` redraws the window chrome, buttons, tabs, lamps and the black-text `md_wire_*` fonts. Both art scripts require Pillow with DDS/DXT1 writing support.

The **Exchange desk** shows its basket tiles on two pages, **Americas, Europe** and **Asia**. The two buttons above the tiles switch the page, and the directory, the archive row and the status lamps follow it. Each tile shows its latest weekly return and eight cells for the last eight weekly returns, oldest on the left, in the heatmap colors. Its directory shows each listing's executable dollar quote, holding value, and profit or loss in millions of dollars. The header totals the portfolio, its profit or loss, and the dividends received.

![The exchange desk after exporting all eight weeks, with the five February 25 basket closes](world-markets.png)

### Desk tabs and status bar

The left half of the desk is a five-tab sheet. The order ticket on the right stays in place on every tab.

- **Directory** lists the listings of the page on display with quote, holding value and profit or loss: seven baskets for the Americas and Europe, or seven baskets and the two Infosys listings for Asia.
- **Quote** shows the selected listing's profile, last quote, position, up to eight weekly closes, and your ownership of the company. **Quote page** on the heatmap ticket opens it for the selected company.
- **News wire** lists the last twelve market headlines: the weekly close of nine exchanges (the Nasdaq, London, Frankfurt, Paris, Tokyo, Hong Kong, Seoul, Mumbai and the NSE), the week's top gainer and decliner, trading halts, default shocks, crashes with their cause, contagion and floor, foreign stakes above 5%, and government defaults. **Your desk** below it logs your last four fills, queued orders, dividends, coupons, bond repayments and forced sales.
- **Movers** ranks the five best and five worst companies for the week on display. Select a row to open its quote page.
- **Bonds** lists twelve governments' bonds with coupon, yield, price, holding value and profit or loss. Select a row, set the size in the order ticket, then use the buttons under the list.

Both windows end in a status bar with the date, the trading session (open, Friday close, or weekend queue) and a lamp for each exchange: green open, amber weekend, red halted.

Weekend orders settle at the Monday opening quote. A basket order expires if its venue is closed on Monday. Both Indian listings also observe the January 26 Republic Day closure.

Each trading week opens at Monday's historical quotes before queued orders settle. Friday afternoon brings the closing quotes, and Saturday archives the completed week. The four February archives end on February 4, 11, 18, and 25. The first spans January 31 through February 4 and uses the January 28 close to calculate its return. The January 31 afternoon quote remains available for trading that week.

February 28 starts a new week. HOI4 advances directly from February 28 to March 1, so the desk publishes the historical February 29 close at the first March 1 daily tick. The week of February 28 archives on Saturday, March 4, with the February 29 close.

After the first Saturday archive, select **Latest week** to see the Friday close and weekly percentage change. Select **Export history** to write the retained weeks, up to the last eight, for the current campaign. Open `logs/variable_dumps/` inside the HOI4 user folder and find the `md_indian_market` log. Convert it before exporting another campaign.

From the mod folder, run the converter with Python 3.10 or newer. It uses the standard library.

```sh
python market_tools/export_market_history.py "path/to/md_indian_market.log" "market-history.csv"
```

The CSV has 15 rows per week, for the 14 baskets and Infosys. The last week adds one row for each other company you hold. The return column is in percentage points. A value of 10 means a 10% gain.

Orders are sized in dollars. A buy spends exactly $10M, $50M, $250M, or $1B and receives the whole shares that amount buys at 0.5% above the quote. A sell receives 0.5% below the quote, and a sell larger than the holding sells what is held. Holdings count in thousands of shares, and one holding is capped at two billion shares and at 49% of the company. Governments can't buy shares that the state or another government already holds.

An order for a company moves its quote by half a percent for each percent of the company it trades, up to 10%, and fills at the moved quote. Half of the move fades each week. Basket orders don't move quotes.

The treasury is kept in billions with three decimals, so it moves in whole millions of dollars. Buys are always whole millions. Sales and dividends credit whole millions and carry the remainder into the next credit. A buy needs the full order amount in the treasury, and an unfilled order shows how much more it needs.

## After February 2000

The historical quotes end with the February 29 close. From Monday, March 6, every quote moves once a week at the Monday open, before queued orders settle. Each exchange's home country sets its weekly return in percent:

- a drift of +0.05
- quarterly GDP growth divided by 13, at most ±1.5
- (stability − 0.5) × 0.2
- −0.3 while at war, and −1.5 while surrender progress is above 10%
- −1 while in sovereign default, plus a one-time −15 when the default begins
- two uniform draws of ±2.4 each, ±3.2 for Hong Kong, Seoul, Shanghai and Taipei, or ±3.7 for Mumbai and Sao Paulo

The NSE basket takes the Mumbai return plus two draws of ±0.5 each, so the two Indian baskets move closely but not identically. Companies, including Infosys, follow the rules in [Company fundamentals](#company-fundamentals). A week moves a listing between −35% and +20%, and no quote falls below $1 or rises above $1,000,000. Returns apply to the dollar quotes directly; exchange rates are no longer modeled. If a venue's home country no longer exists, the venue closes and its quotes stop moving.

Holdings pay 0.5% of their market value every 13 weekly archives. A government in sovereign default cannot buy, and at the next Monday open it sells every holding at 10% below market and loses its queued orders.

## Company fundamentals

Each company's weekly return starts from its venue's return and then applies its sector:

- Technology moves 1.4 times the venue return. Financials move 1.3 times. Consumer Staples and Utilities move 0.6 times. Other sectors move with the venue.
- Energy adds 0.6 times the week's percent change in the world oil price. Materials add 0.4 times the week's percent change in the world steel price. Each price change is capped at ±10%.
- Every company then adds two draws of ±3 each.

Five companies also respond to their corporate-history choices. Each route listed below adds or subtracts 0.1 percentage points a week for as long as the home country holds it. The total is capped at ±0.4.

| Company | Rewarded routes | Punished routes |
| --- | --- | --- |
| Microsoft | Cloud commitment, the OpenAI bet | Breakup, the Nokia double-down, defending the desktop |
| Intel | Performance per watt, the integrated platform | The frequency race, the internal process rescue |
| Apple Computer | Retail stores, the carrier launch, the curated store, services, own silicon | Keeping the Macintosh first |
| Sony | The image-sensor pivot, one group strategy | The Cell architecture, proprietary formats |
| IBM | The services pivot, selling the personal computer unit, buying Red Hat | Keeping the hardware focus, keeping the personal computer unit, the Watson wager, building its own cloud |

The routes follow what investors rewarded or punished after the real decisions. The historical route is not always the rewarded one: Intel's frequency race and Sony's Cell console both cost shareholders.

## The dot-com bust

In the first simulated week, the United States receives the March 10 Nasdaq peak and chooses how the Federal Reserve answers it. The answer sets a weekly fall, the total points to lose, and a recovery afterward. The fall and the total are drawn inside the bands below, so the floor is not known in advance:

| Answer | Weekly fall | Total | Recovery | Cost |
| --- | ---: | ---: | --- | --- |
| Keep raising rates on schedule (historical) | 0.7 to 1.1 | 90 to 130 | +0.5 a week for 52 weeks | none |
| Pause and signal cheaper money | 0.45 to 0.75 | 60 to 100 | +0.3 a week for 26 weeks | Easy Money for two years: +3% consumer goods, +2% stability |
| Tighten hard and end the mania now | 2 to 3 | 45 to 75 | +0.4 a week for 52 weeks | −3% stability |

The fall and the recovery are added to the Nasdaq venue return, so Nasdaq technology companies take 1.4 times as much through their sector beta. Technology and Communication Services companies on other exchanges add the same points once. When the total is spent, the United States learns that technology shares have found a floor and chooses how the recovery runs: leave it alone, cut rates for a recovery 50% faster and 15 more points of bubble pressure in New York, or clean up the accounting first for 13 more weeks at the same pace. The recovery begins the following week. If the United States does not exist in the first simulated week, there is no bust.

## Crashes

From March 6, 2000, an exchange can crash. A crash is a total of points to lose and a weekly pace, like the dot-com bust. After the first week, each week has a 12% chance to be a panic, when every crash runs at triple pace, and a 20% chance to be a rally, when it wins back three quarters of a week's pace and then has to lose it again. Most crashes start from the state of the campaign:

| Cause | When it starts | Points | Pace | Share passed to other exchanges |
| --- | --- | ---: | ---: | ---: |
| Bubble | Bubble pressure passes 50, then a weekly roll | 22 to 59 | 4 | By exchange, below |
| Credit crisis | The United States gets its light, medium or severe Great Recession spirit | 22 / 47 / 78 | 3 / 4 / 5 | 95% |
| Terror attack | The September 11 plot succeeds. New York also closes for a week | 16 | 8 | 100% |
| Pandemic | 50 days after the COVID outbreak | 34 | 7 | 100% |
| Default | The home country defaults, on top of the one-time −15 | 12 | 4 | By exchange |
| Invasion | The home country's surrender progress passes 10% | 35 | 5 | By exchange |
| War between two exchange countries | The first week of the war, on both exchanges | 18 | 6 | By exchange |
| Stock Market Crash event | The home country gets the random economic event | 15 | 5 | none |
| European debt crisis | The crisis begins, on Frankfurt | 26 | 2 | 50% |
| Leaving the European Union | A home country gives up its membership | 14 | 7 | By exchange |

With the **Historical Market Shocks** game rule on Historical, the default, four shocks that nothing in a campaign causes arrive on their dates:

| Shock | Date | Exchange | Points | Pace | Share passed to other exchanges |
| --- | --- | --- | ---: | ---: | ---: |
| Flash crash | May 2010 | Nasdaq | 9 | 9 | 35% |
| Tohoku earthquake | March 2011 | Tokyo | 16 | 8 | 15% |
| Chinese stock bubble | June 2015 | Shanghai | 30 | 5 | 20% |
| Rate shock | January 2022 | Nasdaq | 25 | 1.2 | 70% |

The Nasdaq and the New York Stock Exchange pass on 60% of their own crashes. London, Tokyo, Frankfurt, Paris and Hong Kong pass on 25%. Mumbai, Seoul, Toronto, Sao Paulo, Shanghai and Taipei pass on 10%. A government that hosts two exchanges takes any shock except a bubble on both in full, and answers it once. That is the United States in New York, and China with Shanghai and a Hong Kong it still governs. Capital controls halve what an exchange receives. Contagion never triggers more contagion, and a new shock replaces a running crash only if it is deeper.

The totals are set against peak-to-trough falls in the same benchmarks, from Yahoo Finance daily closes. The 2007 to 2009 credit crisis took 47% to 61% off them, and a severe crisis here takes about 54%. The 2020 pandemic took 18% to 35%, and takes about 30% here.

**Bubble pressure** runs from 0 to 100 for each exchange. It climbs with a long run of gains, Fast Growth, an Economic Boom, Easy Money and the Stock Market Boom event, and falls in a recession. Above 50, shares gain an extra 0.15 points a week, and each week the bubble has a 0.1% chance to burst for every point over 50. New York builds no pressure until the dot-com arc ends. World Markets Policy shows the pressure on your own exchange.

When the points are spent, the exchange wins back 60% of them over 52 weeks. After a terror attack, a pandemic, a flash crash or a natural disaster it wins back 90% over 20 weeks.

The country where a bubble, terror or war crash starts chooses how to answer it: spend 1% of GDP to cut the rest of the fall by 40%, let it run for a stronger recovery, or shut the exchange for two weeks. Its economy takes a Market Slump for 180 days, or Market Crash Fallout for 365 days when more than 35 points remain. If a deep crash is left to run, its economic cycle also drops one level, at most once a year. Countries that catch more than 10 points of contagion take the spirit or pay 0.4% of GDP to guarantee their banks. The credit crisis and the pandemic add no spirits here, because their own events already hit the economy.

Every other crash asks the home government a shorter question: spend 0.5% of GDP on shares to cut the rest of the fall by 30%, let prices find their level, or shut the exchange for two weeks and cut the rest by 15%.

The effects are in `common/scripted_effects/01_world_market_crash.txt`.

## Foreign stakes

Your ownership of a company is your shares divided by its share count. The generator works out the share count from the sourced market cap in `companies.csv` and the 1999 closing quote. From March 6, 2000, each Monday checks every stake a country holds in a company listed in another country:

| Stake | What happens |
| --- | --- |
| 5% | The news wire names the holder |
| 10% | The home government reviews the stake |
| 25%, approved | The holder has a board seat |
| 49% | No more buying |

The home government has three rulings. It reviews one stake at a time, and a review with no ruling lapses after 60 days and starts again.

- **Welcome the investment.** The holder's opinion of the home country rises 15. Every 13 weeks the holder gains 0.25 points of influence for a stake above 10%, or 1 point above 25%.
- **Cap the holding.** The holder keeps its shares and dividends, earns no influence, and can't buy more until it sells the whole position.
- **Order them to sell.** The holder sells down to 4.9% at the market price, and the share price then falls 8%. The holder's opinion falls 25, and it can't buy more until it sells the rest.

War between the holder and the home country freezes every share the holder has on that country's exchanges, baskets included. Frozen shares can't be traded, pay no dividends, and are left out of a default's forced sale. Peace releases them. Until then, the home government can use **Seize Enemy Shareholdings** (25 political power) to take them all and collect half their market value. Each victim's opinion of it falls 50.

The effects are in `common/scripted_effects/01_world_market_stakes.txt`.

## Short selling

**Sell short** in the order ticket borrows shares and sells them at 0.5% below the quote. You post half the order as collateral, and the broker keeps the sale proceeds until you cover. **Cover** buys back one order's worth at 0.5% above the quote, and **Cover all** closes the short. You get back the proceeds and the collateral, less the cost of the shares.

- **Costs.** Every Monday the borrow fee takes 0.06% of the short's value (3% a year) from the collateral. Every 13 weeks a dividend takes 0.5%.
- **Forced cover.** On a Monday when the loss passes 80% of the remaining collateral, the broker closes the short. You never lose more than the collateral. War with the exchange's home country, your own default, or the end of the home country also closes it.
- **Limits.** One short is capped at 10% of the company and two billion shares. You can't hold a listing and short it at the same time. Nobody lends shares into a fall that is already announced: a listing can't be shorted while its exchange is in a crash, and Nasdaq, technology and communication listings can't be shorted during the dot-com bust. Shorts trade Monday to Friday and never queue.
- **Bans.** A home government whose exchange lost more than 7% in a week can use **Ban Short Selling** (25 political power, again after 180 days). It blocks new shorts for 90 days and gives that government 1% stability. It doesn't slow the fall or close open shorts.

An AI government with cash to spare shorts the basket of the most overheated foreign exchange once its bubble pressure passes 75, one short per exchange, and covers when the pressure falls below 50. The effects are in `common/scripted_effects/01_world_market_shorts.txt`.

## Government bonds

The **Bonds** tab trades ten-year bonds of the United States, Japan, Germany, the United Kingdom, France, Italy, Greece, Russia, China, India, Brazil and Argentina.

- **Coupon.** Fixed at the issuer's interest rate when the bond is issued, earned weekly on face value, and paid every 13 weeks.
- **Yield.** The issuer's current interest rate, plus or minus up to 0.1 points drawn each Monday. A default adds 10 points while it lasts.
- **Price.** `100 × (coupon + s) / (yield + s)`, where `s` is 100 divided by the years left. A new ten-year bond uses 10, so a 12% bond is worth about 73 when its yield reaches 20%. The price closes on 100 as the bond matures.
- **Maturity.** Each issue runs ten years. The first twelve mature one after another between 2002 and 2010. Every holder is repaid face value, and a new ten-year issue opens at the current yield.
- **Default.** Trading stops when an issuer defaults. On Monday every holding loses 70% of its face value. After that you can sell but not buy, and the bonds earn nothing until the default ends. If the issuer stops existing, the bonds are worthless.
- **Limits.** You can hold up to 5% of an issuer's debt. You can't buy your own bonds. War with the issuer freezes them. Your own default sells the rest 10% below the price.

Buying lends the issuer cash: the price you pay goes to its treasury, and the face value is added to its debt. Selling passes the bond to other investors and leaves the issuer's books alone. About a third of the time, an AI government with cash to spare buys bonds instead of shares, up to 0.5% of its GDP, or 5% for a wealth fund. The effects are in `common/scripted_effects/01_world_market_bonds.txt`.

## AI governments

From March 6, 2000, nineteen AI governments trade through the same orders, limits and rulings as a player: the eleven that host an exchange, plus Saudi Arabia, the UAE, Kuwait, Qatar, Norway, Singapore, Switzerland and Russia as wealth funds. Each trades once every four weeks, a quarter of them each Monday.

- **Buying** needs a treasury above 2% of GDP, no high deficit, and no default or bankruptcy mission. An exchange home orders 0.05% of its GDP and stops at a portfolio of 1% of GDP. A wealth fund orders 0.25% and stops at 10%. An order is between $10M and $1B, and at most 1% of the company's value.
- **Choosing** takes the larger of two random listed companies, with a 60% chance to buy the last pick again. Companies worth less than $1B are passed over. That is how an AI ends up with a stake large enough to review.
- **Crashes** stop exchange homes from buying and double wealth fund orders.
- **Selling** starts when the treasury falls below 0.5% of GDP, or when a crash meets a high deficit. The AI then sells its most valuable holding on an open exchange. A government on the bankruptcy mission sells one every week.

The effects are in `common/scripted_effects/01_world_market_ai.txt`.

## Government levers

From March 2000, each venue's home country gets **Decisions → World Markets Policy**. India governs Mumbai and NSE. The United States governs the Nasdaq and the New York Stock Exchange. China governs Shanghai. Hong Kong governs its exchange once released, and China until then.

- **Capital controls** (50 political power) bar other countries from buying on your exchanges. Your exchanges' weekly noise halves, and their weekly return drops 0.2 points while the controls last. They can be lifted after 90 days. Each week an exchange takes its controls from its current home country, so a newly released Hong Kong starts without China's.
- **Raise margin requirements** (50 political power) opens when bubble pressure on your exchange passes 35. A government with two exchanges watches the more overheated one. For 180 days, pressure falls 1 point a week faster and the weekly return drops 0.1 points.
- **Support the exchange** (0.5% of GDP) opens in the week after one of your exchanges loses more than 7%. Next week that exchange loses at most 2%, as with Hong Kong's August 1998 intervention. During a crash, half of the loss you prevent comes back in later weeks.
- **Halt trading** (25 political power) opens on the same condition. The exchange closes for the next week, so prices hold and orders are refused. A crash waits and resumes when trading does.
- **State share sales** (25 political power, every 180 days) place up to 10 points of a government stake at the current quote. Proceeds are the tranche times the company's current market cap, which is the 1999 cap scaled by the quote. The share price falls 3% on each sale.

| Company | Seller | Stake at end-1999 |
| --- | --- | ---: |
| State Bank of India | India (held by the Reserve Bank) | 59.73% |
| BHEL | India | 67.72% |
| Hindustan Petroleum | India | 51% |
| NTT | Japan | 53.15% |
| Deutsche Telekom | Germany | 65% |
| France Telecom | France | 63.2% |
| China Telecom (Hong Kong) | China | 75.03% |
| Korea Telecom | Korea | 58.99% |

The stakes are in the `state_stake` column of [companies.csv](companies.csv), with a source for each. Hindustan Petroleum's figure is rounded in every source found. The sale decisions name their company's asset ID, so a renumbering must update `common/decisions/01_world_market_decisions.txt`.

## International baskets

Nasdaq follows the Nasdaq Composite at $0.01 per index point. London follows the FTSE 100 at £0.01 per point. Tokyo follows the Nikkei 225 at ¥1 per point. Frankfurt follows the DAX and Paris the CAC 40, each at €0.01 per point. Hong Kong follows the Hang Seng at HK$0.10 per point. Seoul follows the KOSPI at ₩100 per point. New York follows the Dow Jones Industrial Average at $0.01 per point. Toronto follows the TSE 300 at C$0.01 per point. Sao Paulo follows the Bovespa index at R$0.01 per point. Shanghai follows the SSE Composite at ¥1 per point. Taipei follows the TAIEX at NT$1 per point. These are game exchange baskets. The percentage return uses the benchmark in its local currency. The executable USD quote uses the dated foreign exchange rate. The ledger records the actual local session date, index points, FX rate and resulting quote for each observation. [Bundled observations](international_baskets.csv)

Weeks open at the first available local session. Friday's mark uses the week's last local close, including Tokyo's Thursday close on February 10. A closed venue keeps its last quote visible and rejects weekday orders. Holiday Mondays expire queued orders before the exchange reopens. The twelve international series cover January and February 2000. The grid retains the date of its last complete historical week. [Nasdaq Composite history](https://finance.yahoo.com/quote/%5EIXIC/history/) · [FTSE 100 history](https://finance.yahoo.com/quote/%5EFTSE/history/) · [Nikkei 225 history](https://finance.yahoo.com/quote/%5EN225/history/)

The London, Frankfurt and Paris FX columns are USD per GBP or EUR. Tokyo, Hong Kong, Seoul, Toronto, Sao Paulo, Shanghai and Taipei use local units per USD. When a US holiday interrupts the FX series, the ledger uses the last published rate. The Fed's printed Taiwan rate for February 1, 2000, 31.75, sits a full dollar from the days on either side, so the ledger uses the preceding published rate, 30.75. [Federal Reserve GBP](https://www.federalreserve.gov/releases/h10/Hist/dat00_uk.htm) · [Federal Reserve JPY](https://www.federalreserve.gov/releases/h10/Hist/dat00_ja.htm) · [1999 year-end rates](https://www.federalreserve.gov/releases/h10/20000103/h10.htm) · [Federal Reserve EUR](https://www.federalreserve.gov/releases/h10/Hist/dat00_eu.htm) · [Federal Reserve HKD](https://www.federalreserve.gov/releases/h10/Hist/dat00_hk.htm) · [Federal Reserve KRW](https://www.federalreserve.gov/releases/h10/Hist/dat00_ko.htm)

## Frankfurt, Paris, Hong Kong and Seoul

Each venue takes its weekly signal from its home country: Germany for Frankfurt, France for Paris, Hong Kong for Hong Kong (China when Hong Kong does not exist), and Korea for Seoul. Hong Kong and Seoul draw wider weekly noise than Frankfurt and Paris.

Every company row comes from a dated daily source, and the 1999 close comes from the company's own report or the exchange's fact book where Yahoo's series starts later. A company without a sourced 1999 close or a sourced cap is left out rather than estimated. That drops Siemens, Deutsche Bank, SAP, Alcatel, AXA, Vivendi, SK Telecom, KEPCO, POSCO and Hyundai Motor for now.

A few sessions have a close but no sourced open. The desk then shows the prior close until the next sourced open. Deutsche Telekom and Allianz have no sourced opens for January 3 to 5, so they first move on January 6. Hong Kong's three companies have no January 3 session, so they first move on January 4. Seoul opened a day late, on January 4, after the millennium holiday.

Hong Kong closed on February 4 and 7 for Lunar New Year, and Seoul on February 4 for Seollal. Frankfurt and Paris traded every weekday. [Holiday ledger](exchange_holidays.csv)

Some prices are on a later share basis in their source and are restored to the 2000 basis: TotalFina ×4, Carrefour ×2, L'Oréal ×10, and LVMH ×5. Deutsche Telekom's and L'Oréal's caps are computed as the 1999 close times the shares outstanding. DaimlerChrysler's source series carries a later adjustment the source doesn't list, so it is rebased to the €77.00 year-end close in the company's 1999 annual report, and its cap is that close times the 1,003.3 million shares the report gives. [DaimlerChrysler annual report 1999](https://www.annualreports.com/HostedData/AnnualReportArchive/d/NYSE_DAI_1999.pdf#page=33) [DAX history](https://finance.yahoo.com/quote/%5EGDAXI/history/) · [CAC 40 history](https://finance.yahoo.com/quote/%5EFCHI/history/) · [Hang Seng history](https://finance.yahoo.com/quote/%5EHSI/history/) · [KOSPI history](https://finance.yahoo.com/quote/%5EKS11/history/) · [HKEx Fact Book 1999](https://www.hkex.com.hk/-/media/HKEX-Market/Market-Data/Statistics/Consolidated-Reports/HKEX-Fact-Book/HKEx-Fact-Book-1999/FB_1999.pdf)

## New York, Toronto, Sao Paulo, Shanghai and Taipei

The United States is home to the New York Stock Exchange as well as the Nasdaq, Canada to Toronto, Brazil to Sao Paulo, China to Shanghai and Taiwan to Taipei. New York lists eight companies, with caps from the same December 23, 1999 list as the Nasdaq companies. The other four trade as baskets only, because no company on them has both a sourced cap and a sourced 1999 close yet. The dot-com bust falls on the Nasdaq and on technology and communication shares. The New York Stock Exchange takes it only through IBM and through contagion.

New York closed on January 17 and February 21. Toronto, Shanghai and Taipei closed on January 3. Sao Paulo closed on January 25. Shanghai closed from January 31 to February 11 for the Spring Festival, so two weeks show no change. Taipei closed on February 2 to 4, February 7 and 8, and February 28. [Holiday ledger](exchange_holidays.csv)

Moscow is left out. No reachable source carries daily RTS index levels for early 2000, and an estimated series is not used.

[Dow Jones history](https://finance.yahoo.com/quote/%5EDJI/history/) · [TSE 300 history](https://finance.yahoo.com/quote/%5EGSPTSE/history/) · [Bovespa history](https://finance.yahoo.com/quote/%5EBVSP/history/) · [SSE Composite history](https://finance.yahoo.com/quote/000001.SS/history/) · [TAIEX history](https://finance.yahoo.com/quote/%5ETWII/history/) · [Federal Reserve CAD](https://www.federalreserve.gov/releases/h10/Hist/dat00_ca.htm) · [Federal Reserve BRL](https://www.federalreserve.gov/releases/h10/Hist/dat00_bz.htm) · [Federal Reserve CNY](https://www.federalreserve.gov/releases/h10/Hist/dat00_ch.htm) · [Federal Reserve TWD](https://www.federalreserve.gov/releases/h10/Hist/dat00_ta.htm)

## Indian historical observations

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
| February 4, 2000 close | 5,313.59 | 1,599.75 | 7,896.95 | 43.65 | [NSE trading file](https://nsearchives.nseindia.com/content/historical/EQUITIES/2000/FEB/cm04FEB2000bhav.csv.zip) |
| February 7, 2000 open | 5,431.55 | 1,599.80 | 7,899.00 | 43.64 | [NSE trading file](https://nsearchives.nseindia.com/content/historical/EQUITIES/2000/FEB/cm07FEB2000bhav.csv.zip) |
| February 11, 2000 close | 5,933.56 | 1,756.00 | 9,945.75 | 43.65 | [NSE trading file](https://nsearchives.nseindia.com/content/historical/EQUITIES/2000/FEB/cm11FEB2000bhav.csv.zip) |
| February 14, 2000 open | 6,130.23 | 1,777.75 | 10,741.45 | 43.65 | [NSE trading file](https://nsearchives.nseindia.com/content/historical/EQUITIES/2000/FEB/cm14FEB2000bhav.csv.zip) |
| February 18, 2000 close | 5,721.65 | 1,717.80 | 9,864.60 | 43.68 | [NSE trading file](https://nsearchives.nseindia.com/content/historical/EQUITIES/2000/FEB/cm18FEB2000bhav.csv.zip) |
| February 21, 2000 open | 5,874.25 | 1,719.55 | 9,850.00 | 43.68 | [NSE trading file](https://nsearchives.nseindia.com/content/historical/EQUITIES/2000/FEB/cm21FEB2000bhav.csv.zip) |
| February 25, 2000 close | 5,623.08 | 1,710.45 | 8,987.20 | 43.65 | [NSE trading file](https://nsearchives.nseindia.com/content/historical/EQUITIES/2000/FEB/cm25FEB2000bhav.csv.zip) |
| February 28, 2000 open | 5,737.53 | 1,711.15 | 8,900.00 | 43.68 | [NSE trading file](https://nsearchives.nseindia.com/content/historical/EQUITIES/2000/FEB/cm28FEB2000bhav.csv.zip) |
| February 29, 2000 close | 5,446.98 | 1,654.80 | 8,779.40 | 43.65 | [NSE trading file](https://nsearchives.nseindia.com/content/historical/EQUITIES/2000/FEB/cm29FEB2000bhav.csv.zip) |

January index levels come from SEBI tables 15 and 17. Dollar quotes use the observation day's Federal Reserve rate and round to the nearest cent for display, execution, and export. January 17 uses the January 14 rate because the Fed published no rate for January 17. Weekly returns compare consecutive closes in local currency on the same share basis and round to three decimal places. [SEBI January bulletin](https://www.sebi.gov.in/sebi_data/attachdocs/1293437125945.pdf) · [Federal Reserve daily INR/USD series](https://www.federalreserve.gov/releases/h10/Hist/dat00_in.htm)

February index levels come from BSE's daily SENSEX file and NSE Indices' Nifty 50 price history. The February 21 opening uses the February 18 exchange rate of ₹43.68 per dollar because the Fed published no rate on February 21. Infosys continues on the post-split share basis introduced in January. [BSE SENSEX daily CSV](https://api.bseindia.com/BseIndiaAPI/api/ProduceCSVForDate/w?strIndex=SENSEX&dtFromDate=28%2F01%2F2000&dtToDate=29%2F02%2F2000&period=D) · [Nifty historical index data](https://www.niftyindices.com/reports/historical-data) · [Federal Reserve daily rates](https://www.federalreserve.gov/releases/h10/Hist/dat00_in.htm)

Infosys reported a two-for-one split and different start dates for trading the new shares on NSE and Mumbai. The NSE ordinary-share files used for the shared game quote still show ₹14,109.40 at the January 25 close and ₹7,570.00 at the January 27 open. The desk follows that observed price transition for both listings. At the January 27 open it doubles each portfolio's Infosys shares and halves the January 21 comparison price to ₹6,710.10. This gives a January 28 weekly return of +13.434%. The baskets keep their Monday quotes until Friday. [Infosys annual report, stock market data](https://www.infosys.com/investors/reports-filings/annual-report/annual/documents/infosys-ar-2k.pdf#page=175) · [NSE January 25 trading file](https://nsearchives.nseindia.com/content/historical/EQUITIES/2000/JAN/cm25JAN2000bhav.csv.zip) · [NSE January 27 trading file](https://nsearchives.nseindia.com/content/historical/EQUITIES/2000/JAN/cm27JAN2000bhav.csv.zip)

To replay the shared position, buy $250M of Infosys through Mumbai after the Friday quote changes to $301.39. The fill is about 825.4k shares at $302.90. Queue a $50M sale through NSE on Sunday, then save and reload. The Monday opening is also $301.39, so the sale is about 165.9k shares for about $49.7M, of which $49M posts to the treasury. The Saturday archive should show Mumbai at +8.164%, NSE at +8.974%, and Infosys at −9.278%.
