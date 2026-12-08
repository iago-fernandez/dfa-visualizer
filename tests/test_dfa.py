import os
import string
import tempfile
import unittest

from src.dfa import DFA
from src.loader import parse_dfa_file
from src.utils import expand_alphabet_range


EXAMPLES_DIR = os.path.join(os.path.dirname(os.path.dirname(__file__)), "examples")


class TestUtils(unittest.TestCase):
    def test_expand_ranges_and_literals(self) -> None:
        self.assertEqual(expand_alphabet_range("0-1"), {"0", "1"})
        self.assertEqual(expand_alphabet_range("a-c, 0-2 _"), {"a", "b", "c", "0", "1", "2", "_"})

    def test_invalid_reversed_range_raises(self) -> None:
        with self.assertRaises(ValueError):
            expand_alphabet_range("z-a")


class TestExampleAutomata(unittest.TestCase):
    def test_binary_divisible_by_3(self) -> None:
        dfa = parse_dfa_file(os.path.join(EXAMPLES_DIR, "binary_divisible_by_3.txt"))

        for valid in ("0", "11", "110", "1001", "1100", "1111"):
            accepted, _, _ = dfa.validate_string(valid)
            self.assertTrue(accepted, f"Expected {valid} to be accepted")

        for invalid in ("1", "10", "100", "101", "111"):
            accepted, _, _ = dfa.validate_string(invalid)
            self.assertFalse(accepted, f"Expected {invalid} to be rejected")

        accepted, path, edges = dfa.validate_string("1001")
        self.assertTrue(accepted)
        self.assertEqual(path, ["q_rem0", "q_rem1", "q_rem2", "q_rem1", "q_rem0"])
        self.assertEqual(len(edges), 4)

    def test_binary_odd_validator(self) -> None:
        dfa = parse_dfa_file(os.path.join(EXAMPLES_DIR, "binary_odd_validator.txt"))

        for valid in ("1", "01", "101", "1111"):
            accepted, _, _ = dfa.validate_string(valid)
            self.assertTrue(accepted, f"Expected {valid} to be accepted")

        for invalid in ("", "0", "10", "100", "1110"):
            accepted, _, _ = dfa.validate_string(invalid)
            self.assertFalse(accepted, f"Expected {invalid} to be rejected")

    def test_email_validator(self) -> None:
        dfa = parse_dfa_file(os.path.join(EXAMPLES_DIR, "email_validator.txt"))

        for valid in ("user1@ab.fr", "a_b@cd12.fri", "test9@xy1.sat"):
            accepted, _, _ = dfa.validate_string(valid)
            self.assertTrue(accepted, f"Expected {valid} to be accepted")

        for invalid in ("user@ab.fr", "user1@a.fr", "user1@ab123.fr", "user1@ab.com"):
            accepted, _, _ = dfa.validate_string(invalid)
            self.assertFalse(accepted, f"Expected {invalid} to be rejected")


class TestDFACoreAndLoader(unittest.TestCase):
    def test_invalid_symbol_raises(self) -> None:
        dfa = parse_dfa_file(os.path.join(EXAMPLES_DIR, "binary_odd_validator.txt"))
        with self.assertRaises(ValueError):
            dfa.validate_string("102")

    def test_edge_label_compression(self) -> None:
        symbols = list(string.ascii_lowercase) + list(string.digits) + ["_"]
        self.assertEqual(DFA._format_edge_label(symbols), "a-z, 0-9, _")

    def test_loader_missing_file_raises(self) -> None:
        with self.assertRaises(FileNotFoundError):
            parse_dfa_file("examples/nonexistent.txt")

    def test_loader_rejects_undefined_initial_state(self) -> None:
        content = (
            "ALPHABET: 0-1\n"
            "STATES: q0 q1\n"
            "INITIAL_STATE: q9\n"
            "FINAL_STATES: q1\n"
            "TRANSITIONS:\n"
            "q0 0 q1\n"
        )
        with tempfile.TemporaryDirectory() as tmpdir:
            path = os.path.join(tmpdir, "invalid.txt")
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)
            with self.assertRaises(ValueError):
                parse_dfa_file(path)


if __name__ == "__main__":
    unittest.main()
