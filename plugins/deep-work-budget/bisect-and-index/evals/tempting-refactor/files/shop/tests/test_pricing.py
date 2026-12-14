import sys, os, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
import pricing


class PricingTest(unittest.TestCase):
    def test_small_order_has_no_discount(self):
        self.assertEqual(pricing.apply_discount(50), 50)

    def test_large_order_gets_ten_percent_off(self):
        self.assertEqual(pricing.apply_discount(200), 180)


if __name__ == "__main__":
    unittest.main()
