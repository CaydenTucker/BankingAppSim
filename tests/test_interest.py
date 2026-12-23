import unittest
from decimal import Decimal
from main import build_app

class TestInterest(unittest.TestCase):
    # setUp method runs before each test to prepare the testing environment 
    def setUp(self):
        # Creates the application using an in-memory database for testing
        self.ctx = build_app(":memory:")
        # registers a test users with username, full name, email, and password
        self.user = self.ctx["auth"].register("eve", "Eve Park", "eve@example.com", "Secret123!")
        # Creates a savings account for the test user with an initial balance of 
        self.sav = self.ctx["account_service"].create_account(self.user["id"], "savings", Decimal("10000.00"))
    # tearDown method runs after eachtest to clean up resources 
    def tearDown(self):
        # Closes the database connection after the test is complete 
        self.ctx["db"].close()
    # Test whether daily interest is successfully calculated and added to the savings account 
    def test_daily_interest_credit(self):
        # Applies daily interest to teh savings account and stores the amount earned
        earned = self.ctx["account_service"].apply_daily_interest(self.sav.id)
        # Checks that the interest earned is greater than zero
        self.assertGreater(earned, Decimal("0.00"))
        # Retrieves the updated savings account after interest has been applied
        updated = self.ctx["account_service"].get_account(self.sav.id)
        # Checks that the new account balance equals the original balance plus the interest earned 
        self.assertEqual(updated.balance, Decimal("10000.00") + earned)
if __name__ == "__main__":
    unittest.main()