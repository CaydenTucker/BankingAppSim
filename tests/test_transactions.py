import unittest 
from decimal import Decimal
from main import build_app
from core.error_codes import BankingError, ErrorCode

class TestTransactions(unittest.TestCase):
    # Tests deposit and withdrawal balance updates and nsufficient funds rejection
    #Sets up an in memory database, registers a user, creates a checking account, and initializes the transaction service 
    def setUp(self):
        self.ctx = build_app(":memory:")
        self.user = self.ctx["auth"].register("bob", "Bob Jones", "bob@example.com", "Secret123!")
        self.acc = self.ctx["account_service"].create_account(self.user["id"], "checking", Decimal("200.00"))
        self.tx = self.ctx["transaction_service"]

    # Closes the database connection after each test 
    def tearDown(self):
        self.ctx["db"].close()

    # Tests that deposits and withdrawals correctly update the account balance 
    def test_deposit_and_withdraw(self):
        bal_after_dep = self.tx.deposit(self.acc.id, Decimal("50.50"))
        self.assertEqual(bal_after_dep, Decimal("250.50"))
        bal_after_wd = self.tx.withdraw(self.acc.id, Decimal("75.25"))
        self.assertEqual(bal_after_wd, Decimal("175.25"))

    # Tests that withdrawing more money than the available balance raises a BankingError for insufficient funds 
    def test_insuffiencient_funds_raises(self):
        with self.assertRaises(BankingError) as cm:
           self.tx.withdraw(self.acc.id, Decimal("500.00"))
        self.assertEqual(cm.exception.code, ErrorCode.INSUFFICIENT_FUNDS)

if __name__ == "__main__":
    unittest.main()