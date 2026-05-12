from typing import Optional
from datetime import datetime
from decimal import Decimal
from model import BankModel, TransactionType
from view import BankView


class BankController:
    """Контроллер банковской системы"""

    def __init__(self):
        self.model = BankModel()
        self.view = BankView()
        self.running = True

    def run(self):
        """Запуск главного цикла"""
        while self.running:
            self.view.show_menu()
            choice = input("\nВыберите действие: ").strip()
            self.handle_choice(choice)

    def handle_choice(self, choice: str):
        """Обработка выбора пользователя"""
        handlers = {
            '1': self.create_account,
            '2': self.show_all_accounts,
            '3': self.deposit_money,
            '4': self.withdraw_money,
            '5': self.transfer_money,
            '6': self.show_transactions,
            '7': self.apply_interest,
            '8': self.close_account,
            '9': self.save_data,
            '0': self.exit_app
        }

        handler = handlers.get(choice)
        if handler:
            handler()
        else:
            self.view.show_message("Неверный выбор", is_error=True)

    def create_account(self):
        """Создание нового счета"""
        self.view.show_message("\n--- Создание нового счета ---")

        account_type = self.view.get_account_type()
        owner_name = self.view.get_owner_name()
        initial_balance = self.view.get_initial_balance()

        try:
            account = self.model.create_account(account_type, owner_name, initial_balance)
            self.view.show_message(f"Счет успешно создан!")
            self.view.show_account_details(account)
        except Exception as e:
            self.view.show_message(str(e), is_error=True)

    def show_all_accounts(self):
        """Показать все счета"""
        accounts = self.model.get_all_accounts()
        if accounts:
            self.view.show_accounts(accounts, "Все счета")

            # Показать статистику
            total_balance = self.model.get_total_balance()
            transactions_count = len(self.model.get_transactions())
            self.view.show_statistics(total_balance, len(accounts), transactions_count)
        else:
            self.view.show_message("Нет открытых счетов", is_error=True)

    def deposit_money(self):
        """Пополнение счета"""
        account_id = self.view.get_account_id("Введите ID счета для пополнения")
        if account_id is None:
            return

        account = self.model.get_account(account_id)
        if not account:
            self.view.show_message(f"Счет #{account_id} не найден", is_error=True)
            return

        self.view.show_account_details(account)

        amount = self.view.get_amount("Введите сумму пополнения")
        if amount is None:
            return

        description = input("Описание (ENTER для пропуска): ").strip()

        try:
            self.model.deposit(account_id, amount, description)
            self.view.show_message(f"Счет #{account.account_number} пополнен на ${amount:.2f}")
            self.view.show_account_details(self.model.get_account(account_id))
        except Exception as e:
            self.view.show_message(str(e), is_error=True)

            def withdraw_money(self):
                """Снятие средств"""
                account_id = self.view.get_account_id("Введите ID счета для снятия")
                if account_id is None:
                    return

                account = self.model.get_account(account_id)
                if not account:
                    self.view.show_message(f"Счет #{account_id} не найден", is_error=True)
                    return

                self.view.show_account_details(account)

                amount = self.view.get_amount("Введите сумму снятия")
                if amount is None:
                    return

                description = input("Описание (ENTER для пропуска): ").strip()

                try:
                    self.model.withdraw(account_id, amount, description)
                    self.view.show_message(f"Со счета #{account.account_number} снято ${amount:.2f}")
                    self.view.show_account_details(self.model.get_account(account_id))
                except Exception as e:
                    self.view.show_message(str(e), is_error=True)

            def transfer_money(self):
                """Перевод между счетами"""
                from_account_id = self.view.get_account_id("Введите ID счета отправителя")
                if from_account_id is None:
                    return

                from_account = self.model.get_account(from_account_id)
                if not from_account:
                    self.view.show_message(f"Счет #{from_account_id} не найден", is_error=True)
                    return

                to_account_id = self.view.get_account_id("Введите ID счета получателя")
                if to_account_id is None:
                    return

                to_account = self.model.get_account(to_account_id)
                if not to_account:
                    self.view.show_message(f"Счет #{to_account_id} не найден", is_error=True)
                    return

                self.view.show_account_details(from_account)
                print("\n→ Получатель:")
                self.view.show_account_details(to_account)

                amount = self.view.get_amount("Введите сумму перевода")
                if amount is None:
                    return

                description = input("Описание (ENTER для пропуска): ").strip()

                try:
                    self.model.transfer(from_account_id, to_account_id, amount, description)
                    self.view.show_message(
                        f"Переведено ${amount:.2f} со счета #{from_account.account_number} на счет #{to_account.account_number}")
                    self.view.show_account_details(self.model.get_account(from_account_id))
                except Exception as e:
                    self.view.show_message(str(e), is_error=True)

            def show_transactions(self):
                """Показать историю транзакций с фильтрацией"""
                print("\n--- Фильтрация транзакций ---")
                print("Фильтровать по счету?")
                filter_by_account = input("Да/Нет (y/n): ").strip().lower() == 'y'

                account_id = None
                if filter_by_account:
                    account_id = self.view.get_account_id("Введите ID счета")
                    if account_id is None:
                        return

                    account = self.model.get_account(account_id)
                    if not account:
                        self.view.show_message(f"Счет #{account_id} не найден", is_error=True)
                        return

                # Фильтр по дате
                start_date, end_date = self.view.get_date_range()

                # Фильтр по типу
                transaction_type = self.view.get_transaction_type()

                transactions = self.model.get_transactions(
                    account_id=account_id,
                    start_date=start_date,
                    end_date=end_date,
                    transaction_type=transaction_type
                )

                if transactions:
                    title = "История транзакций"
                    if account_id:
                        account = self.model.get_account(account_id)
                        title = f"Транзакции счета #{account.account_number}"
                    self.view.show_transactions(transactions, title)
                else:
                    self.view.show_message("Транзакции не найдены", is_error=True)

            def apply_interest(self):
                """Начисление процентов"""
                confirm = input("Начислить проценты по всем счетам? (y/n): ").strip().lower()

                if confirm != 'y':
                    self.view.show_message("Операция отменена")
                    return

                try:
                    interest_amounts = self.model.apply_interest()
                    if interest_amounts:
                        self.view.show_message(f"Проценты начислены на {len(interest_amounts)} счетов")
                        total_interest = sum(interest_amounts.values())
                        self.view.show_message(f"Общая сумма процентов: ${total_interest:.2f}")
                    else:
                        self.view.show_message("Нет счетов для начисления процентов")
                except Exception as e:
                    self.view.show_message(str(e), is_error=True)

            def close_account(self):
                """Закрытие счета"""
                account_id = self.view.get_account_id("Введите ID счета для закрытия")
                if account_id is None:
                    return

                account = self.model.get_account(account_id)
                if not account:
                    self.view.show_message(f"Счет #{account_id} не найден", is_error=True)
                    return

                self.view.show_account_details(account)

                if account.balance > 0:
                    self.view.show_message(f"Внимание: на счете осталось ${account.balance:.2f}", is_error=True)
                    withdraw_all = input("Снять все средства и закрыть счет? (y/n): ").strip().lower()

                    if withdraw_all == 'y':
                        try:
                            self.model.withdraw(account_id, account.balance, "Закрытие счета")
                        except Exception as e:
                            self.view.show_message(str(e), is_error=True)
                            return

                confirm = input(f"Закрыть счет #{account.account_number}? (y/n): ").strip().lower()

                if confirm == 'y':
                    try:
                        self.model.close_account(account_id)
                        self.view.show_message(f"Счет #{account.account_number} закрыт")
                    except Exception as e:
                        self.view.show_message(str(e), is_error=True)
                else:
                    self.view.show_message("Операция отменена")

            def save_data(self):
                """Сохранение данных"""
                self.model._save_data()
                self.view.show_message("Данные сохранены")

            def exit_app(self):
                """Выход из приложения"""
                self.view.show_message("До свидания!")
                self.running = False