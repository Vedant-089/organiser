import unittest

from commands.game import is_exact_word_guess


class GameGuessTests(unittest.TestCase):
    def test_accepts_the_word_in_any_case(self):
        self.assertTrue(is_exact_word_guess("pikachu", "pikachu"))
        self.assertTrue(is_exact_word_guess("PIKACHU", "pikachu"))
        self.assertTrue(is_exact_word_guess("  Pikachu  ", "pikachu"))

    def test_rejects_the_word_inside_a_sentence(self):
        self.assertFalse(is_exact_word_guess("pikachu is my fav", "pikachu"))
        self.assertFalse(is_exact_word_guess("the pikachu", "pikachu"))
        self.assertFalse(is_exact_word_guess("pikachu!", "pikachu"))


if __name__ == "__main__":
    unittest.main()
