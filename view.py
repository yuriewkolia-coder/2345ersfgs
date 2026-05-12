from typing import List, Optional
from datetime import datetime
from decimal import Decimal
from model import Account, Transaction, TransactionType


class BankView:
    """Класс для отображения информации пользователю"""

    @staticmethod
    def show_menu():
        """Отображение главного меню"""
        print("\n" + "=" * 60)
        print("🏦 BANK ACCOUNT SYSTEM - Банковская система")
        print("=" * 60)
        print("1. ➕ Создать счет")
        print("2. 📋 Показать все счета")
        print("3. 💰 Пополнить счет")
        print("4. 💸 Снять средства")
        print("5. 🔄 Перевести средства")
        print("6. 📊 История транзакций")
        print("7. 📈 Начислить проценты")
        print("8. 🔒 Закрыть счет")
        print("9. 💾 Сохранить данные")
        print("0. 🚪 Выход")
        print("=" * 60)

    @staticmethod
    def show_accounts(accounts: List[Account], title: str = "Счета"):
        """Отображение списка счетов"""
        if not accounts:
            print(f"\n❌ {title} не найдены")
            return

        print(f"\n📌 {title}:")
        print("-" * 60)
        for account in accounts:
            print(f"  {account}")
        print("-" * 60)
        print(f"📊 Всего: {len(accounts)} счетов")

    @staticmethod
    def show_account_details(account: Account):
        """Отображение деталей счета"""
        print("\n" + "=" * 60)
        print(f"💰 ДЕТАЛИ СЧЕТА #{account.account_number}")
        print("=" * 60)
        print(f"Тип счета: {account.get_account_type()}")
        print(f"Владелец: {account.owner_name}")
        print(f"Баланс: ${account.balance:.2f}")
        print(f"Статус: {'Активен ✅' if account.is_active else 'Закрыт 🔴'}")

        # Дополнительная информация для разных типов счетов
        from model import SavingsAccount, CreditAccount

        if isinstance(account, SavingsAccount):
            print(f"Процентная ставка: {account._interest_rate * 100:.1f}%")
            print(f"Снятий в этом месяце: {account._withdrawal_count}/{account._withdrawal_limit}")
        elif isinstance(account, CreditAccount):
            print(f"Кредитный лимит: ${account._credit_limit:.2f}")
            print(f"Доступно кредита: ${account.available_credit:.2f}")
            print(f"Процентная ставка: {account._interest_rate * 100:.1f}%")

        print("=" * 60)

    @staticmethod
    def show_transactions(transactions: List[Transaction], title: str = "История транзакций"):
        """Отображение транзакций"""
        if not transactions:
            print(f"\n❌ {title} пуста")
            return

        print(f"\n📜 {title}:")
        print("-" * 80)
        for transaction in transactions[:20]:  # Показываем последние 20
            print(f"  {transaction}")

        if len(transactions) > 20:
            print(f"\n  ... и еще {len(transactions) - 20} транзакций")
        print("-" * 80)
        print(f"📊 Всего: {len(transactions)} транзакций")

    @staticmethod
    def get_account_type() -> str:
        """Выбор типа счета"""
        print("\n--- Типы счетов ---")
        print("1. Расчетный счет (Checking Account)")
        print("2. Сберегательный счет (Savings Account)")
        print("3. Кредитный счет (Credit Account)")

        while True:
            choice = input("Выберите тип счета (1-3): ").strip()
            if choice == '1':
                return "checking"
            elif choice == '2':
                return "savings"
            elif choice == '3':
                return "credit"
            else:
                print("❌ Неверный выбор. Попробуйте снова.")

    @staticmethod
    def get_amount(prompt: str = "Введите сумму") -> Optional[Decimal]:
        """Ввод суммы"""
        try:
            amount = Decimal(input(f"{prompt}: $").strip())
            if amount <= 0:
                print("❌ Сумма должна быть положительной")
                return None
            return amount
        except Exception:
            print("❌ Неверный формат суммы")
            return None

    @staticmethod
    def get_account_id(prompt: str = "Введите ID счета") -> Optional[int]:
        """Ввод ID счета"""
        try:
            account_id = int(input(f"{prompt}: ").strip())
            return account_id
        except ValueError:
            print("❌ Неверный формат ID")
            return None

    @staticmethod
    def get_date_range() -> tuple:
        """Ввод диапазона дат"""
        print("\n--- Фильтр по дате ---")
        start_str = input("Начальная дата (ГГГГ-ММ-ДД, ENTER для пропуска): ").strip()
        end_str = input("Конечная дата (ГГГГ-ММ-ДД, ENTER для пропуска): ").strip()

        start_date = None
        end_date = None

        if start_str:
            try:
                start_date = datetime.strptime(start_str, "%Y-%m-%d")
            except ValueError:
                print("❌ Неверный формат начальной даты")

        if end_str:
            try:
                end_date = datetime.strptime(end_str, "%Y-%m-%d")
                end_date = end_date.replace(hour=23, minute=59, second=59)
            except ValueError:
                print("❌ Неверный формат конечной даты")

        return start_date, end_date

    @staticmethod
    def get_transaction_type() -> Optional[TransactionType]:
        """Выбор типа транзакции"""
        print("\n--- Типы транзакций ---")
        print("1. Пополнение")
        print("2. Снятие")
        print("3. Перевод")
        print("4. Проценты")
        print("5. Комиссия")
        print("0. Все типы")

        choice = input("Выберите тип (0-5): ").strip()

        types = {
            '1': TransactionType.DEPOSIT,
            '2': TransactionType.WITHDRAWAL,
            '3': TransactionType.TRANSFER,
            '4': TransactionType.INTEREST,
            '5': TransactionType.FEE
        }

        return types.get(choice)

    @staticmethod
    def get_owner_name() -> str:
        """Ввод имени владельца"""
        while True:
            name = input("Имя владельца счета: ").strip()
            if name:
                return name
            print("❌ Имя не может быть пустым")

    @staticmethod
    def get_initial_balance() -> Decimal:
        """Ввод начального баланса"""
        while True:
            try:
                balance = Decimal(input("Начальный баланс: $").strip())
                if balance >= 0:
                    return balance
                print("❌ Начальный баланс должен быть неотрицательным")
            except Exception:
                print("❌ Неверный формат суммы")

    @staticmethod
    def show_message(message: str, is_error: bool = False):
        """Отображение сообщения"""
        prefix = "❌" if is_error else "✅"
        print(f"{prefix} {message}")

    @staticmethod
    def show_statistics(total_balance: Decimal, accounts_count: int, transactions_count: int):
        """Отображение статистики"""
        print("\n" + "=" * 60)
        print("📊 СТАТИСТИКА СИСТЕМЫ")
        print("=" * 60)
        print(f"💰 Общий баланс: ${total_balance:.2f}")
        print(f"🏦 Количество счетов: {accounts_count}")
        print(f"📜 Количество транзакций: {transactions_count}")
        print("=" * 60)