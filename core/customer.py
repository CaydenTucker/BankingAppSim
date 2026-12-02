from dataclasses import dataclass

@dataclass 
class Customer: 
    id: str
    username: str
    full_name: str
    email: str
    role: str = "customer"
    is_active: bool = True

    def can_transact(self) -> bool:
        return self.is_active