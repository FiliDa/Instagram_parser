#!/usr/bin/env python3
"""
Простой скрипт для запуска Instagram Follower Bot
"""

import sys
import os

def main():
    """Запуск бота для сбора подписчиков"""
    try:
        # Проверяем наличие основного файла
        if not os.path.exists("instagram_follower_bot.py"):
            print("❌ Файл instagram_follower_bot.py не найден!")
            return
        
        # Импортируем и запускаем
        from instagram_follower_bot import main as run_bot
        run_bot()
        
    except KeyboardInterrupt:
        print("\n👋 Программа прервана пользователем")
    except Exception as e:
        print(f"❌ Ошибка запуска: {e}")

if __name__ == "__main__":
    main()
