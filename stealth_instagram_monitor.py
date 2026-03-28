#!/usr/bin/env python3
"""
Стелс Instagram Monitor - Максимальный обход детекции Instagram
Специальные методы для обхода обнаружения автоматизации
"""

import time
import json
import os
import re
import random
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException, NoSuchElementException
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys

class StealthInstagramMonitor:
    def __init__(self, cookies_file="cookies.json"):
        self.cookies_file = cookies_file
        self.driver = None
        self.target_page = None
        self.username = None
        
    def setup_stealth_driver(self):
        """Настройка максимально скрытного Chrome драйвера"""
        print("🥷 Настройка стелс браузера...")
        
        chrome_options = Options()
        
        # Базовые настройки
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1366,768")  # Стандартное разрешение
        chrome_options.add_argument("--disable-notifications")
        chrome_options.add_argument("--disable-popup-blocking")
        chrome_options.add_argument("--disable-extensions")
        
        # МАКСИМАЛЬНЫЙ ОБХОД ДЕТЕКЦИИ
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        # Дополнительные стелс настройки
        chrome_options.add_argument("--disable-web-security")
        chrome_options.add_argument("--allow-running-insecure-content")
        chrome_options.add_argument("--disable-features=VizDisplayCompositor")
        chrome_options.add_argument("--disable-ipc-flooding-protection")
        chrome_options.add_argument("--disable-renderer-backgrounding")
        chrome_options.add_argument("--disable-backgrounding-occluded-windows")
        chrome_options.add_argument("--disable-client-side-phishing-detection")
        chrome_options.add_argument("--disable-sync")
        chrome_options.add_argument("--disable-default-apps")
        chrome_options.add_argument("--disable-background-timer-throttling")
        chrome_options.add_argument("--disable-background-networking")
        chrome_options.add_argument("--disable-breakpad")
        chrome_options.add_argument("--disable-hang-monitor")
        chrome_options.add_argument("--disable-prompt-on-repost")
        chrome_options.add_argument("--disable-domain-reliability")
        chrome_options.add_argument("--disable-component-extensions-with-background-pages")
        chrome_options.add_argument("--disable-background-mode")
        chrome_options.add_argument("--disable-features=TranslateUI")
        chrome_options.add_argument("--disable-ipc-flooding-protection")
        
        # Реалистичный User-Agent
        user_agents = [
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/119.0.0.0 Safari/537.36",
            "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/118.0.0.0 Safari/537.36"
        ]
        chrome_options.add_argument(f"--user-agent={random.choice(user_agents)}")
        
        # Попытка использовать профиль пользователя
        try:
            import os
            username = os.getenv('USERNAME') or os.getenv('USER')
            if username:
                user_data_dir = f"C:/Users/{username}/AppData/Local/Google/Chrome/User Data"
                if os.path.exists(user_data_dir):
                    chrome_options.add_argument(f"user-data-dir={user_data_dir}")
                    chrome_options.add_argument("profile-directory=Default")
                    print("✅ Используем профиль пользователя Chrome")
        except:
            print("⚠️ Не удалось использовать профиль пользователя Chrome")
        
        try:
            self.driver = webdriver.Chrome(options=chrome_options)
            
            # МАКСИМАЛЬНЫЙ ОБХОД ДЕТЕКЦИИ
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            self.driver.execute_script("Object.defineProperty(navigator, 'plugins', {get: () => [1, 2, 3, 4, 5]})")
            self.driver.execute_script("Object.defineProperty(navigator, 'languages', {get: () => ['en-US', 'en']})")
            self.driver.execute_script("Object.defineProperty(navigator, 'permissions', {get: () => ({query: () => Promise.resolve({state: 'granted'})})})")
            self.driver.execute_script("Object.defineProperty(navigator, 'platform', {get: () => 'Win32'})")
            self.driver.execute_script("Object.defineProperty(navigator, 'hardwareConcurrency', {get: () => 4})")
            self.driver.execute_script("Object.defineProperty(navigator, 'deviceMemory', {get: () => 8})")
            
            print("✅ Стелс браузер запущен")
            return True
        except Exception as e:
            print(f"❌ Ошибка запуска стелс браузера: {e}")
            return False
    
    def human_like_delay(self, min_seconds=1, max_seconds=5):
        """Человекоподобная задержка"""
        delay = random.uniform(min_seconds, max_seconds)
        time.sleep(delay)
    
    def simulate_reading_behavior(self):
        """Симуляция чтения страницы"""
        # Случайная прокрутка
        scroll_amount = random.randint(100, 500)
        self.driver.execute_script(f"window.scrollBy(0, {scroll_amount});")
        self.human_like_delay(1, 3)
        
        # Случайное движение мыши
        try:
            actions = ActionChains(self.driver)
            for _ in range(random.randint(1, 3)):
                x_offset = random.randint(-50, 50)
                y_offset = random.randint(-50, 50)
                actions.move_by_offset(x_offset, y_offset)
                actions.perform()
                time.sleep(random.uniform(0.1, 0.5))
        except:
            pass
    
    def stealth_navigation(self, url):
        """Стелс навигация к странице"""
        print(f"🥷 Стелс переход на: {url}")
        
        # Случайная задержка перед переходом
        self.human_like_delay(2, 5)
        
        # Переход на страницу
        self.driver.get(url)
        
        # Симуляция чтения
        self.simulate_reading_behavior()
        
        # Дополнительная случайная задержка
        self.human_like_delay(3, 8)
        
        print("✅ Стелс переход завершен")
    
    def stealth_click_followers(self):
        """Стелс нажатие на кнопку подписчиков"""
        print("🥷 Стелс поиск кнопки подписчиков...")
        
        # Случайная задержка
        self.human_like_delay(2, 4)
        
        # Симуляция чтения страницы
        self.simulate_reading_behavior()
        
        followers_selectors = [
            "a[href*='/followers/']",
            "a[href*='followers']",
            "//a[contains(text(), 'подписчиков')]",
            "//a[contains(text(), 'followers')]",
            "//span[contains(text(), 'подписчиков')]/parent::a",
            "//span[contains(text(), 'followers')]/parent::a"
        ]
        
        followers_button = None
        
        for selector in followers_selectors:
            try:
                if selector.startswith("//"):
                    followers_button = WebDriverWait(self.driver, 10).until(
                        EC.element_to_be_clickable((By.XPATH, selector))
                    )
                else:
                    followers_button = WebDriverWait(self.driver, 10).until(
                        EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
                    )
                
                if followers_button:
                    print(f"✅ Найдена кнопка подписчиков: {selector}")
                    break
            except:
                continue
        
        if not followers_button:
            print("❌ Кнопка подписчиков не найдена!")
            return False
        
        # Стелс клик
        try:
            # Плавная прокрутка к кнопке
            self.driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", followers_button)
            self.human_like_delay(1, 2)
            
            # Симуляция движения мыши
            self.simulate_reading_behavior()
            
            # Человекоподобный клик
            actions = ActionChains(self.driver)
            actions.move_to_element(followers_button).pause(random.uniform(0.2, 0.5)).click().perform()
            
            print("✅ Стелс клик по кнопке подписчиков выполнен")
            
            # Задержка после клика
            self.human_like_delay(3, 6)
            
            return True
            
        except Exception as e:
            print(f"❌ Ошибка стелс клика: {e}")
            return False
    
    def stealth_collect_followers(self):
        """Стелс сбор подписчиков"""
        print("🥷 Стелс сбор подписчиков...")
        
        # Проверяем диалог
        try:
            dialog = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, 'div[role="dialog"]'))
            )
            print("✅ Диалог подписчиков найден")
        except:
            print("❌ Диалог подписчиков не найден")
            return []
        
        # Стелс JS скрипт для сбора
        stealth_js = """
        (async () => {
            const sleep = (ms) => new Promise(r => setTimeout(r, ms));
            
            const getAllProfileLinks = () => {
                const dialog = document.querySelector('div[role="dialog"]');
                if (!dialog) return [];
                return Array.from(dialog.querySelectorAll('a[href*="/"]'));
            };
            
            const extractUsername = (href) => {
                try {
                    const parts = href.split('/').filter(Boolean);
                    const last = parts.pop();
                    if (!last) return null;
                    if (last.includes('?')) return last.split('?')[0];
                    return last;
                } catch {
                    return null;
                }
            };
            
            const usernames = new Set();
            let scrollAttempts = 0;
            const maxScrollAttempts = 30; // Ограниченное количество для стелс режима
            
            const collectNow = () => {
                for (const link of getAllProfileLinks()) {
                    const u = extractUsername(link.href);
                    if (!u) continue;
                    if (/^(explore|reels|direct|accounts|about|legal|privacy|help|emails|p|stories)$/i.test(u)) continue;
                    usernames.add(u);
                }
            };
            
            const dialog = document.querySelector('div[role="dialog"]');
            if (!dialog) return [];
            
            const scrollBox = dialog.querySelector('*[style*="overflow"]') || dialog;
            
            console.log('Стелс сбор подписчиков...');
            
            // Начальная задержка
            await sleep(2000);
            collectNow();
            
            while (scrollAttempts < maxScrollAttempts) {
                const beforeScroll = usernames.size;
                
                // Очень медленная прокрутка
                const scrollAmount = Math.floor(Math.random() * 100) + 50;
                scrollBox.scrollTop += scrollAmount;
                await sleep(Math.random() * 2000 + 1000); // 1-3 секунды
                
                collectNow();
                
                const afterScroll = usernames.size;
                scrollAttempts++;
                
                console.log(`Стелс прокрутка ${scrollAttempts}: собрано ${afterScroll} пользователей`);
                
                if (afterScroll === beforeScroll) {
                    break;
                }
                
                // Случайная длинная пауза
                if (Math.random() < 0.5) {
                    await sleep(Math.random() * 5000 + 2000); // 2-7 секунд
                }
            }
            
            console.log('Стелс сбор завершен: ' + usernames.size + ' пользователей');
            return Array.from(usernames);
        })();
        """
        
        try:
            # Устанавливаем таймаут
            self.driver.set_script_timeout(300)  # 5 минут
            
            result = self.driver.execute_async_script(f"""
                const callback = arguments[arguments.length - 1];
                const script = {stealth_js};
                script.then(result => {{
                    callback(result);
                }}).catch(error => {{
                    console.error('Ошибка стелс скрипта:', error);
                    callback([]);
                }});
            """)
            
            if result and len(result) > 0:
                print(f"✅ Стелс сбор завершен: {len(result)} подписчиков")
                return result
            else:
                print("❌ Стелс сбор не удался")
                return []
                
        except Exception as e:
            print(f"❌ Ошибка стелс сбора: {e}")
            return []
    
    def run_stealth_test(self):
        """Запуск стелс теста"""
        print("🥷 СТЕЛС INSTAGRAM MONITOR")
        print("=" * 50)
        
        # Настройка браузера
        if not self.setup_stealth_driver():
            return False
        
        # Получение целевой страницы
        print("\n🎯 Введите Instagram страницу для стелс тестирования:")
        user_input = input("👉 Введите страницу: ").strip()
        
        if user_input.startswith("https://www.instagram.com/"):
            target_url = user_input
        elif user_input.startswith("@"):
            username = user_input[1:]
            target_url = f"https://www.instagram.com/{username}/"
        else:
            target_url = f"https://www.instagram.com/{user_input}/"
        
        print(f"✅ Целевая страница: {target_url}")
        
        # Стелс навигация
        self.stealth_navigation(target_url)
        
        # Стелс клик на подписчиков
        if not self.stealth_click_followers():
            return False
        
        # Стелс сбор
        followers = self.stealth_collect_followers()
        
        if followers:
            print(f"🎉 Стелс тест успешен! Собрано {len(followers)} подписчиков")
            print(f"📋 Первые 10: {followers[:10]}")
        else:
            print("❌ Стелс тест не удался")
        
        # Ожидание перед закрытием
        print("\n⏳ Нажмите Enter для закрытия браузера...")
        input()
        
        try:
            self.driver.quit()
            print("✅ Стелс браузер закрыт")
        except:
            pass
        
        return len(followers) > 0

def main():
    """Точка входа"""
    monitor = StealthInstagramMonitor()
    success = monitor.run_stealth_test()
    
    if success:
        print("\n🎉 СТЕЛС ТЕСТ ПРОЙДЕН УСПЕШНО!")
    else:
        print("\n❌ СТЕЛС ТЕСТ НЕ ПРОЙДЕН!")

if __name__ == "__main__":
    main()

