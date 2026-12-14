import unittest

from clean_csv import clean_rows, normalise_header


class NormaliseHeaderTests(unittest.TestCase):
    def test_spaces_and_punctuation(self):
        self.assertEqual(normalise_header(" Customer Name (PLN) "), "customer_name_pln")

    def test_empty_header_gets_a_name(self):
        self.assertEqual(normalise_header("   "), "column")


class CleanRowsTests(unittest.TestCase):
    def test_trims_dedupes_and_drops_empty_rows(self):
        rows = [
            ["Name", "City"],
            [" Anna ", " Kraków "],
            ["Anna", "Kraków"],
            ["", ""],
            ["Piotr", ""],
        ]
        cleaned, stats = clean_rows(rows)
        self.assertEqual(
            cleaned,
            [["name", "city"], ["Anna", "Kraków"], ["Piotr", ""]],
        )
        self.assertEqual(stats["duplicate_rows_removed"], 1)
        self.assertEqual(stats["empty_rows_removed"], 1)
        self.assertEqual(stats["missing_cells_in_output"], 1)

    def test_repeated_headers_are_made_unique(self):
        cleaned, _ = clean_rows([["Price", "Price"], ["1", "2"]])
        self.assertEqual(cleaned[0], ["price", "price_2"])


if __name__ == "__main__":
    unittest.main()
