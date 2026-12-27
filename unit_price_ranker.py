"""Rank CSV product offers by normalized unit price."""
from __future__ import annotations

import argparse
import csv
import sys
from dataclasses import dataclass
from decimal import Decimal, DecimalException, InvalidOperation
from pathlib import Path
from typing import TextIO

UNITS = {
    "g": ("mass", Decimal("1")),
    "kg": ("mass", Decimal("1000")),
    "ml": ("volume", Decimal("1")),
    "l": ("volume", Decimal("1000")),
    "each": ("count", Decimal("1")),
    "ea": ("count", Decimal("1")),
    "count": ("count", Decimal("1")),
}


@dataclass(frozen=True)
class Product:
    name: str
    dimension: str
    base_unit: str
    unit_price: Decimal
    package_price: Decimal
    base_quantity: Decimal


def rank_products(source: TextIO) -> list[Product]:
    reader = csv.DictReader(source)
    expected = {"name", "quantity", "unit", "price"}
    if reader.fieldnames is None or not expected.issubset({field.strip().lower() for field in reader.fieldnames}):
        raise ValueError("CSV header must contain name,quantity,unit,price")
    field_map = {field.strip().lower(): field for field in reader.fieldnames}
    products = []
    for number, row in enumerate(reader, 2):
        try:
            name = (row[field_map["name"]] or "").strip()
            quantity = Decimal((row[field_map["quantity"]] or "").strip())
            price = Decimal((row[field_map["price"]] or "").strip())
            unit = (row[field_map["unit"]] or "").strip().lower()
        except (InvalidOperation, KeyError, AttributeError) as exc:
            raise ValueError(f"line {number}: invalid product fields") from exc
        if not name:
            raise ValueError(f"line {number}: product name is empty")
        if not quantity.is_finite() or not price.is_finite() or quantity <= 0 or price < 0:
            raise ValueError(f"line {number}: quantity must be positive and price must be non-negative")
        if unit not in UNITS:
            raise ValueError(f"line {number}: unsupported unit {unit!r}; use g, kg, ml, l, each, ea, or count")
        dimension, factor = UNITS[unit]
        base_unit = {"mass": "g", "volume": "ml", "count": "each"}[dimension]
        try:
            base_quantity = quantity * factor
            unit_price = price / base_quantity
        except DecimalException as exc:
            raise ValueError(f"line {number}: quantity or price is outside the supported decimal range") from exc
        if not base_quantity.is_finite() or base_quantity <= 0 or not unit_price.is_finite() or (price > 0 and unit_price == 0):
            raise ValueError(f"line {number}: quantity or price is outside the supported decimal range")
        products.append(Product(name, dimension, base_unit, unit_price, price, base_quantity))
    return sorted(products, key=lambda item: (item.dimension, item.unit_price, item.name.casefold()))


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Rank product CSV entries by price per normalized unit")
    parser.add_argument("csv_file", type=Path)
    args = parser.parse_args(argv)
    try:
        with args.csv_file.open("r", encoding="utf-8-sig", newline="") as source:
            products = rank_products(source)
    except (OSError, UnicodeError, csv.Error, ValueError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 2
    writer = csv.writer(sys.stdout, lineterminator="\n")
    writer.writerow(("dimension", "rank", "name", "price_per_base_unit", "base_unit", "package_price", "base_quantity"))
    ranks: dict[str, int] = {}
    for product in products:
        ranks[product.dimension] = ranks.get(product.dimension, 0) + 1
        writer.writerow((product.dimension, ranks[product.dimension], product.name, f"{product.unit_price:.6f}", product.base_unit, f"{product.package_price:.2f}", f"{product.base_quantity.normalize()}"))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
