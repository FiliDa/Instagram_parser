#!/usr/bin/env python3
"""
Простой скрипт для запуска Instagram браузера с выбором целевой страницы
"""

import sys
import os

def main():
    """Запуск основного скрипта"""
    try:
        # Проверяем наличие основного файла
        if not os.path.exists("instagram_browser_with_target.py"):
            print("❌ Файл instagram_browser_with_target.py не найден!")
            return
        
        # Импортируем и запускаем
        from instagram_browser_with_target import main as run_browser
        run_browser()
        
    except KeyboardInterrupt:
        print("\n👋 Программа прервана пользователем")
    except Exception as e:
        print(f"❌ Ошибка запуска: {e}")

if __name__ == "__main__":
    main()
