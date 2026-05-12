import json
import os
from datetime import datetime
from decimal import Decimal
from collections import deque
from abc import ABC, abstractmethod
from typing import List, Optional, Dict, Any
from enum import Enum


class TransactionType(Enum):
    """Типы транзакций"""
    DEPOSIT = "Deposit"
    WITHDRAWAL = "Withdrawal"
    TRANSFER = "Transfer"
    INTEREST = "Interest"
    FEE = "Fee"
    CREDIT = "Credit"


class Transaction:
    """Класс транзакции"""

    def __init__(self, transaction_id: int, account_id: int, amount: Decimal,
                 transaction_type: TransactionType, description: str = "",
                 from_account_id: Optional[int] = None, to_account_id: Optional[int] = None):
        self._id = transaction_id
        self._account_id = account_id
        self._amount = amount
        self._type = transaction_type
        self._description = description
        self._from_account_id = from_account_id
        self._to_account_id = to_account_id
        self._timestamp = datetime.now()

    @property
    def id(self) -> int:
        return self._id

    @property
    def account_id(self) -> int:
        return self._account_id

    @property
    def amount(self) -> Decimal:
        return self._amount

    @property
    def type(self) -> TransactionType:
        return self._type

    @property
    def description(self) -> str:
        return self._description

    @property
    def from_account_id(self) -> Optional[int]:
        return self._from_account_id

    @property
    def to_account_id(self) -> Optional[int]:
        return self._to_account_id

    @property
    def timestamp(self) -> datetime:
        return self._timestamp

    def to_dict(self) -> Dict[str, Any]:
        """Преобразование в словарь для JSON"""
        return {
            "id": self._id,
            "account_id": self._account_id,
            "amount": str(self._amount),
            "type": self._type.value,
            "description": self._description,
            "from_account_id": self._from_account_id,
            "to_account_id": self._to_account_id,
            "timestamp": self._timestamp.isoformat()
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]):
        """Создание транзакции из словаря"""
        transaction = cls(
            transaction_id=data["id"],
            account_id=data["account_id"],
            amount=Decimal(data["amount"]),
            transaction_type=TransactionType(data["type"]),
            description=data["description"],
            from_account_id=data.get("from_account_id"),
            to_account_id=data.get("to_account_id")
        )
        transaction._timestamp = datetime.fromisoformat(data["timestamp"])
        return transaction

    def __str__(self) -> str:
        type_icon = {
            TransactionType.DEPOSIT: "💰",
            TransactionType.WITHDRAWAL: "💸",
            TransactionType.TRANSFER: "🔄",
            TransactionType.INTEREST: "📈",
            TransactionType.FEE: "💳",
            TransactionType.CREDIT: "🏦"
        }.get(self._type, "⚪")

        sign = "+" if self._type in [TransactionType.DEPOSIT, TransactionType.INTEREST] else "-"

        return (f"{self._timestamp.strftime('%Y-%m-%d %H:%M')} | "
                f"{type_icon} {self._type.value:12} | "
                f"{sign}${abs(self._amount):.2f} | "
                f"{self._description[:30]}")


class Account(ABC):
    """Абстрактный базовый класс для счетов"""

    def __init__(self, account_id: int, account_number: str, owner_name: str, balance: Decimal = Decimal(0)):
        self._id = account_id
        self._account_number = account_number
        self._owner_name = owner_name
        self._balance = balance
        self._is_active = True
        self._created_at = datetime.now()

    @property
    def id(self) -> int:
        return self._id

    @property
    def account_number(self) -> str:
        return self._account_number

    @property
    def owner_name(self) -> str:
        return self._owner_name

    @owner_name.setter
    def owner_name(self, value: str):
        if not value or not value.strip():
            raise ValueError("Имя владельца не может быть пустым")
        self._owner_name = value.strip()

    @property
    def balance(self) -> Decimal:
        return self._balance

    @property
    def is_active(self) -> bool:
        return self._is_active

    def close_account(self):
        """Закрытие счета"""
        if self._balance > 0:
            raise ValueError(f"Невозможно закрыть счет #{self._account_number}: баланс положительный")
        self._is_active = False

    def deposit(self, amount: Decimal) -> bool:
        """Пополнение счета"""
        if amount <= 0:
            raise ValueError("Сумма пополнения должна быть положительной")
        if not self._is_active:
            raise ValueError("Счет закрыт")

        self._balance += amount
        return True

    def withdraw(self, amount: Decimal) -> bool:
        """Снятие средств"""
        if amount <= 0:
            raise ValueError("Сумма снятия должна быть положительной")
        if not self._is_active:
            raise ValueError("Счет закрыт")
        if amount > self._balance:
            raise ValueError(f"Недостаточно средств. Доступно: ${self._balance:.2f}")

        self._balance -= amount
        return True

    @abstractmethod
    def get_account_type(self) -> str:
        """Возвращает тип счета"""
        pass

    @abstractmethod
    def calculate_interest(self) -> Decimal:
        """Расчет процентов"""
        pass

    def to_dict(self) -> Dict[str, Any]:
        """Преобразование в словарь для JSON"""
        return {
            "class": self.__class__.__name__,
            "id": self._id,
            "account_number": self._account_number,
            "owner_name": self._owner_name,
            "balance": str(self._balance),
            "is_active": self._is_active,
            "created_at": self._created_at.isoformat()
        }

    @classmethod
    def from_dict(cls, data: Dict[str, Any]):
        """Создание счета из словаря"""
        account_class = data["class"]
        del data["class"]

        if account_class == "CheckingAccount":
            return CheckingAccount.from_dict(data)
        elif account_class == "SavingsAccount":
            return SavingsAccount.from_dict(data)
        elif account_class == "CreditAccount":
            return CreditAccount.from_dict(data)
        else:
            raise ValueError(f"Unknown account type: {account_class}")

    def __str__(self) -> str:
        status = "✅ Активен" if self._is_active else "🔴 Закрыт"
        return (f"#{self._account_number} | {self.get_account_type()} | "
                f"{self._owner_name} | ${self._balance:.2f} | {status}")


class CheckingAccount(Account):
    """Расчетный счет"""

    def __init__(self, account_id: int, account_number: str, owner_name: str,
                 balance: Decimal = Decimal(0), monthly_fee: Decimal = Decimal(5)):
        super().__init__(account_id, account_number, owner_name, balance)
        self._monthly_fee = monthly_fee

    def get_account_type(self) -> str:
        return "Расчетный счет"

    def calculate_interest(self) -> Decimal:
        return Decimal(0)  # Расчетные счета обычно не приносят проценты

    def apply_monthly_fee(self) -> Decimal:
        """Применение ежемесячной комиссии"""
        if self._is_active and self._balance >= self._monthly_fee:
            self._balance -= self._monthly_fee
            return self._monthly_fee
        return Decimal(0)

    def to_dict(self) -> Dict[str, Any]:
        data = super().to_dict()
        data["monthly_fee"] = str(self._monthly_fee)
        return data

    @classmethod
    def from_dict(cls, data: Dict[str, Any]):
        account = cls(
            account_id=data["id"],
            account_number=data["account_number"],
            owner_name=data["owner_name"],
            balance=Decimal(data["balance"]),
            monthly_fee=Decimal(data.get("monthly_fee", "5"))
        )
        account._is_active = data["is_active"]
        account._created_at = datetime.fromisoformat(data["created_at"])
        return account


class SavingsAccount(Account):
    """Сберегательный счет"""

    def __init__(self, account_id: int, account_number: str, owner_name: str,
                 balance: Decimal = Decimal(0), interest_rate: Decimal = Decimal(0.05)):
        super().__init__(account_id, account_number, owner_name, balance)
        self._interest_rate = interest_rate
        self._withdrawal_limit = 6  # Лимит снятий в месяц
        self._withdrawal_count = 0

    def get_account_type(self) -> str:
        return "Сберегательный счет"

    def calculate_interest(self) -> Decimal:
        """Расчет процентов (5% годовых)"""
        return self._balance * self._interest_rate / Decimal(12)

    def withdraw(self, amount: Decimal) -> bool:
        """Снятие с лимитом"""
        if self._withdrawal_count >= self._withdrawal_limit:
            raise ValueError(f"Превышен лимит снятий ({self._withdrawal_limit} в месяц)")

        result = super().withdraw(amount)
        if result:
            self._withdrawal_count += 1
        return result

    def reset_withdrawal_count(self):
        """Сброс счетчика снятий (ежемесячно)"""
        self._withdrawal_count = 0

    def to_dict(self) -> Dict[str, Any]:
        data = super().to_dict()
        data["interest_rate"] = str(self._interest_rate)
        data["withdrawal_count"] = self._withdrawal_count
        data["withdrawal_limit"] = self._withdrawal_limit
        return data

    @classmethod
    def from_dict(cls, data: Dict[str, Any]):
        account = cls(
            account_id=data["id"],
            account_number=data["account_number"],
            owner_name=data["owner_name"],
            balance=Decimal(data["balance"]),
            interest_rate=Decimal(data.get("interest_rate", "0.05"))
        )
        account._is_active = data["is_active"]
        account._created_at = datetime.fromisoformat(data["created_at"])
        account._withdrawal_count = data.get("withdrawal_count", 0)
        return account


class CreditAccount(Account):
    """Кредитный счет"""

    def __init__(self, account_id: int, account_number: str, owner_name: str,
                 balance: Decimal = Decimal(0), credit_limit: Decimal = Decimal(1000),
                 interest_rate: Decimal = Decimal(0.15)):
        super().__init__(account_id, account_number, owner_name, balance)
        self._credit_limit = credit_limit
        self._interest_rate = interest_rate
        self._debt = max(Decimal(0), -self._balance)  # Долг (если баланс отрицательный)

    def get_account_type(self) -> str:
        return "Кредитный счет"

    @property
    def available_credit(self) -> Decimal:
        """Доступный кредитный лимит"""
        if self._balance >= 0:
            return self._credit_limit
        else:
            return max(Decimal(0), self._credit_limit + self._balance)

    def withdraw(self, amount: Decimal) -> bool:
        """Снятие с учетом кредитного лимита"""
        if amount <= 0:
            raise ValueError("Сумма снятия должна быть положительной")
        if not self._is_active:
            raise ValueError("Счет закрыт")

        # Проверка кредитного лимита
        if self._balance - amount < -self._credit_limit:
            raise ValueError(f"Превышен кредитный лимит. Доступно: ${self.available_credit:.2f}")

        self._balance -= amount
        self._update_debt()
        return True

    def _update_debt(self):
        """Обновление суммы долга"""
        self._debt = max(Decimal(0), -self._balance)

    def calculate_interest(self) -> Decimal:
        """Расчет процентов по кредиту"""
        return self._debt * self._interest_rate / Decimal(12)

    def make_payment(self, amount: Decimal) -> bool:
        """Платеж по кредиту"""
        if amount <= 0:
            raise ValueError("Сумма платежа должна быть положительной")

        self._balance += amount
        self._update_debt()
        return True

    def to_dict(self) -> Dict[str, Any]:
        data = super().to_dict()
        data["credit_limit"] = str(self._credit_limit)
        data["interest_rate"] = str(self._interest_rate)
        data["debt"] = str(self._debt)
        return data

    @classmethod
    def from_dict(cls, data: Dict[str, Any]):
        account = cls(
            account_id=data["id"],
            account_number=data["account_number"],
            owner_name=data["owner_name"],
            balance=Decimal(data["balance"]),
            credit_limit=Decimal(data.get("credit_limit", "1000")),
            interest_rate=Decimal(data.get("interest_rate", "0.15"))
        )
        account._is_active = data["is_active"]
        account._created_at = datetime.fromisoformat(data["created_at"])
        account._debt = Decimal(data.get("debt", "0"))
        return account


class TransactionHistoryQueue:
    """Очередь транзакций"""

    def __init__(self, max_size: int = 1000):
        self._queue = deque(maxlen=max_size)

    def add_transaction(self, transaction: Transaction):
        """Добавление транзакции"""
        self._queue.append(transaction)

    def get_all_transactions(self) -> List[Transaction]:
        """Получение всех транзакций"""
        return list(self._queue)

    def get_transactions_by_account(self, account_id: int) -> List[Transaction]:
        """Фильтрация по счету"""
        return [t for t in self._queue if t.account_id == account_id]

    def get_transactions_by_date(self, start_date: datetime, end_date: datetime) -> List[Transaction]:
        """Фильтрация по дате"""
        return [t for t in self._queue if start_date <= t.timestamp <= end_date]

    def get_transactions_by_type(self, transaction_type: TransactionType) -> List[Transaction]:
        """Фильтрация по типу"""
        return [t for t in self._queue if t.type == transaction_type]

    def clear(self):
        """Очистка очереди"""
        self._queue.clear()

    def __len__(self) -> int:
        return len(self._queue)


class BankModel:
    """Модель банковской системы"""

    def __init__(self, filename: str = "bank_data.json"):
        self._accounts: Dict[int, Account] = {}
        self._transaction_queue = TransactionHistoryQueue()
        self._next_account_id = 1
        self._next_transaction_id = 1
        self._filename = filename
        self._load_data()

    def _load_data(self):
        """Загрузка данных из JSON"""
        if os.path.exists(self._filename):
            try:
                with open(self._filename, 'r', encoding='utf-8') as f:
                    data = json.load(f)

                    # Загрузка счетов
                    for account_data in data.get("accounts", []):
                        account = Account.from_dict(account_data)
                        self._accounts[account.id] = account
                        self._next_account_id = max(self._next_account_id, account.id + 1)

                    # Загрузка транзакций
                    for transaction_data in data.get("transactions", []):
                        transaction = Transaction.from_dict(transaction_data)
                        self._transaction_queue.add_transaction(transaction)
                        self._next_transaction_id = max(self._next_transaction_id, transaction.id + 1)

                    print(f"✅ Загружено {len(self._accounts)} счетов и {len(self._transaction_queue)} транзакций")
            except Exception as e:
                print(f"❌ Ошибка загрузки: {e}")
                self._accounts = {}

    def _save_data(self):
        """Сохранение данных в JSON"""
        try:
            data = {
                "accounts": [account.to_dict() for account in self._accounts.values()],
                "transactions": [t.to_dict() for t in self._transaction_queue.get_all_transactions()]
            }
            with open(self._filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
        except Exception as e:
            print(f"❌ Ошибка сохранения: {e}")

    def _add_transaction(self, account_id: int, amount: Decimal,
                         transaction_type: TransactionType, description: str = "",
                         from_account_id: Optional[int] = None,
                         to_account_id: Optional[int] = None):
        """Добавление транзакции в историю"""
        transaction = Transaction(
            transaction_id=self._next_transaction_id,
            account_id=account_id,
            amount=amount,
            transaction_type=transaction_type,
            description=description,
            from_account_id=from_account_id,
            to_account_id=to_account_id
        )
        self._transaction_queue.add_transaction(transaction)
        self._next_transaction_id += 1
        self._save_data()

    def create_account(self, account_type: str, owner_name: str,
                       initial_balance: Decimal = Decimal(0)) -> Account:
        """Создание нового счета"""
        account_number = f"{account_type[0]}{self._next_account_id:06d}"

        if account_type.lower() == "checking":
            account = CheckingAccount(self._next_account_id, account_number, owner_name, initial_balance)
        elif account_type.lower() == "savings":
            account = SavingsAccount(self._next_account_id, account_number, owner_name, initial_balance)
        elif account_type.lower() == "credit":
            account = CreditAccount(self._next_account_id, account_number, owner_name, initial_balance)
        else:
            raise ValueError(f"Неизвестный тип счета: {account_type}")

        self._accounts[account.id] = account
        self._next_account_id += 1

        # Добавление начальной транзакции
        if initial_balance > 0:
            self._add_transaction(account.id, initial_balance, TransactionType.DEPOSIT,
                                  "Начальный депозит")

        self._save_data()
        return account

    def get_account(self, account_id: int) -> Optional[Account]:
        """Получение счета по ID"""
        return self._accounts.get(account_id)

    def get_all_accounts(self) -> List[Account]:
        """Получение всех счетов"""
        return list(self._accounts.values())

    def deposit(self, account_id: int, amount: Decimal, description: str = "") -> bool:
        """Пополнение счета"""
        account = self.get_account(account_id)
        if not account:
            raise ValueError(f"Счет #{account_id} не найден")

        result = account.deposit(amount)
        if result:
            self._add_transaction(account_id, amount, TransactionType.DEPOSIT,
                                  description or "Пополнение счета")
            self._save_data()
        return result

    def withdraw(self, account_id: int, amount: Decimal, description: str = "") -> bool:
        """Снятие средств"""
        account = self.get_account(account_id)
        if not account:
            raise ValueError(f"Счет #{account_id} не найден")

        result = account.withdraw(amount)
        if result:
            self._add_transaction(account_id, -amount, TransactionType.WITHDRAWAL,
                                  description or "Снятие средств")
            self._save_data()
        return result

    def transfer(self, from_account_id: int, to_account_id: int, amount: Decimal,
                 description: str = "") -> bool:
        """Перевод между счетами"""
        from_account = self.get_account(from_account_id)
        to_account = self.get_account(to_account_id)

        if not from_account:
            raise ValueError(f"Счет отправителя #{from_account_id} не найден")
        if not to_account:
            raise ValueError(f"Счет получателя #{to_account_id} не найден")

        # Снятие со счета отправителя
        from_account.withdraw(amount)

        # Пополнение счета получателя
        to_account.deposit(amount)

        # Добавление транзакций
        self._add_transaction(from_account_id, -amount, TransactionType.TRANSFER,
                              description or f"Перевод на счет #{to_account.account_number}",
                              from_account_id=from_account_id, to_account_id=to_account_id)

        self._add_transaction(to_account_id, amount, TransactionType.TRANSFER,
                              description or f"Перевод со счета #{from_account.account_number}",
                              from_account_id=from_account_id, to_account_id=to_account_id)

        self._save_data()
        return True

    def apply_interest(self) -> Dict[int, Decimal]:
        """Начисление процентов по всем счетам"""
        interest_amounts = {}

        for account_id, account in self._accounts.items():
            if account.is_active:
                interest = account.calculate_interest()
                if interest > 0:
                    account.deposit(interest)
                    self._add_transaction(account_id, interest, TransactionType.INTEREST,
                                          f"Начисление процентов ({interest * 100:.2f}%)")
                    interest_amounts[account_id] = interest

        if interest_amounts:
            self._save_data()

        return interest_amounts

    def get_transactions(self, account_id: Optional[int] = None,
                         start_date: Optional[datetime] = None,
                         end_date: Optional[datetime] = None,
                         transaction_type: Optional[TransactionType] = None) -> List[Transaction]:
        """Получение транзакций с фильтрацией"""
        transactions = self._transaction_queue.get_all_transactions()

        if account_id is not None:
            transactions = [t for t in transactions if t.account_id == account_id]

        if start_date and end_date:
            transactions = [t for t in transactions if start_date <= t.timestamp <= end_date]

        if transaction_type is not None:
            transactions = [t for t in transactions if t.type == transaction_type]

        return sorted(transactions, key=lambda t: t.timestamp, reverse=True)

    def close_account(self, account_id: int) -> bool:
        """Закрытие счета"""
        account = self.get_account(account_id)
        if not account:
            return False

        account.close_account()
        self._save_data()
        return True

    def get_total_balance(self) -> Decimal:
        """Общий баланс всех счетов"""
        return sum(account.balance for account in self._accounts.values() if account.is_active)