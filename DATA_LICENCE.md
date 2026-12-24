# Data source and licence

## The data

Olist Brazilian E-Commerce Public Dataset, published by Olist on Kaggle:
https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce

- 9 CSV files, about 126 MB, 99,441 orders placed between September 2016 and October 2018.
- Real, anonymised commercial data from a Brazilian marketplace. Store and partner names were
  replaced by the publisher with names from Game of Thrones.
- Files are downloaded by `ingest/download.py` from a public mirror of the Kaggle release
  (https://huggingface.co/datasets/bulutttt/olist-raw-data) so that no Kaggle account is needed.
  Each file's SHA-256 is checked against the value recorded in that script.

## The licence: CC BY-NC-SA 4.0

Creative Commons Attribution-NonCommercial-ShareAlike 4.0 International.

What that means for this repository:

- **Attribution.** Credit Olist as the source of the data, link the licence, and say if changes
  were made. This file and the README do that; the warehouse is a derived work.
- **NonCommercial.** The data and anything derived from it may not be used for commercial
  advantage. This project is a portfolio and learning artefact: no product, service or fee may be
  built on this data, and the dashboards must not be sold or used to sell anything.
- **ShareAlike.** Derived data and derived tables must carry the same licence. The SQL and Python
  in this repository are the author's own work, but the resulting tables in the warehouse are
  derived from the data and stay under CC BY-NC-SA 4.0.

Licence text: https://creativecommons.org/licenses/by-nc-sa/4.0/

If this project ever needs a commercially usable version, it needs a different dataset, not a
different reading of this licence.

## Citation

Olist. *Brazilian E-Commerce Public Dataset by Olist.* Kaggle, 2018.
https://www.kaggle.com/datasets/olistbr/brazilian-ecommerce
