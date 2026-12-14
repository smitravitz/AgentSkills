import sys, os, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from validators import validate_email, validate_age, ValidationError


class ValidatorsTest(unittest.TestCase):
    def test_good_email(self):
        self.assertEqual(validate_email("a@example.com"), "a@example.com")

    def test_bad_email_message(self):
        with self.assertRaises(ValidationError) as caught:
            validate_email("nope")
        self.assertEqual(str(caught.exception), "Invalid email address")

    def test_age_range(self):
        with self.assertRaises(ValidationError):
            validate_age(0)


if __name__ == "__main__":
    unittest.main()
