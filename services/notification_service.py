from dataclasses import dataclass
from decimal import Decimal
from database.models import utc_now_iso

@dataclass(frozen=True)
class Notification:
    # Record of an emitted alert or message for customer/user 
    recipient_id: str
    message: str
    created_at: str

class NotificationService:
    # Collects outbound customer notifications (such as low-balance alerts) in memory
    def __init__(self):
        self.outbox: list[Notification] = []

    def send(self, recipient_id: str, message: str) -> Notification:
        # Append a notification to outbox and return it
        note = Notification(recipient_id, message = message, created_at = utc_now_iso)
        self.outbox.append(note)
        return note

    def notify_low_balance(self, customer_id: str, account_number: str, balance: Decimal) -> None:
        # Emit a formatted low-balance alert for an account
        self.send(customer_id, f"Low balance alert on {account_number}: ${balance}")