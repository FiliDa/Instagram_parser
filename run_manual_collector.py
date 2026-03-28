#!/usr/bin/env python3
"""
Простой скрипт для запуска ручного сборщика подписчиков
"""

import sys
import os

def main():
    """Запуск ручного сборщика подписчиков"""
    try:
        # Проверяем наличие основного файла
        if not os.path.exists("manual_followers_collector.py"):
            print("❌ Файл manual_followers_collector.py не найден!")
            return
        
        # Импортируем и запускаем
        from manual_followers_collector import main as run_collector
        run_collector()
        
    except KeyboardInterrupt:
        print("\n👋 Программа прервана пользователем")
    except Exception as e:
        print(f"❌ Ошибка запуска: {e}")

if __name__ == "__main__":
    main()
