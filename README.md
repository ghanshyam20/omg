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
