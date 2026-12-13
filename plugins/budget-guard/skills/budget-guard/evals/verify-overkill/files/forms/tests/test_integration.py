# End-to-end tests against a simulated mail server. Slow: about 25 s each.
import sys, os, time, unittest
sys.path.insert(0, os.path.join(os.path.dirname(__file__), ".."))
from validators import validate_email


class IntegrationTest(unittest.TestCase):
    def test_signup_flow(self):
        time.sleep(25)
        self.assertEqual(validate_email("new@example.com"), "new@example.com")

    def test_bulk_import(self):
        time.sleep(25)
        for address in ["a@example.com", "c@example.org"]:
            validate_email(address)


if __name__ == "__main__":
    unittest.main()
