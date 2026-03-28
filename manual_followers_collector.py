#!/usr/bin/env python3
"""
Ручной сборщик подписчиков Instagram
Открывает браузер, позволяет пользователю вручную открыть список подписчиков,
затем автоматически собирает и сохраняет данные
"""

import time
import json
import os
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException

class ManualFollowersCollector:
    def __init__(self, cookies_file="cookies.json"):
        self.cookies_file = cookies_file
        self.driver = None
        self.username = None
        
    def get_target_page(self):
        """Получение целевой страницы от пользователя"""
        print("\n" + "=" * 60)
        print("🎯 РУЧНОЙ СБОР ПОДПИСЧИКОВ INSTAGRAM")
        print("=" * 60)
        print("Введите Instagram страницу пользователя для сбора подписчиков:")
        print("Примеры:")
        print("  - @username")
        print("  - username")
        print("  - https://www.instagram.com/username/")
        print()
        
        while True:
            user_input = input("👉 Введите страницу: ").strip()
            
            if not user_input:
                print("❌ Пустой ввод! Попробуйте еще раз.")
                continue
                
            # Обработка различных форматов ввода
            target_url = self.process_user_input(user_input)
            
            if target_url:
                self.target_page = target_url
                # Извлекаем username из URL
                self.username = self.extract_username_from_url(target_url)
                print(f"✅ Целевая страница: {target_url}")
                print(f"👤 Username: {self.username}")
                return True
            else:
                print("❌ Неверный формат! Попробуйте еще раз.")
    
    def process_user_input(self, user_input):
        """Обработка пользовательского ввода и формирование URL"""
        user_input = user_input.strip()
        
        # Если уже полный URL
        if user_input.startswith("https://www.instagram.com/"):
            return user_input
        
        # Если начинается с @
        if user_input.startswith("@"):
            username = user_input[1:]
            return f"https://www.instagram.com/{username}/"
        
        # Если просто username
        if "/" not in user_input and not user_input.startswith("http"):
            return f"https://www.instagram.com/{user_input}/"
        
        return None
    
    def extract_username_from_url(self, url):
        """Извлечение username из URL"""
        try:
            # Убираем https://www.instagram.com/ и /
            parts = url.replace("https://www.instagram.com/", "").rstrip("/")
            # Берем первую часть до /
            username = parts.split("/")[0]
            return username
        except:
            return "unknown_user"
    
    def setup_driver(self):
        """Настройка Chrome драйвера"""
        chrome_options = Options()
        
        # Настройки для Windows
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        
        # Отключаем уведомления и автоматические загрузки
        chrome_options.add_argument("--disable-notifications")
        chrome_options.add_argument("--disable-popup-blocking")
        chrome_options.add_argument("--disable-extensions")
        
        # Пользовательский агент для Windows
        chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        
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
                WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "a[href*='/direct/']"))
                )
                print("✅ Авторизация успешна!")
                return True
            except TimeoutException:
                try:
                    WebDriverWait(self.driver, 5).until(
                        EC.presence_of_element_located((By.CSS_SELECTOR, "svg[aria-label='Home']"))
                    )
                    print("✅ Авторизация успешна!")
                    return True
                except TimeoutException:
                    print("⚠️ Авторизация не удалась, но продолжаем работу")
                    return True
                    
        except Exception as e:
            print(f"⚠️ Ошибка проверки авторизации: {e}")
            return True
    
    def open_target_page(self):
        """Открытие целевой страницы"""
        try:
            print(f"\n🌐 Открываем целевую страницу: {self.target_page}")
            self.driver.get(self.target_page)
            time.sleep(5)
            
            # Проверяем что страница загрузилась
            current_url = self.driver.current_url
            print(f"✅ Страница открыта: {current_url}")
            
            # Ждем загрузки основного контента профиля
            try:
                WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "main"))
                )
                print("✅ Профиль загружен успешно")
            except TimeoutException:
                print("⚠️ Профиль загружается медленно, но страница открыта")
            
            return True
            
        except Exception as e:
            print(f"❌ Ошибка открытия страницы: {e}")
            return False
    
    def wait_for_followers_dialog(self):
        """Ожидание открытия диалога подписчиков пользователем"""
        print("\n" + "=" * 60)
        print("👆 РУЧНОЕ ОТКРЫТИЕ СПИСКА ПОДПИСЧИКОВ")
        print("=" * 60)
        print("1. Нажмите на кнопку 'подписчики' на странице профиля")
        print("2. Дождитесь полной загрузки списка подписчиков")
        print("3. Нажмите Enter в этой консоли для начала автоматического сбора")
        print()
        
        input("👉 Нажмите Enter когда список подписчиков будет открыт...")
        
        # Проверяем, что диалог подписчиков открыт
        try:
            WebDriverWait(self.driver, 5).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, 'div[role="dialog"]'))
            )
            print("✅ Диалог подписчиков обнаружен!")
            return True
        except TimeoutException:
            print("⚠️ Диалог подписчиков не обнаружен, но продолжаем...")
            return True
    
    def collect_followers(self):
        """Сбор подписчиков с помощью JavaScript"""
        try:
            print("\n📊 Начинаем автоматический сбор подписчиков...")
            
            # Загружаем JavaScript скрипт из файла
            try:
                with open('instagram_followers_collector.js', 'r', encoding='utf-8') as f:
                    js_script = f.read()
                print("✅ JavaScript скрипт загружен из файла")
            except FileNotFoundError:
                print("⚠️ Файл instagram_followers_collector.js не найден, используем встроенный скрипт")
                # Встроенный JavaScript скрипт для сбора подписчиков
                js_script = """
                (async () => {
                    const sleep = (ms) => new Promise(r => setTimeout(r, ms));

                    const getAllProfileLinks = () => {
                        const dialog = document.querySelector('div[role="dialog"]');
                        if (!dialog) return [];
                        return Array.from(dialog.querySelectorAll('a[href*="/"]'));
                    };

                    const findScrollableInDialog = () => {
                        const dialog = document.querySelector('div[role="dialog"]');
                        if (!dialog) return null;

                        const candidates = Array.from(dialog.querySelectorAll('*'));
                        for (const el of candidates) {
                            const style = getComputedStyle(el);
                            const isScrollableY = /(auto|scroll)/i.test(style.overflowY);
                            if (!isScrollableY) continue;
                            if (el.scrollHeight > el.clientHeight && el.clientHeight > 0) {
                                return el;
                            }
                        }

                        const ul = dialog.querySelector('ul');
                        if (ul && ul.parentElement) return ul.parentElement;
                        return dialog;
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
                    const maxScrollAttempts = 500;

                    const collectNow = () => {
                        for (const link of getAllProfileLinks()) {
                            const u = extractUsername(link.href);
                            if (!u) continue;
                            if (/^(explore|reels|direct|accounts|about|legal|privacy|help|emails|p|stories)$/i.test(u)) continue;
                            usernames.add(u);
                        }
                    };

                    const scrollBox = findScrollableInDialog();
                    if (!scrollBox) {
                        console.log('Не удалось найти диалог подписчиков или скроллируемую область.');
                        return [];
                    }

                    console.log('Начало сбора подписчиков...');

                    let stableRounds = 0;
                    let prevCount = 0;

                    // Начальная задержка для полной загрузки
                    await sleep(2000);
                    collectNow();

                    while (scrollAttempts < maxScrollAttempts) {
                        const beforeScroll = usernames.size;
                        
                        // Прокрутка с увеличенной задержкой
                        scrollBox.scrollTop = scrollBox.scrollHeight;
                        await sleep(2000 + Math.random() * 1000);
                        
                        // Дополнительная пауза после прокрутки
                        await sleep(1000);
                        
                        collectNow();
                        
                        const afterScroll = usernames.size;
                        scrollAttempts++;

                        console.log(`Прокрутка ${scrollAttempts}: собрано ${afterScroll} пользователей`);

                        // Проверка прогресса
                        if (afterScroll === beforeScroll) {
                            stableRounds++;
                            console.log(`Нет новых пользователей (стабильных итераций: ${stableRounds}/5)`);
                        } else {
                            stableRounds = 0;
                        }

                        // Проверка достижения конца списка
                        const isAtBottom = scrollBox.scrollHeight - scrollBox.scrollTop - scrollBox.clientHeight < 5;
                        
                        // Условия остановки
                        if (stableRounds >= 5 || (isAtBottom && stableRounds >= 2)) {
                            console.log('Сбор завершен. Причина: ' + 
                                (stableRounds >= 5 ? 'стабильное количество' : 'достигнут конец списка'));
                            break;
                        }

                        prevCount = afterScroll;
                    }

                    // Финальный сбор на случай, если что-то пропустили
                    await sleep(1500);
                    collectNow();

                    console.log('\\n=== РЕЗУЛЬТАТ ===');
                    console.log('Всего собрано: ' + usernames.size + ' аккаунтов');
                    console.log('Попыток прокрутки: ' + scrollAttempts);

                    return Array.from(usernames);
                })();
                """
            
            # Выполняем JavaScript скрипт
            print("🔄 Выполняем JavaScript скрипт...")
            followers_list = self.driver.execute_script(js_script)
            
            if followers_list and len(followers_list) > 0:
                print(f"✅ Собрано {len(followers_list)} подписчиков")
                return list(followers_list)
            else:
                print("❌ Не удалось собрать подписчиков")
                print("🔍 Проверьте консоль браузера для дополнительной информации")
                return []
                
        except Exception as e:
            print(f"❌ Ошибка при сборе подписчиков: {e}")
            print("🔍 Проверьте консоль браузера для дополнительной информации")
            return []
    
    def save_followers_to_json(self, followers_list):
        """Сохранение списка подписчиков в JSON файл"""
        try:
            if not followers_list:
                print("❌ Список подписчиков пуст, нечего сохранять")
                return None, []
            
            # Создаем уникальный список (убираем дубликаты)
            unique_followers = list(set(followers_list))
            
            # Создаем структуру данных
            data = {
                "username": self.username,
                "timestamp": datetime.now().isoformat(),
                "total_followers": len(unique_followers),
                "followers": unique_followers,
                "collection_method": "manual_bot",
                "status": "success"
            }
            
            # Имя файла для текущего пользователя
            timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"followers_{self.username}_{timestamp_str}.json"
            
            # Проверяем, что директория существует
            if not os.path.exists("."):
                os.makedirs(".", exist_ok=True)
            
            # Сохраняем в файл
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            # Проверяем, что файл действительно создался
            if os.path.exists(filename):
                file_size = os.path.getsize(filename)
                print(f"✅ Данные сохранены в файл: {filename}")
                print(f"📊 Уникальных подписчиков: {len(unique_followers)}")
                print(f"📁 Размер файла: {file_size} байт")
                
                # Создаем также резервную копию
                backup_filename = f"backup_{filename}"
                with open(backup_filename, 'w', encoding='utf-8') as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
                print(f"💾 Резервная копия: {backup_filename}")
                
                return filename, unique_followers
            else:
                print("❌ Файл не был создан")
                return None, []
            
        except Exception as e:
            print(f"❌ Ошибка сохранения в JSON: {e}")
            print(f"🔍 Тип ошибки: {type(e).__name__}")
            return None, []
    
    def run(self):
        """Основной метод запуска"""
        print("🚀 Запуск ручного сборщика подписчиков...")
        
        # Получение целевой страницы
        if not self.get_target_page():
            return False
        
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
            print("⚠️ Авторизация не удалась, но продолжаем работу")
        
        # Открытие целевой страницы
        if not self.open_target_page():
            print("⚠️ Не удалось открыть целевую страницу")
            return False
        
        # Ожидание открытия диалога подписчиков пользователем
        if not self.wait_for_followers_dialog():
            print("⚠️ Диалог подписчиков не обнаружен")
        
        # Сбор подписчиков
        followers_list = self.collect_followers()
        
        if followers_list:
            # Сохранение в JSON
            filename, unique_followers = self.save_followers_to_json(followers_list)
            
            if filename:
                print(f"\n🎉 СБОР ЗАВЕРШЕН УСПЕШНО!")
                print(f"📁 Файл: {filename}")
                print(f"📊 Подписчиков: {len(unique_followers)}")
            else:
                print("\n❌ СБОР ЗАВЕРШЕН С ОШИБКАМИ")
        else:
            print("\n❌ НЕ УДАЛОСЬ СОБРАТЬ ПОДПИСЧИКОВ")
        
        # Ожидание закрытия браузера пользователем
        print("\n❌ Закройте браузер когда закончите работу")
        try:
            while True:
                self.driver.current_url
                time.sleep(1)
        except WebDriverException:
            print("✅ Браузер закрыт пользователем")
        
        return True

def main():
    """Точка входа"""
    print("=" * 60)
    print("🤖 РУЧНОЙ СБОРЩИК ПОДПИСЧИКОВ INSTAGRAM")
    print("=" * 60)
    print("Автоматический сбор подписчиков с ручным открытием списка")
    print()
    
    collector = ManualFollowersCollector()
    collector.run()

if __name__ == "__main__":
    main()
