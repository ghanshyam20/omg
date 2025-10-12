from __future__ import annotations
from dataclasses import dataclass, field, asdict
from enum import Enum
from typing import Dict
import time

# 
class AccountStatus(str, Enum):
    ACTIVE = "ACTIVE"
    FROZEN = "FROZEN"
    CLOSED = "CLOSED"

class AccountType(str, Enum):
    CHECKING = "CHECKING"
    SAVINGS  = "SAVINGS"

@dataclass
class Khata:  #This class will handle account matters , so 
    id: int
    client_id: int
    balance: float = 0.0
    currency: str = "EUR"
    type: AccountType = AccountType.CHECKING
    nickname: str = ""
    status: AccountStatus = AccountStatus.ACTIVE
    created_at: float = field(default_factory=lambda: time.time())

    def to_dict(self) -> Dict:
        """ this will Returnd english-keyed dictioanary  to keeps downstream tools simple."""
        d = asdict(self)
        d["type"] = self.type.value
        d["status"] = self.status.value
        return d

    @staticmethod
    def from_dict(d: Dict) -> "Khata":
        return Khata(
            id=d["id"],
            client_id=d["client_id"],
            balance=d.get("balance", 0.0),
            currency=d.get("currency", "EUR"),
            type=AccountType(d.get("type", "CHECKING")),
            nickname=d.get("nickname", ""),
            status=AccountStatus(d.get("status", "ACTIVE")),
            created_at=d.get("created_at", time.time()),
        )

@dataclass
class Grahak:  # This is another class 
    id: int
    username: str
    name: str
    email: str
    salt_hex: str
    password_hash: str
    created_at: float = field(default_factory=lambda: time.time())

    def to_public_dict(self) -> Dict:
        return {
            "id": self.id,
            "username": self.username,
            "name": self.name,
            "email": self.email,
            "created_at": self.created_at,
        }

    def to_dict(self) -> Dict:
        return {
            **self.to_public_dict(),
            "salt_hex": self.salt_hex,
            "password_hash": self.password_hash,
        }

    @staticmethod
    def from_dict(d: Dict) -> "Grahak":
        return Grahak(
            id=d["id"],
            username=d["username"],
            name=d.get("name", d["username"]),
            email=d.get("email", f"{d['username']}@example.com"),
            salt_hex=d["salt_hex"],
            password_hash=d["password_hash"],
            created_at=d.get("created_at", time.time()),
        )
