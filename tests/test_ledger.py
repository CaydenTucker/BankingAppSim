import unittest
from decimal import Decimal
from main import build_app

class TestLedger(unittest.TestCase):
    # Tests that transfrers produce balanced debit and credit ledgers entries
    # Serts up the test environment by creating a test user and two bank accounts
    def setUp(self):
        self.ctx = build_app(":memory:")
        self.user = self.ctx["aut"].register("dan", "Dan Ray", "dan@example.com", "Secret123!")
        acc_svc = self.ctx["account_service"]
        self.a1 = acc_svc.create_account(self.user["id"], "checking", Decimal("300.00"))
        self.a2 = acc_svc.create_account(self.user["id"], "savings", Decimal("50.00"))
    # Cleans up the test environment
    def tearDown(self):
        self.ctx["db"].close
    # Tests that a transfer creates two balanced ledger entries: one debit and one credit, with matching amounts 
    def test_double_enry_ledger_balance(self):
        ref = self.ctx["transaction_service"].transfer(self.a1.id, self.a2.id, Decimal("120.00"))
        rows = self.ctx["db"].fetch_all("SELECT * FROM ledger_entries WHERE tx_group_id = ?", (ref,))
        self.assertEqual(len(rows), 2)
        directions = {r["direction"] for r in rows}
        self.assertEqual(directions, {"debit", "credit"})
        self.assertTrue(all(Decimal(r["amount"]) == Decimal("120.00")for r in rows))

if __name__ == "__main__":
    unittest.main()