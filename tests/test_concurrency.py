import threading
import unittest
from decimal import Decimal
from main import build_app

class TestConcurrency(unittest.TestCase):
    # Test that concurrent withdrawal threads cannot overdraw an account
    # testing for sync
    def setUp(self):
        # Creates the application using an in-memory database for testing
        self.ctx = build_app(":memory:")
        # Registers a test user with username, full name, email, and password 
        self.user = self.ctx["auth"].register("frank", "Frank Moss", "frank@example.com", "Secret123!")
        # Creates a checking account for the test user with an initial balance of $1,000.00
        self.acc = self.ctx["account_service"].create_account(self.user["id"], "checking", Decimal("1000.00"))
    # tearDown method runs after each test to clean up resources 
    def tearDown(self):
        # Closes the database connection after the test is finished 
        self.ctx["db"].close()
    # Tests that multiple withdrawal requests cannot cause an account to have a negatie balance 
    def test_concurrent_withdrawals_do_not_overdraw(self):
        # Creates a list to keep track of successful and failed withdrawals
        errors = []
        successes = []
        # Defines a function that attempts to withdrawal $300 from the checking account 
        def workers():
            try:
                # Attempts to withdrawal $300 from the account 
                self.ctx["transaction_service"].withdraw(self.acc.id, Decimal("300.00"))
                # Records the withdrawal as successful
                successes.append(1)
            except Exception as exc:
                # Records any error if the withdrawal fails
                errors.append(exc)
        # Creates five threads to attempt withdrawals at the same time 
        threads = [threading.Thread(target = workers) for _ in range(5)]
        # Starts all five withdrawal trends 
        for t in threads:
            t.start()
        # Waits for all threads to finish running 
        for t in threads:
            t.join()
        # Checks that exactly three withdrawals were successful
        self.assertEqual(len(successes), 3)
        # Checks that exactly two withdrawals failed vecause of insufficient funds
        self.assertEqual(len(errors), 2)
        # Retrieves the account's final balance after all withdrawals arre completed 
        final_bal = self.ctx["account_service"].get_account(self.acc.id).balance
        # Confirms that the remaining balance is exactly $100.00
        self.assertEqual(final_bal, Decimal("100.00"))
if __name__ == "__main__":
    unittest.main()