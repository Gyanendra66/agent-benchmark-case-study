import unittest

import text_tools


class TextToolsTest(unittest.TestCase):
    def test_existing_function_still_works(self):
        self.assertEqual(text_tools.count_words("one two"), 2)

    def test_longest_word(self):
        self.assertEqual(text_tools.longest_word("a long sentence"), "sentence")

    def test_first_word_wins_a_tie(self):
        self.assertEqual(text_tools.longest_word("cat dog"), "cat")

    def test_no_words(self):
        self.assertEqual(text_tools.longest_word("  "), "")


if __name__ == "__main__":
    unittest.main()
