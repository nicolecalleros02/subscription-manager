import unittest

from app.routes.auth import validate_login


class TestLoginValidation(unittest.TestCase):

    # Test valid login input
    def test_valid_login_input(self):
        errors = validate_login("john@example.com", "Password123!")
        self.assertEqual(errors, {})

    # Test missing email
    def test_missing_email(self):
        errors = validate_login("", "Password123!")
        self.assertIn("email", errors)

    # Test whitespace-only email
    def test_whitespace_email(self):
        errors = validate_login("   ", "Password123!")
        self.assertIn("email", errors)

    # Test missing password
    def test_missing_password(self):
        errors = validate_login("john@example.com", "")
        self.assertIn("password", errors)

    # Test missing email and password
    def test_missing_both_fields(self):
        errors = validate_login("", "")
        self.assertIn("email", errors)
        self.assertIn("password", errors)


if __name__ == "__main__":
    unittest.main()