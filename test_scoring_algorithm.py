import unittest

from scoring_algorithm import parse_half_step, round_half, weighted_score


class ScoringAlgorithmTests(unittest.TestCase):
    def test_round_half(self):
        self.assertEqual(round_half(4.24), 4.0)
        self.assertEqual(round_half(4.26), 4.5)

    def test_parse_half_step_rejects_non_finite_and_out_of_range_values(self):
        for value in ("nan", "inf", "-0.5", "10.5"):
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    parse_half_step(value, 0, 10)

    def test_parse_half_step_rounds_valid_values(self):
        self.assertEqual(parse_half_step("4.26", 0, 10), 4.5)

    def test_weighted_score(self):
        ratings = {"Story": 8, "Characters": 6}
        weights = {"Story": 60, "Characters": 40}
        self.assertEqual(weighted_score(ratings, weights), 7.2)

    def test_rejects_weights_not_totalling_100(self):
        with self.assertRaises(ValueError):
            weighted_score({"Story": 5}, {"Story": 90})


if __name__ == "__main__":
    unittest.main()
