from dataclasses import dataclass, field
from datetime import datetime, timezone
from decimal import Decimal
from typing import Optional
import uuid

# Function to get the current UTC time in ISO 8601 format
def utc_now_iso() -> str:
    return datetime.now(timezone.utc).isoformat()

# Function to generate a new unique ID with a specified prefix
def new_id(prefix: str) -> str:
    return f"{prefix}_{uuid.uuid4().hex[:12]}"

@dataclass
# Represents a customer record in the banking application
# Stores essential information about a customer, including their ID, full name, email, password hash, role, active status, and creation timestamp
class CustomerRecord:
    id: str
    full_name: str
    email: str
    password_hash: str
    role: str = "customer"
    is_active: bool = True
    created_at: str = field(default_factory=utc_now_iso)

@dataclass
# Represents an account record in the banking application
# Stores essential information about an account, including its ID, account number, account type, currency, balance, status, and creation timestamp
class AccountRecord:
    id: str
    account_number: str
    account_type: str # "checking" | "savings"
    currency: str = "USD"
    balance: Decimal = Decimal("0.00")
    status: str = "active"
    created_at: str = field(default_factory=utc_now_iso)

@dataclass
# Represents a transaction record in the banking application
# Stores essential information about a transaction, including its ID, associated account ID, transaction type,
# amount, balance after the transaction, optional reference, and creation timestamp
class TransactionRecord:
    id: str
    account_id: str
    trans_type: str # "deposit" | "withdrawal" | "transfer_in" | "transfer_out" | "interest" | "fee"
    amount: Decimal
    balance_after: Decimal
    reference: Optional[str] = None
    created_at: str = field(default_factory=utc_now_iso)

@dataclass
# Represents a ledger entry record in the banking application
# Stores essential information about a ledger entry, including its ID, associated transaction group ID,
# account ID, direction (debit or credit), amount, optional description, and creation timestamp
class LedgerEntryRecord:
    id: str
    trans_group_id: str
    account_id: str
    direction: str # "debit" | "credit"
    amount: Decimal
    description: str = ""
    created_at: str = field(default_factory=utc_now_iso)

@dataclass
# Represents a scheduled payment record in the banking application
# Stores essential information about a scheduled payment, including its ID, source account ID, destination account
# ID, amount, scheduled run time, status, and creation timestamp
class ScheduledPaymentRecord:
    id: str
    from_account_id: str
    to_account_id: str
    amount: Decimal
    run_at: str
    status: str = "pending" # "pending" | "completed" | "failed"
    created_at: str = field(default_factory=utc_now_iso)