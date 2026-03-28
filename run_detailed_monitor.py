#!/usr/bin/env python3
"""
Простой скрипт для запуска детального Instagram монитора
"""

import sys
import os

def main():
    """Запуск детального монитора"""
    print("🚀 Запуск детального Instagram монитора...")
    
    try:
        # Импортируем и запускаем детальный монитор
        from detailed_instagram_monitor import DetailedInstagramMonitor
        
        monitor = DetailedInstagramMonitor()
        monitor.run()
        
    except ImportError as e:
        print(f"❌ Ошибка импорта: {e}")
        print("Убедитесь, что файл detailed_instagram_monitor.py находится в той же папке")
        return False
    except Exception as e:
        print(f"❌ Ошибка запуска: {e}")
        return False
    
    return True

if __name__ == "__main__":
    main()

