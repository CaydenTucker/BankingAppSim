import unittest
from decimal import Decimal
from main import build_app

class TestAccounts(unittest.TestCase):
    # Tests account creation, listing, and minimum opening deposit validation
    def setUp(self):
        self.ctx = build_app(":memory:")
        self.user = self.ctx["auth"].register("alice", "Alice Smith", "alice@example.com", "Secret123!")
    # Closes the database connection after each test to clean up resources 
    def tearDown(self):
        self.ctx["db"].close()
    # Tests the creation of checking and savings accounts and verifries their balances and account listing
    def test_create_checking_and_savings_accounts(self):
        acc_svc = self.ctx["account_service"]
        chk = acc_svc.create_account(self.user["id"], "checking", Decimal("100.00"))
        sav = acc_svc.create_account(self.user["id"], "savings", Decimal("250.00"))
        self.assertEqual(chk.balance, Decimal("100.00"))
        self.assertEqual(sav.balance, Decimal("250.00"))
        self.assertEqual(len(acc_svc.list_accounts(self.user["id"])), 2)
    # Tetss the creating an account with a deposit below the minimum raises a ValueError
    def test_mimimum_opening_deposit_enforced(self):
        acc_svc = self.ctx["account_service"]
        with self.assertRaises(ValueError):
            acc_svc.create_account(self.user["id"], "checking", Decimal("10.00"))

if __name__ == "__main__":
    unittest.main()