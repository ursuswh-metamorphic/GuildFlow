import unittest

from round2 import classify


class Challenge(unittest.TestCase):
    def test_conflict(self):
        self.assertEqual(classify("Do not add, keep as is", 3), [])

    def test_quote(self):
        self.assertEqual(classify("I agree with “cancel the class”", 3), ["CONFIRM"])

    def test_neg(self):
        self.assertEqual(classify("Tôi không đồng ý", 3), ["REJECT"])
        self.assertEqual(classify("Do not label panel 1 after inspection.", 3), ["ADD"])

    def test_multiple(self):
        self.assertEqual(
            set(classify("Tôi không đồng ý A nhưng đồng ý B", 3)), {"CONFIRM", "REJECT"}
        )

    def test_word(self):
        self.assertEqual(classify("Change the backdrop", 3), ["UPDATE"])
