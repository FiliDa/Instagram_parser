#!/usr/bin/env python3
"""
Instagram Follower Bot - Автоматический сбор подписчиков
Автоматически открывает страницу пользователя, нажимает на кнопку подписчиков,
собирает всех подписчиков с автоскроллом, сохраняет в JSON и сравнивает изменения
"""

import time
import json
import os
import re
from datetime import datetime
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, WebDriverException, NoSuchElementException

class InstagramFollowerBot:
    def __init__(self, cookies_file="cookies.json"):
        self.cookies_file = cookies_file
        self.driver = None
        self.target_page = None
        self.username = None
        self.followers_data = {}
        
    def get_target_page(self):
        """Получение целевой страницы от пользователя"""
        print("\n" + "=" * 60)
        print("🎯 ВЫБОР ЦЕЛЕВОЙ СТРАНИЦЫ ДЛЯ СБОРА ПОДПИСЧИКОВ")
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
    
    def click_followers_button(self):
        """Нажатие на кнопку подписчиков"""
        try:
            print("\n🔍 Ищем кнопку 'подписчики'...")
            
            # Ждем загрузки страницы
            time.sleep(3)
            
            # Ищем кнопку подписчиков по различным селекторам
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
                        # XPath селектор
                        followers_button = WebDriverWait(self.driver, 5).until(
                            EC.element_to_be_clickable((By.XPATH, selector))
                        )
                    else:
                        # CSS селектор
                        followers_button = WebDriverWait(self.driver, 5).until(
                            EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
                        )
                    
                    if followers_button:
                        print(f"✅ Найдена кнопка подписчиков с селектором: {selector}")
                        break
                        
                except TimeoutException:
                    continue
            
            if not followers_button:
                # Попробуем найти по тексту "подписчиков" или "followers"
                try:
                    # Ищем все ссылки и проверяем их текст
                    all_links = self.driver.find_elements(By.TAG_NAME, "a")
                    for link in all_links:
                        link_text = link.text.lower()
                        if "подписчиков" in link_text or "followers" in link_text:
                            followers_button = link
                            print("✅ Найдена кнопка подписчиков по тексту")
                            break
                except Exception as e:
                    print(f"⚠️ Ошибка поиска по тексту: {e}")
            
            if followers_button:
                # Прокручиваем к кнопке если нужно
                self.driver.execute_script("arguments[0].scrollIntoView(true);", followers_button)
                time.sleep(1)
                
                # Нажимаем на кнопку
                followers_button.click()
                print("✅ Кнопка 'подписчики' нажата!")
                
                # Ждем открытия диалога
                time.sleep(3)
                return True
            else:
                print("❌ Кнопка 'подписчики' не найдена!")
                return False
                
        except Exception as e:
            print(f"❌ Ошибка при нажатии на кнопку подписчиков: {e}")
            return False
    
    def collect_followers(self):
        """Сбор подписчиков с помощью JavaScript"""
        try:
            print("\n📊 Начинаем сбор подписчиков...")
            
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
    
    def save_followers_to_json(self, followers_list, iteration):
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
                "iteration": iteration,
                "total_followers": len(unique_followers),
                "followers": unique_followers,
                "collection_method": "automated_bot",
                "status": "success"
            }
            
            # Имя файла для текущего пользователя
            timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"followers_{self.username}_{iteration}_{timestamp_str}.json"
            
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
    
    def load_previous_followers(self, iteration):
        """Загрузка предыдущего списка подписчиков"""
        try:
            prev_iteration = iteration - 1
            filename = f"followers_{self.username}_{prev_iteration}.json"
            
            if os.path.exists(filename):
                with open(filename, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                return data.get("followers", [])
            else:
                return []
                
        except Exception as e:
            print(f"⚠️ Ошибка загрузки предыдущих данных: {e}")
            return []
    
    def compare_followers(self, current_followers, previous_followers):
        """Сравнение списков подписчиков"""
        try:
            current_set = set(current_followers)
            previous_set = set(previous_followers)
            
            # Находим изменения
            new_followers = list(current_set - previous_set)
            lost_followers = list(previous_set - current_set)
            
            print(f"\n📈 АНАЛИЗ ИЗМЕНЕНИЙ:")
            print(f"📊 Текущих подписчиков: {len(current_followers)}")
            print(f"📊 Предыдущих подписчиков: {len(previous_followers)}")
            print(f"➕ Новых подписчиков: {len(new_followers)}")
            print(f"➖ Потерянных подписчиков: {len(lost_followers)}")
            
            if new_followers:
                print(f"\n🆕 НОВЫЕ ПОДПИСЧИКИ ({len(new_followers)}):")
                for follower in new_followers[:10]:  # Показываем первые 10
                    print(f"  + {follower}")
                if len(new_followers) > 10:
                    print(f"  ... и еще {len(new_followers) - 10}")
            
            if lost_followers:
                print(f"\n❌ ПОТЕРЯННЫЕ ПОДПИСЧИКИ ({len(lost_followers)}):")
                for follower in lost_followers[:10]:  # Показываем первые 10
                    print(f"  - {follower}")
                if len(lost_followers) > 10:
                    print(f"  ... и еще {len(lost_followers) - 10}")
            
            if not new_followers and not lost_followers:
                print("✅ Изменений не обнаружено")
            
            return {
                "new": new_followers,
                "lost": lost_followers,
                "current_count": len(current_followers),
                "previous_count": len(previous_followers)
            }
            
        except Exception as e:
            print(f"❌ Ошибка сравнения списков: {e}")
            return {"new": [], "lost": [], "current_count": 0, "previous_count": 0}
    
    def close_followers_dialog(self):
        """Закрытие диалога подписчиков"""
        try:
            # Ищем кнопку закрытия диалога
            close_selectors = [
                "button[aria-label='Close']",
                "svg[aria-label='Close']",
                "//button[contains(@aria-label, 'Close')]",
                "//svg[contains(@aria-label, 'Close')]"
            ]
            
            for selector in close_selectors:
                try:
                    if selector.startswith("//"):
                        close_button = self.driver.find_element(By.XPATH, selector)
                    else:
                        close_button = self.driver.find_element(By.CSS_SELECTOR, selector)
                    
                    if close_button:
                        close_button.click()
                        print("✅ Диалог подписчиков закрыт")
                        time.sleep(1)
                        return True
                except:
                    continue
            
            # Если не нашли кнопку, попробуем нажать Escape
            from selenium.webdriver.common.keys import Keys
            self.driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
            print("✅ Диалог закрыт клавишей Escape")
            time.sleep(1)
            return True
            
        except Exception as e:
            print(f"⚠️ Ошибка закрытия диалога: {e}")
            return False
    
    def run_continuous_monitoring(self):
        """Запуск непрерывного мониторинга подписчиков"""
        print("\n" + "=" * 60)
        print("🔄 ЗАПУСК НЕПРЕРЫВНОГО МОНИТОРИНГА ПОДПИСЧИКОВ")
        print("=" * 60)
        print("Бот будет собирать подписчиков каждые 5 минут")
        print("Нажмите Ctrl+C для остановки")
        print()
        
        iteration = 1
        
        try:
            while True:
                print(f"\n🔄 ИТЕРАЦИЯ #{iteration}")
                print("-" * 40)
                
                # Открываем страницу пользователя
                if not self.open_target_page():
                    print("❌ Не удалось открыть страницу, пропускаем итерацию")
                    time.sleep(300)  # Ждем 5 минут
                    iteration += 1
                    continue
                
                # Нажимаем на кнопку подписчиков
                if not self.click_followers_button():
                    print("❌ Не удалось открыть список подписчиков, пропускаем итерацию")
                    time.sleep(300)  # Ждем 5 минут
                    iteration += 1
                    continue
                
                # Собираем подписчиков
                followers_list = self.collect_followers()
                
                if followers_list:
                    # Сохраняем в JSON
                    filename, unique_followers = self.save_followers_to_json(followers_list, iteration)
                    
                    if iteration > 1:
                        # Загружаем предыдущий список
                        previous_followers = self.load_previous_followers(iteration)
                        
                        # Сравниваем списки
                        if previous_followers:
                            self.compare_followers(unique_followers, previous_followers)
                        else:
                            print("📊 Это первая итерация, сравнение невозможно")
                    else:
                        print("📊 Это первая итерация, сравнение невозможно")
                    
                    # Сохраняем данные в общий объект
                    self.followers_data[iteration] = {
                        "timestamp": datetime.now().isoformat(),
                        "followers": unique_followers,
                        "count": len(unique_followers)
                    }
                
                # Закрываем диалог подписчиков
                self.close_followers_dialog()
                
                print(f"\n⏳ Ожидание 5 минут до следующей итерации...")
                print("Нажмите Ctrl+C для остановки")
                
                # Ждем 5 минут (300 секунд)
                time.sleep(300)
                
                iteration += 1
                
        except KeyboardInterrupt:
            print("\n\n🛑 МОНИТОРИНГ ОСТАНОВЛЕН ПОЛЬЗОВАТЕЛЕМ")
            print("=" * 60)
            print(f"📊 Всего выполнено итераций: {iteration - 1}")
            
            # Сохраняем итоговый отчет
            self.save_final_report()
            
        except Exception as e:
            print(f"\n❌ Критическая ошибка: {e}")
            print("Мониторинг остановлен")
    
    def save_final_report(self):
        """Сохранение итогового отчета"""
        try:
            report = {
                "username": self.username,
                "monitoring_started": datetime.now().isoformat(),
                "total_iterations": len(self.followers_data),
                "iterations": self.followers_data
            }
            
            filename = f"monitoring_report_{self.username}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(report, f, ensure_ascii=False, indent=2)
            
            print(f"📄 Итоговый отчет сохранен: {filename}")
            
        except Exception as e:
            print(f"⚠️ Ошибка сохранения отчета: {e}")
    
    def run(self):
        """Основной метод запуска"""
        print("🚀 Запуск Instagram Follower Bot...")
        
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
        
        # Запуск непрерывного мониторинга
        self.run_continuous_monitoring()
        
        # Закрытие браузера
        try:
            self.driver.quit()
            print("✅ Браузер закрыт")
        except:
            pass
        
        return True

def main():
    """Точка входа"""
    print("=" * 60)
    print("🤖 INSTAGRAM FOLLOWER BOT")
    print("=" * 60)
    print("Автоматический сбор и мониторинг подписчиков Instagram")
    print()
    
    bot = InstagramFollowerBot()
    bot.run()

if __name__ == "__main__":
    main()
