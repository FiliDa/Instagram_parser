#!/bin/bash

echo "🚀 Установка и запуск Instagram Browser Automation"
echo "=================================================="

# Проверка Python
if ! command -v python3 &> /dev/null; then
    echo "❌ Python3 не найден. Установите Python3:"
    echo "   sudo apt update && sudo apt install python3 python3-pip"
    exit 1
fi

# Проверка pip
if ! command -v pip3 &> /dev/null; then
    echo "❌ pip3 не найден. Установите pip3:"
    echo "   sudo apt install python3-pip"
    exit 1
fi

# Установка зависимостей
echo "📦 Установка зависимостей..."
pip3 install -r requirements.txt

# Проверка Chrome
if ! command -v google-chrome &> /dev/null && ! command -v chromium-browser &> /dev/null; then
    echo "❌ Chrome/Chromium не найден. Установите:"
    echo "   sudo apt update && sudo apt install chromium-browser"
    echo "   или"
    echo "   wget -q -O - https://dl.google.com/linux/linux_signing_key.pub | sudo apt-key add -"
    echo "   echo 'deb [arch=amd64] http://dl.google.com/linux/chrome/deb/ stable main' | sudo tee /etc/apt/sources.list.d/google-chrome.list"
    echo "   sudo apt update && sudo apt install google-chrome-stable"
    exit 1
fi

# Установка ChromeDriver
echo "🔧 Установка ChromeDriver..."
pip3 install webdriver-manager

# Запуск скрипта
echo "🌐 Запуск браузера..."
python3 instagram_browser.py
