import unittest

from app.math_utils import add


class TestMathUtils(unittest.TestCase):
    def test_add_positive_numbers(self):
        self.assertEqual(add(2, 3), 5)

    def test_add_negative_numbers(self):
        self.assertEqual(add(-4, -6), -10)

    def test_add_mixed_sign(self):
        self.assertAlmostEqual(add(-2.5, 3.5), 1.0)


if __name__ == "__main__":
    unittest.main()
