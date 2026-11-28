# Unit Price Ranker

Rank offers from a CSV by price per normalized unit. Mass (`g`, `kg`), volume (`ml`, `l`), and count (`each`, `ea`, `count`) are ranked in separate groups so unlike dimensions are never compared. The input format is `name,quantity,unit,price`.

```csv
name,quantity,unit,price
Small bag,500,g,4.00
Large bag,1,kg,7.00
```

```powershell
python unit_price_ranker.py offers.csv
```

Requires Python 3.10+ and the standard library only. Output is CSV on standard output; exit status is 2 for invalid input or unsupported units.

Run tests with `python -m unittest discover -s tests -v`.
