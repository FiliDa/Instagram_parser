#!/usr/bin/env python3
"""
Запуск Instagram Follower API
"""

import subprocess
import sys
import os

def main():
    print("🚀 Запуск Instagram Follower API...")
    print("📡 API будет доступен по адресу: http://localhost:8000")
    print("📚 Документация: http://localhost:8000/docs")
    print("=" * 60)
    
    try:
        # Запускаем API
        subprocess.run([
            sys.executable, "-m", "uvicorn", 
            "instagram_api:app",
            "--host", "0.0.0.0",
            "--port", "8000",
            "--reload"
        ])
    except KeyboardInterrupt:
        print("\n🛑 API остановлен")
    except Exception as e:
        print(f"❌ Ошибка запуска API: {e}")

if __name__ == "__main__":
    main()
