import unittest

from replay_helium import read, replay


class ReplayTests(unittest.TestCase):
    def test_missing_batch(self):
        with self.assertRaises(ValueError):
            replay(read("helium")[:-1])

    def test_wrong_model(self):
        rows = read("helium")
        rows[0][5]["actual"] = "different"
        with self.assertRaisesRegex(ValueError, "model"):
            replay(rows)

    def test_wrong_score(self):
        rows = read("helium")
        rows[1][6] = -1
        with self.assertRaisesRegex(ValueError, "score"):
            replay(rows)

    def test_swapped_batches(self):
        rows = read("helium")
        rows[1], rows[2] = rows[2], rows[1]
        with self.assertRaisesRegex(ValueError, "order"):
            replay(rows)

    def test_preserve_order(self):
        from score_live import evaluate

        self.assertEqual(
            evaluate('{"answers":[["ADD","UPDATE"]]}', [["UPDATE", "ADD"]], 1), 0
        )

    def test_no_partial_credit(self):
        result = replay(read("helium"))
        self.assertEqual([sum(batch) for batch in result["scores"]], [1, 7, 7, 0])
        self.assertEqual(result["totals"]["total"], 3777)

    def test_inconsistent_cap(self):
        rows = read("helium")
        rows[3][5]["thinking"] = 0
        with self.assertRaisesRegex(ValueError, "cap"):
            replay(rows)
