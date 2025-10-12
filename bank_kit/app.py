from __future__ import annotations
from typing import Optional, Dict, Any, List
import os
from .errors import (
    NotConnectedError, AuthenticationError, AuthorizationError, ValidationError,
    NotFoundError, InsufficientFundsError, StateError
)
from .models import Grahak, Khata, AccountType, AccountStatus
from .repository import BankRepository
from .utils import hash_password, check_password

class BankApp:
    """Facade: Public API English ma; bhitra Nepali variable names for flavor."""

    def __init__(self, db_dir: str = os.path.expanduser("~/.bank_kit")):
        self.db_dir = db_dir
        self.repo: Optional[BankRepository] = None
        self.connected = False
        self.current_user_id: Optional[int] = None

    # -------- System lifecycle --------
    def connect(self, seed: bool = True) -> None:
        """Connect + load JSON; optionally seed demo data (Sita/Ram)."""
        os.makedirs(self.db_dir, exist_ok=True)
        db_path = os.path.join(self.db_dir, "bank_data.json")
        self.repo = BankRepository(db_path)
        self.repo.load()

        if seed and len(self.repo.list_clients()) == 0:
            # Nepali-flavored demo data
            sita = self._naya_grahak("sita", "Sita Nepali", "sita@example.com", "sita123")
            ram  = self._naya_grahak("ram",  "Ram Nepali",  "ram@example.com",  "ram123")
            self.repo.add_client(sita)
            self.repo.add_client(ram)

            s1 = self._naya_khata(client_id=sita.id, type=AccountType.CHECKING, balance=1200.0, nickname="Sita Main")
            s2 = self._naya_khata(client_id=sita.id, type=AccountType.SAVINGS,  balance=3000.0, nickname="Bachat")
            r1 = self._naya_khata(client_id=ram.id,  type=AccountType.CHECKING, balance=600.0,  nickname="Ram Wallet")
            self.repo.add_account(s1); self.repo.add_account(s2); self.repo.add_account(r1)
            self.repo.save()
        self.connected = True

    def disconnect(self) -> None:
        self._ensure_connected()
        assert self.repo is not None
        self.repo.save()
        self.connected = False
        self.current_user_id = None
        self.repo = None

    # -------- Auth --------
    def register(self, username: str, password: str, name: str = "", email: str = "") -> Dict[str, Any]:
        self._ensure_connected(); self._ensure_logged_out(); assert self.repo is not None
        if not username or not password:
            raise ValidationError("username and password are required")
        if self.repo.get_client_by_username(username):
            raise ValidationError("username already exists")
        grahak_naya = self._naya_grahak(username, name or username, email or f"{username}@example.com", password)
        grahak_naya = self.repo.add_client(grahak_naya)
        # default khata
        khata_default = self._naya_khata(client_id=grahak_naya.id, type=AccountType.CHECKING, balance=0.0, nickname="Default")
        self.repo.add_account(khata_default)
        self.repo.save()
        return {
            "client": grahak_naya.to_public_dict(),
            "accounts": [k.to_dict() for k in self.repo.list_accounts_for_client(grahak_naya.id)]
        }

    def login(self, username: str, password: str) -> Dict[str, Any]:
        self._ensure_connected(); self._ensure_logged_out(); assert self.repo is not None
        grahak = self.repo.get_client_by_username(username)
        if not grahak or not check_password(password, grahak.salt_hex, grahak.password_hash):
            raise AuthenticationError("invalid credentials")
        self.current_user_id = grahak.id
        return {"message": "logged in", "client": grahak.to_public_dict()}

    def logout(self) -> None:
        self._ensure_connected(); self._ensure_logged_in()
        self.current_user_id = None

    # -------- Accounts (CRUD) --------
    def create_account(self, type: str = "CHECKING", currency: str = "EUR", nickname: str = "") -> Dict[str, Any]:
        self._ensure_connected(); self._ensure_logged_in(); assert self.repo is not None
        khata_naya = self._naya_khata(client_id=self.current_user_id, type=AccountType(type), balance=0.0, currency=currency, nickname=nickname)
        self.repo.add_account(khata_naya); self.repo.save()
        return khata_naya.to_dict()

    def get_account(self, account_id: int) -> Dict[str, Any]:
        self._ensure_connected(); self._ensure_logged_in(); assert self.repo is not None
        khata = self.repo.get_account(account_id)
        if not khata: raise NotFoundError("account not found")
        if khata.client_id != self.current_user_id: raise AuthorizationError("not your account")
        return khata.to_dict()

    def list_accounts(self) -> List[Dict[str, Any]]:
        self._ensure_connected(); self._ensure_logged_in(); assert self.repo is not None
        return [k.to_dict() for k in self.repo.list_accounts_for_client(self.current_user_id)]

    def update_account(self, account_id: int, *, nickname: Optional[str]=None, status: Optional[str]=None) -> Dict[str, Any]:
        self._ensure_connected(); self._ensure_logged_in(); assert self.repo is not None
        khata = self.repo.get_account(account_id)
        if not khata: raise NotFoundError("account not found")
        if khata.client_id != self.current_user_id: raise AuthorizationError("not your account")
        if nickname is not None:
            khata.nickname = nickname
        if status is not None:
            khata.status = AccountStatus(status)
        self.repo.update_account(khata); self.repo.save()
        return khata.to_dict()

    def delete_account(self, account_id: int) -> None:
        self._ensure_connected(); self._ensure_logged_in(); assert self.repo is not None
        khata = self.repo.get_account(account_id)
        if not khata: raise NotFoundError("account not found")
        if khata.client_id != self.current_user_id: raise AuthorizationError("not your account")
        if abs(khata.balance) > 1e-9:
            raise StateError("cannot delete a non-zero balance account")
        self.repo.delete_account(account_id); self.repo.save()

    # -------- Money ops --------
    def deposit(self, account_id: int, amount: float) -> Dict[str, Any]:
        self._ensure_connected(); self._ensure_logged_in(); assert self.repo is not None
        khata = self.repo.get_account(account_id)
        if not khata: raise NotFoundError("account not found")
        if khata.client_id != self.current_user_id: raise AuthorizationError("not your account")
        self._ensure_active(khata)
        if amount <= 0: raise ValidationError("amount must be positive")
        khata.balance += amount
        self.repo.update_account(khata); self.repo.save()
        return khata.to_dict()

    def withdraw(self, account_id: int, amount: float) -> Dict[str, Any]:
        self._ensure_connected(); self._ensure_logged_in(); assert self.repo is not None
        khata = self.repo.get_account(account_id)
        if not khata: raise NotFoundError("account not found")
        if khata.client_id != self.current_user_id: raise AuthorizationError("not your account")
        self._ensure_active(khata)
        if amount <= 0: raise ValidationError("amount must be positive")
        if khata.balance < amount: raise InsufficientFundsError("insufficient funds")
        khata.balance -= amount
        self.repo.update_account(khata); self.repo.save()
        return khata.to_dict()

    def transfer(self, from_account_id: int, to_account_id: int, amount: float) -> Dict[str, Any]:
        self._ensure_connected(); self._ensure_logged_in(); assert self.repo is not None
        if amount <= 0: raise ValidationError("amount must be positive")
        src = self.repo.get_account(from_account_id)
        dst = self.repo.get_account(to_account_id)
        if not src or not dst: raise NotFoundError("one or both accounts not found")
        if src.client_id != self.current_user_id: raise AuthorizationError("source account not yours")
        if src.currency != dst.currency: raise ValidationError("cross-currency transfer not supported")
        self._ensure_active(src); self._ensure_active(dst)
        if src.balance < amount: raise InsufficientFundsError("insufficient funds")
        src.balance -= amount; dst.balance += amount
        self.repo.update_account(src); self.repo.update_account(dst); self.repo.save()
        return {"from": src.to_dict(), "to": dst.to_dict()}

    # -------- Reports --------
    def list_all_clients(self) -> List[Dict[str, Any]]:
        self._ensure_connected(); assert self.repo is not None
        out = []
        for g in self.repo.list_clients():
            out.append({
                **g.to_public_dict(),
                "accounts": [k.to_dict() for k in self.repo.list_accounts_for_client(g.id)]
            })
        return out

    # -------- Helpers (Nepali names) --------
    def _naya_grahak(self, username: str, name: str, email: str, password: str) -> Grahak:
        namak_hex, hashx = hash_password(password)
        return Grahak(id=0, username=username, name=name, email=email, salt_hex=namak_hex, password_hash=hashx)

    def _naya_khata(self, *, client_id: int, type: AccountType, balance: float=0.0, currency: str="EUR", nickname: str="") -> Khata:
        return Khata(id=0, client_id=client_id, balance=balance, currency=currency, type=type, nickname=nickname)

    def _ensure_connected(self) -> None:
        if not self.connected or self.repo is None:
            raise NotConnectedError("call connect() first")

    def _ensure_logged_in(self) -> None:
        if self.current_user_id is None:
            raise AuthorizationError("login required")

    def _ensure_logged_out(self) -> None:
        if self.current_user_id is not None:
            raise StateError("already logged in")

    def _ensure_active(self, khata: Khata) -> None:
        if khata.status != AccountStatus.ACTIVE:
            raise StateError(f"account not active (status={khata.status})")
