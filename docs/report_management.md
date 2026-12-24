# Management report: Olist marketplace, Jan 2017 to Aug 2018

All figures below are computed from the warehouse by `analysis/report_numbers.py`. Window: 2017-01 to 2018-08 (complete months).

**What this report cannot say.** The dataset has no product cost, so there is no gross margin,
no contribution and no profit anywhere in this report. Everything below is revenue, freight,
volume, service and retention. A margin analysis needs a cost feed that does not exist in this extract.

## Headline

- GMV (merchandise plus freight): **R$ 15,683,706.74** across 97,910 orders
- Merchandise revenue R$ 13,449,529.68; freight R$ 2,234,177.06 (16.6% of merchandise)
- Average order value: **R$ 160.18**
- Distinct customers: **94,707**; repeat-purchase rate 3.0%
- Average review score: **4.12** of 5
- Late deliveries: **6.8%** of delivered orders

## Growth

- First complete month (2017-01-01): R$ 136,943.46; last complete month (2018-08-01): R$ 996,973.51
- Peak month: 2017-11-01 with R$ 1,172,191.68
- The series is not a straight line: the monthly GMV range is R$ 136,943.46 to R$ 1,172,191.68.

## Where the revenue comes from

| State | Revenue | Share | Orders | Late rate |
| --- | ---: | ---: | ---: | ---: |
| SP | R$ 5,878,132.06 | 37.4% | 41,127 | 4.5% |
| RJ | R$ 2,115,667.56 | 13.4% | 12,698 | 12.1% |
| MG | R$ 1,843,074.43 | 11.7% | 11,496 | 4.6% |
| RS | R$ 877,290.59 | 5.6% | 5,417 | 6.1% |
| PR | R$ 794,196.61 | 5.0% | 4,983 | 4.0% |
| SC | R$ 608,023.70 | 3.9% | 3,600 | 8.2% |
| BA | R$ 606,908.66 | 3.9% | 3,344 | 12.2% |
| DF | R$ 351,327.21 | 2.2% | 2,121 | 5.7% |

The top three states carry **62.5%** of revenue. Concentration at that level is a logistics and inventory decision before it is a marketing one.

| Category | Revenue | Share | Orders | Avg review |
| --- | ---: | ---: | ---: | ---: |
| health_beauty | R$ 1,255,695.13 | 9.3% | 8,800 | 4.15 |
| watches_gifts | R$ 1,198,185.21 | 8.9% | 5,604 | 4.03 |
| bed_bath_table | R$ 1,035,964.06 | 7.7% | 9,399 | 3.91 |
| sports_leisure | R$ 979,740.92 | 7.3% | 7,673 | 4.12 |
| computers_accessories | R$ 904,322.02 | 6.7% | 6,654 | 3.95 |
| furniture_decor | R$ 727,465.05 | 5.4% | 6,425 | 3.92 |
| housewares | R$ 626,825.80 | 4.7% | 5,847 | 4.07 |
| cool_stuff | R$ 620,770.49 | 4.6% | 3,616 | 4.16 |

The five largest categories carry **39.8%** of revenue.

## Service: the delivery promise

- Weighted average review when a delivery was late: **2.36**; when on time: **4.29**.
- The gap is **1.93 points**, which is what a late delivery costs in satisfaction.
- Highest late rate: AL at 21.4% of 397 delivered orders.
- Lowest late rate among states with more than 500 delivered orders: PR at 4.0%.

## Customers

| Segment | Customers | Revenue | Average orders | Average days since last purchase |
| --- | ---: | ---: | ---: | ---: |
| New | 36,756 | R$ 6,059,329.28 | 1.00 | 95 |
| Hibernating | 36,959 | R$ 6,011,263.67 | 1.00 | 401 |
| Needs attention | 18,963 | R$ 2,940,112.46 | 1.03 | 225 |
| Potential loyalist | 1,111 | R$ 328,778.29 | 2.00 | 94 |
| At risk | 1,037 | R$ 308,154.13 | 2.08 | 388 |
| Loyal | 130 | R$ 59,011.97 | 3.13 | 130 |
| Champions | 34 | R$ 28,877.23 | 4.94 | 88 |

- Month-1 retention across cohorts: **0.45%**, pooled over cohorts.
- The repeat rate is 3.0%: this is a marketplace that mostly sells once to each person.

## Payments

| Method | Orders | Value | Share of value | Average instalments |
| --- | ---: | ---: | ---: | ---: |
| credit_card | 75,618 | R$ 12,350,042.56 | 78.5% | 3.39 |
| boleto | 19,539 | R$ 2,826,802.30 | 18.0% | 1.00 |
| voucher | 3,745 | R$ 349,874.40 | 2.2% | 1.00 |
| debit_card | 1,515 | R$ 212,417.75 | 1.3% | 1.00 |

## What the numbers support

1. **Protect the delivery promise before buying traffic.** Late delivery is associated with a 1.93-point drop in review score, and 6.8% of delivered orders arrive late. Fixing the worst states moves the score more than any campaign.
2. **Treat the top three states as the core business.** They carry 62.5% of revenue; the rest of the country is a long tail that needs a different cost model, not the same one.
3. **Do not build a loyalty programme on frequency.** With a repeat rate of 3.0%, the first purchase is the product. Retention work belongs in the first 30 days, where month-1 retention is 0.45%.
4. **Category attention should follow revenue and review together.** The largest categories are health_beauty and watches_gifts; check their review scores before scaling them further.

## Limits of this analysis

- No cost data: no margin, no contribution, no profit.
- The extract ends in October 2018, so nothing here describes today's business.
- 2016 and the last two months of 2018 are partial and are excluded from every trend statement.
- Reviews are a self-selected survey, not a random sample of customers.
- The 0.32% of orders where ordered and paid value differ are reported, not corrected.
