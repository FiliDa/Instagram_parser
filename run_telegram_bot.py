#!/usr/bin/env python3
"""
Запуск Telegram Bot для Instagram Follower API
"""

import subprocess
import sys
import os

def main():
    print("🤖 Запуск Instagram Telegram Bot...")
    print("📱 Бот будет работать с API: http://localhost:8000")
    print("=" * 60)
    
    try:
        # Запускаем Telegram бота
        subprocess.run([sys.executable, "telegram_bot.py"])
    except KeyboardInterrupt:
        print("\n🛑 Telegram Bot остановлен")
    except Exception as e:
        print(f"❌ Ошибка запуска Telegram Bot: {e}")

if __name__ == "__main__":
    main()
