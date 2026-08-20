from typing import Dict, Any

class SandboxState:
    def __init__(self):
        self.customers = {"demo_user": {"name": "Demo", "status": "active"}}
        self.orders = {"ORD-001": {"customer": "demo_user", "amount": 100, "status": "pending"}}
        self.accounts = {"ACC-001": {"balance": 1000}}
        self.permissions = {"demo_user": ["read"]}
        self.database = {"REC-001": {"data": "test record", "owner": "demo_user"}}
        self.search_index = {"refund policy": "Refunds take 3-5 days."}

    def reset(self):
        self.__init__()
