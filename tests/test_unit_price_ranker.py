import io
import contextlib
import tempfile
import unittest
from decimal import Decimal
from pathlib import Path

from unit_price_ranker import main, rank_products


class UnitPriceTests(unittest.TestCase):
    def test_equivalent_mass_units_rank_by_price_per_gram(self):
        source = io.StringIO("name,quantity,unit,price\nSmall,500,g,4.00\nLarge,1,kg,7.00\n")
        products = rank_products(source)
        self.assertEqual([item.name for item in products], ["Large", "Small"])
        self.assertEqual(products[0].unit_price, Decimal("0.007"))

    def test_dimensions_are_grouped(self):
        source = io.StringIO("name,quantity,unit,price\nWater,1,l,2\nRice,1,kg,4\n")
        products = rank_products(source)
        self.assertEqual({item.dimension for item in products}, {"mass", "volume"})

    def test_invalid_unit(self):
        with self.assertRaisesRegex(ValueError, "unsupported unit"):
            rank_products(io.StringIO("name,quantity,unit,price\nThing,1,box,5\n"))

    def test_nonpositive_quantity(self):
        with self.assertRaisesRegex(ValueError, "quantity must be positive"):
            rank_products(io.StringIO("name,quantity,unit,price\nThing,0,g,5\n"))

    def test_required_header(self):
        with self.assertRaisesRegex(ValueError, "CSV header must contain"):
            rank_products(io.StringIO("label,size,cost\nA,1,2\n"))

    def test_decimal_arithmetic_range_errors_are_reported(self):
        cases = [("1e999999999", "g", "1"), ("1e-999999999", "g", "1"),
                 ("1", "g", "1e999999999"), ("1", "g", "1e-999999999")]
        for quantity, unit, price in cases:
            with self.subTest(quantity=quantity, price=price), self.assertRaisesRegex(ValueError, "outside the supported decimal range"):
                rank_products(io.StringIO(f"name,quantity,unit,price\nThing,{quantity},{unit},{price}\n"))

    def test_cli_reports_decimal_range_error_without_traceback(self):
        with tempfile.TemporaryDirectory() as td:
            path = Path(td) / "offers.csv"
            path.write_text("name,quantity,unit,price\nThing,1e999999999,g,1\n", encoding="utf-8")
            stderr = io.StringIO()
            with contextlib.redirect_stderr(stderr):
                result = main([str(path)])
            self.assertEqual(result, 2)
            self.assertIn("outside the supported decimal range", stderr.getvalue())
            self.assertNotIn("Traceback", stderr.getvalue())


if __name__ == "__main__":
    unittest.main()
