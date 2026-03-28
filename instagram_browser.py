#!/usr/bin/env python3
"""
Скрипт для автоматизации Instagram браузера с авторизацией по куки
Открывает браузер, авторизуется и ждет закрытия пользователем
"""

import time
import json
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException

class InstagramBrowser:
    def __init__(self, cookies_file="cookies.json"):
        self.cookies_file = cookies_file
        self.driver = None
        
    def setup_driver(self):
        """Настройка Chrome драйвера"""
        chrome_options = Options()
        
        # Настройки для Linux
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        
        # Отключаем уведомления и автоматические загрузки
        chrome_options.add_argument("--disable-notifications")
        chrome_options.add_argument("--disable-popup-blocking")
        chrome_options.add_argument("--disable-extensions")
        
        # Пользовательский агент
        chrome_options.add_argument("--user-agent=Mozilla/5.0 (X11; Linux x86_64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        
        try:
            self.driver = webdriver.Chrome(options=chrome_options)
            print("✅ Браузер успешно запущен")
            return True
        except Exception as e:
            print(f"❌ Ошибка запуска браузера: {e}")
            return False
    
    def load_cookies(self):
        """Загрузка куки из файла"""
        try:
            with open(self.cookies_file, 'r', encoding='utf-8') as f:
                cookies = json.load(f)
            print(f"✅ Загружено {len(cookies)} куки из файла")
            return cookies
        except FileNotFoundError:
            print(f"❌ Файл {self.cookies_file} не найден")
            return None
        except json.JSONDecodeError:
            print(f"❌ Ошибка парсинга JSON в файле {self.cookies_file}")
            return None
    
    def set_cookies(self, cookies):
        """Установка куки в браузер"""
        try:
            # Сначала переходим на Instagram
            self.driver.get("https://www.instagram.com")
            time.sleep(3)
            
            # Устанавливаем каждое куки
            for cookie in cookies:
                try:
                    # Убираем лишние поля для Selenium
                    cookie_dict = {
                        'name': cookie['name'],
                        'value': cookie['value'],
                        'domain': cookie['domain'],
                        'path': cookie['path'],
                        'secure': cookie.get('secure', False),
                        'httpOnly': cookie.get('httpOnly', False)
                    }
                    
                    # Добавляем sameSite если есть
                    if 'sameSite' in cookie and cookie['sameSite']:
                        cookie_dict['sameSite'] = cookie['sameSite']
                    
                    self.driver.add_cookie(cookie_dict)
                    
                except Exception as e:
                    print(f"⚠️ Не удалось установить куки {cookie['name']}: {e}")
            
            print("✅ Куки установлены")
            return True
            
        except Exception as e:
            print(f"❌ Ошибка установки куки: {e}")
            return False
    
    def verify_auth(self):
        """Проверка авторизации"""
        try:
            # Перезагружаем страницу чтобы куки применились
            self.driver.refresh()
            time.sleep(5)
            
            # Проверяем наличие элементов авторизованного пользователя
            try:
                # Ищем кнопку профиля или другие элементы авторизованного состояния
                WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "a[href*='/direct/']"))
                )
                print("✅ Авторизация успешна!")
                return True
            except TimeoutException:
                # Проверяем альтернативные селекторы
                try:
                    WebDriverWait(self.driver, 5).until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, "svg[aria-label='Home']"))
                    )
                    print("✅ Авторизация успешна!")
                    return True
                except TimeoutException:
                    print("❌ Авторизация не удалась - не найдены элементы авторизованного состояния")
                    return False
                    
        except Exception as e:
            print(f"❌ Ошибка проверки авторизации: {e}")
            return False
    
    def wait_for_user_close(self):
        """Ожидание закрытия браузера пользователем"""
        print("\n🌐 Браузер открыт и готов к работе!")
        print("📝 Вы можете использовать консоль браузера для запуска скриптов парсинга")
        print("❌ Закройте браузер когда закончите работу")
        print("⏳ Ожидание закрытия браузера...")
        
        try:
            while True:
                # Проверяем, что браузер еще открыт
                self.driver.current_url
                time.sleep(1)
        except WebDriverException:
            print("✅ Браузер закрыт пользователем")
    
    def run(self):
        """Основной метод запуска"""
        print("🚀 Запуск Instagram браузера...")
        
        # Настройка драйвера
        if not self.setup_driver():
            return False
        
        # Загрузка куки
        cookies = self.load_cookies()
        if not cookies:
            return False
        
        # Установка куки
        if not self.set_cookies(cookies):
            return False
        
        # Проверка авторизации
        if not self.verify_auth():
            print("⚠️ Авторизация не удалась, но браузер остается открытым")
        
        # Ожидание закрытия пользователем
        self.wait_for_user_close()
        
        return True

def main():
    """Точка входа"""
    print("=" * 50)
    print("🤖 Instagram Browser Automation")
    print("=" * 50)
    
    browser = InstagramBrowser()
    browser.run()

if __name__ == "__main__":
    main()
