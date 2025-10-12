from __future__ import annotations
from typing import Dict, List, Optional
import json, os, time
from .models import Grahak, Khata

class BankRepository:
    """Repository: stores sabai data (clients/accounts) + JSON persistence."""
    def __init__(self, db_path: str):
        self.db_path = db_path
        self._grahak_map: Dict[int, Grahak] = {}
        self._khata_map: Dict[int, Khata]   = {}
        self._next_client_id = 1
        self._next_account_id = 1

    # ---------- Persistence ----------
    def load(self) -> None:
        if not os.path.exists(self.db_path):
            return
        with open(self.db_path, "r", encoding="utf-8") as f:
            data = json.load(f)
        for c in data.get("clients", []):
            grahak = Grahak.from_dict(c)
            self._grahak_map[grahak.id] = grahak
        for a in data.get("accounts", []):
            khata = Khata.from_dict(a)
            self._khata_map[khata.id] = khata
        self._next_client_id  = max([0]+list(self._grahak_map.keys())) + 1
        self._next_account_id = max([0]+list(self._khata_map.keys())) + 1

    def save(self) -> None:
        data = {
            "clients":  [g.to_dict() for g in self._grahak_map.values()],
            "accounts": [k.to_dict() for k in self._khata_map.values()],
            "saved_at": time.time(),
        }
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        with open(self.db_path, "w", encoding="utf-8") as f:
            json.dump(data, f, indent=2)

    # ---------- Client ops ----------
    def add_client(self, grahak: Grahak) -> Grahak:
        grahak.id = self._next_client_id; self._next_client_id += 1
        self._grahak_map[grahak.id] = grahak
        return grahak

    def get_client_by_username(self, username: str) -> Optional[Grahak]:
        for g in self._grahak_map.values():
            if g.username == username:
                return g
        return None

    def get_client(self, client_id: int) -> Optional[Grahak]:
        return self._grahak_map.get(client_id)

    def list_clients(self) -> List[Grahak]:
        return list(self._grahak_map.values())

    # ---------- Account ops ----------
    def add_account(self, khata: Khata) -> Khata:
        khata.id = self._next_account_id; self._next_account_id += 1
        self._khata_map[khata.id] = khata
        return khata

    def get_account(self, account_id: int) -> Optional[Khata]:
        return self._khata_map.get(account_id)

    def list_accounts_for_client(self, client_id: int) -> List[Khata]:
        return [k for k in self._khata_map.values() if k.client_id == client_id]

    def update_account(self, khata: Khata) -> None:
        self._khata_map[khata.id] = khata

    def delete_account(self, account_id: int) -> None:
        if account_id in self._khata_map:
            del self._khata_map[account_id]
