import io
import unittest
from decimal import Decimal

from unit_price_ranker import rank_products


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


if __name__ == "__main__":
    unittest.main()
