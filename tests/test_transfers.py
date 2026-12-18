import unittest
from decimal import Decimal
from main import build_app
from core.error_codes import BankingError, ErrorCode

class TestTransfers(unittest.TestCode):
    # Tests account-to-account transfers and rejection of self-transfers
    # Sets up in memory database, registers a user, creates checking and savings accounts, and initializationes the transaction service
    def setUp(self):
      self.ctx = build_app(":memory:")
      self.user = self.ctx["auth"].register("carol", "Carol Lee", "carol@example.com", "Secret123!")
      acc_svc = self.ctx["account_service"]
      self.a1 = acc_svc.create_account(self.user["id"], "checking", Decimal("500.00"))
      self.a2 = acc_svc.create_account(self.user["id"], "savings", Decimal("100.00"))
      self.tx = self.ctx["transaction_service"]  

    # Closes the database connection after each test
    def tearDown(self):
       self.ctx["db"].close()

    #Test that transferring money between accounts updates both balances correctly and generates a valid transfer reference
    def test_transfer_updates_both_balances(self):
       ref = self.tx.transfer(self.a1.id, self.a2.id, Decimal("150.00"), "Move to savings")
       self.assertTrue(ref.startswith("trf_"))
       self.assertEqual(self.ctx["account_service"].get_account(self.a1.id).balance, Decimal("350.00"))
       self.assertEqual(self.ctx["account_service"].get_account(self.a2.id).balance, Decimal("250.00"))

    # Test that transferring money an account to itself raises a BankingError
    def test_some_account_transfer_rejected(self):
        with self.assertRaises(BankingError) as cm:
          self.tx.transfer(self.a1.id, self.a1.id, Decimal("10.00"))
        self.assertEqual(cm.exception.code, ErrorCode.SAME_ACCOUNT_TRANSFER)

if __name__ == "__main__":
   unittest.main()

