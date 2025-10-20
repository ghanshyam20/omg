# bank_kit — OOP Banking Backend (Nepali touch)

This  package is  public API English for  (assignment ), Design Patterns: **Facade** (BankApp), **Repository** (BankRepository), light **Factory Method** (account creation).

## Quickstart
```python
from bank_kit import BankApp

bank = BankApp()
bank.connect(seed=True)   # first run ma Sita/Ram ko data bancha (JSON ma)

bank.register("ghans", "secret123", name="Ghanshyam", email="g@example.com")
bank.login("ghans", "secret123")

acc = bank.create_account(type="SAVINGS", nickname="Bachat")
bank.deposit(acc["id"], 300)
bank.withdraw(acc["id"], 50)
bank.transfer(acc["id"], 1, 25)   # e.g., transfer to Sita ko khata id=1 (seeded)

print(bank.list_all_clients())

bank.logout()
bank.disconnect()



## UML Class Diagram
```mermaid
classDiagram
  direction LR
  class BankApp {
    - db_dir: str
    - repo: BankRepository
    - connected: bool
    - current_user_id: int?
    + connect(seed: bool): void
    + disconnect(): void
    + register(username: str, password: str, name: str, email: str): dict
    + login(username: str, password: str): dict
    + logout(): void
    + create_account(type: str, currency: str, nickname: str): dict
    + get_account(account_id: int): dict
    + list_accounts(): List~dict~
    + update_account(account_id: int, nickname: str?, status: str?): dict
    + delete_account(account_id: int): void
    + deposit(account_id: int, amount: float): dict
    + withdraw(account_id: int, amount: float): dict
    + transfer(from_id: int, to_id: int, amount: float): dict
    + list_all_clients(): List~dict~
  }

  class BankRepository {
    - db_path: str
    - clients: Dict~int, Client~
    - accounts: Dict~int, Account~
    - _next_client_id: int
    - _next_account_id: int
    + load(): void
    + save(): void
    + add_client(client: Client): Client
    + get_client(id: int): Client?
    + get_client_by_username(username: str): Client?
    + list_clients(): List~Client~
    + add_account(account: Account): Account
    + get_account(id: int): Account?
    + list_accounts_for_client(client_id: int): List~Account~
    + update_account(account: Account): void
    + delete_account(id: int): void
  }

  class Client {
    + id: int
    + username: str
    + name: str
    + email: str
    + salt_hex: str
    + password_hash: str
    + created_at: float
  }

  class Account {
    + id: int
    + client_id: int
    + balance: float
    + currency: str
    + type: AccountType
    + nickname: str
    + status: AccountStatus
    + created_at: float
  }

  class AccountType { <<enumeration>> CHECKING SAVINGS }
  class AccountStatus { <<enumeration>> ACTIVE FROZEN CLOSED }

  BankApp --> BankRepository : uses (Facade)
  BankRepository "1" o--> "*" Client : stores
  BankRepository "1" o--> "*" Account : stores
  Account --> AccountType
  Account --> AccountStatus
# omg



bank_kit — OOP Banking Backend

A small, testable Python package that exposee a clear public API for banking actions.
It uses solid OOP design with a Facade (BankApp) and a Repository (BankRepository) for persistence.



Why i use this package ?
1)Meets the breif:connect, register, login,logout,account Crud, deposit,withdraw, transfter, list_all_clients, disconnect.
2)Simulates web data: connect(seed=True) seeds demo users/accounts as if fetched from the web, and persists to a JSON file.
3)small adn readable:dataclasses, enums, types exceptions , docstrings.



Install / Run

python3 --version   # 3.8+
python3 -m venv .venv
source .venv/bin/activate    # Windows: .venv\Scripts\Activate.ps1
python -q



quick stars

from bank_kit import BankApp

bank = BankApp()
bank.connect(seed=True)  # seeds demo data and creates ~/.bank_kit/bank_data.json

bank.register("ghans", "secret123", name="Ghanshyam", email="ghan@example.com")
bank.login("ghans", "secret123")

acc = bank.create_account(type="SAVINGS", nickname="Bachat")
bank.deposit(acc["id"], 300)
bank.withdraw(acc["id"], 50)
bank.transfer(acc["id"], 1, 25)  # to a seeded account

print(bank.list_accounts())
print(bank.list_all_clients())

bank.logout()
bank.disconnect()



BankApp)


Public API()
*connect(seed: bool = True) -> None
Connects to the “database”. On first run with seed=True, seeds demo clients/accounts and saves to JSON.

&disconnect() -> None
Saves and clears state.

register(username, password, name="", email="") -> dict
Only allowed when logged out. Creates a new client + a default checking account.

login(username, password) -> dict
Only allowed when logged out.

logout() -> None
Only allowed when logged in.

create_account(type="CHECKING"|"SAVINGS", currency="EUR", nickname="") -> dict

get_account(account_id: int) -> dict

list_accounts() -> list[dict]

update_account(account_id: int, *, nickname: str|None=None, status: str|None=None) -> dict

delete_account(account_id: int) -> None
Fails if balance is not zero.

deposit(account_id: int, amount: float) -> dict

withdraw(account_id: int, amount: float) -> dict

transfer(from_account_id: int, to_account_id: int, amount: float) -> dict
Same-currency, validates ownership and funds.

list_all_clients() -> list[dict]
All clients with their accounts.

Design and Patters 
* Facade_Bankapp is the simple entry point for all operations here i have used.
* Repository _bankResposity isolaetes or locke file Input and output memory storgae
*Light - this methids create domain objects consistently .


Data Model:

*Client (Grahak) — users of the system

*Account (Khata) — checking/savings account, with status and balance

*AccountType enum — CHECKING, SAVINGS

*AccountStatus enum — ACTIVE, FROZEN, CLOSED


I am implementing thiscontinue but my github is not working well it will be uploead soon , if you are reading this message joa, i will update it soon when i fix  , to be continue  ...............

# omg
