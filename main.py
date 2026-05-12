#!/usr/bin/env python3
"""
Bank Account System
Console-based banking system with multiple account types, transactions, and JSON storage
"""

from controller import BankController


def main():
    """Главная функция"""
    print("\n" + "=" * 60)
    print("🏦 ЗАПУСК BANK ACCOUNT SYSTEM")
    print("=" * 60)
    print("Версия 1.0")
    print("Разработано с использованием MVC, ООП и очередей")
    print("=" * 60)

    app = BankController()
    app.run()


if __name__ == "__main__":
    main()