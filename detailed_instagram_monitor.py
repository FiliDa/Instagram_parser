#!/usr/bin/env python3
"""
Детальный Instagram Monitor - Подробное логирование каждого шага
Автоматически выполняет полный цикл с детальным логированием:
1. Авторизация (5 сек пауза)
2. Открытие страницы (5 сек пауза) 
3. Открытие подписчиков (5 сек пауза)
4. Ожидание 2 минуты
5. Проверка что страница открылась
6. Запуск JS скрипта для парсинга
7. Создание JSON файла
8. Ожидание 2 минуты
9. Повторение цикла
10. Проверка уникальности и сравнение списков
11. Вывод разницы (+/-)
12. Повтор через 10 минут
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

class DetailedInstagramMonitor:
    def __init__(self, cookies_file="cookies.json"):
        self.cookies_file = cookies_file
        self.driver = None
        self.target_page = None
        self.username = None
        self.followers_data = {}
        self.iteration = 0
        
    def log_step(self, step_name, message="", wait_time=15):
        """Детальное логирование каждого шага с паузой"""
        timestamp = datetime.now().strftime("%H:%M:%S")
        print(f"\n{'='*60}")
        print(f"🕐 [{timestamp}] ШАГ: {step_name}")
        print(f"{'='*60}")
        if message:
            print(f"📝 {message}")
        print(f"⏳ Ожидание {wait_time} секунд...")
        time.sleep(wait_time)
        print(f"✅ Шаг '{step_name}' завершен")
    
    def human_like_delay(self, min_seconds=1, max_seconds=3):
        """Случайная задержка для эмуляции человеческого поведения"""
        delay = random.uniform(min_seconds, max_seconds)
        time.sleep(delay)
    
    def human_like_scroll(self, element=None):
        """Человекоподобная прокрутка"""
        if element:
            # Плавная прокрутка к элементу
            self.driver.execute_script("arguments[0].scrollIntoView({behavior: 'smooth', block: 'center'});", element)
        else:
            # Случайная прокрутка страницы
            scroll_amount = random.randint(200, 800)
            self.driver.execute_script(f"window.scrollBy(0, {scroll_amount});")
        
        self.human_like_delay(0.5, 1.5)
    
    def human_like_mouse_movement(self):
        """Эмуляция движения мыши"""
        try:
            actions = ActionChains(self.driver)
            # Случайное движение мыши
            for _ in range(random.randint(1, 3)):
                x_offset = random.randint(-100, 100)
                y_offset = random.randint(-100, 100)
                actions.move_by_offset(x_offset, y_offset)
                actions.perform()
                time.sleep(random.uniform(0.1, 0.3))
        except:
            pass  # Игнорируем ошибки движения мыши

    def human_like_wheel_scroll(self, total_distance=800, step_min=30, step_max=90, pause_min=0.03, pause_max=0.12):
        """Плавная прокрутка колесиком мыши через WheelEvent"""
        try:
            remaining = max(50, total_distance)
            while remaining > 0:
                step = random.randint(step_min, step_max)
                self.driver.execute_script("""
                    const delta = arguments[0];
                    const el = document.scrollingElement || document.body;
                    const evt = new WheelEvent('wheel', { deltaY: delta, bubbles: true, cancelable: true });
                    (document.querySelector('main') || document.body).dispatchEvent(evt);
                    el.scrollTop = el.scrollTop + delta;
                """, step)
                remaining -= step
                time.sleep(random.uniform(pause_min, pause_max))
        except Exception:
            pass

    def pre_followers_noise(self):
        """Хаотичное поведение перед нажатием на список подписчиков"""
        try:
            # Случайная пауза
            self.human_like_delay(0.8, 2.0)
            # Легкие движения мыши
            for _ in range(random.randint(2, 4)):
                self.human_like_mouse_movement()
                self.human_like_delay(0.2, 0.6)
            # Небольшие прокрутки колесиком
            self.human_like_wheel_scroll(total_distance=random.randint(200, 600))
            if random.random() < 0.3:
                # Немного вверх, как будто ищем кнопку
                self.driver.execute_script("window.scrollBy(0, -200);")
                self.human_like_delay(0.3, 0.8)
        except Exception:
            pass

    def session_noise_inside_instagram(self):
        """Легкое "зашумление" сессии: безопасные внутренние страницы IG с прокруткой"""
        try:
            noise_pages = [
                "https://www.instagram.com/explore/",
                "https://www.instagram.com/reels/",
                "https://www.instagram.com/direct/inbox/",
            ]
            url = random.choice(noise_pages)
            self.driver.get(url)
            self.human_like_delay(5, 8)
            # Пара плавных прокруток вниз и вверх
            self.human_like_wheel_scroll(total_distance=random.randint(400, 900))
            self.human_like_delay(0.8, 1.5)
            self.driver.execute_script("window.scrollTo(0, 0);")
            self.human_like_delay(0.5, 1.2)
        except Exception:
            pass

    def chaotic_instagram_behavior(self):
        """Детальное поведение настоящего пользователя Instagram (3-5 минут)"""
        try:
            print("🎭 Начинаем ОБЯЗАТЕЛЬНЫЙ прогрев (3-5 минут)...")
            
            # 1. Главная лента - активное использование
            print("🏠 Переходим на главную страницу...")
            self.driver.get("https://www.instagram.com/")
            self.human_like_delay(5, 8)
            
            # Прокручиваем ленту и взаимодействуем с постами
            for post_cycle in range(random.randint(6, 12)):
                print(f"📱 Просматриваем ленту, цикл {post_cycle + 1}/12")
                
                # Прокрутка ленты
                self.human_like_wheel_scroll(total_distance=random.randint(600, 1200))
                self.human_like_delay(4, 8)
                
                # Случайные движения мыши
                self.human_like_mouse_movement()
                self.human_like_delay(2, 4)
                
                # Случайно кликаем на пост (50% шанс)
                if random.random() < 0.5:
                    try:
                        posts = self.driver.find_elements(By.CSS_SELECTOR, "article a")
                        if posts:
                            post = random.choice(posts[:5])
                            self.human_like_scroll(post)
                            self.human_like_delay(2, 3)
                            post.click()
                            self.human_like_delay(6, 12)
                            
                            # Взаимодействие с постом
                            self.interact_with_post()
                            
                            # Возвращаемся назад
                            self.driver.back()
                            self.human_like_delay(3, 6)
                    except:
                        pass
                
                # Иногда прокручиваем вверх (как будто ищем что-то)
                if random.random() < 0.3:
                    self.driver.execute_script("window.scrollBy(0, -400);")
                    self.human_like_delay(3, 6)
            
            # 2. Explore - поиск контента
            print("🔍 Переходим в Explore...")
            self.driver.get("https://www.instagram.com/explore/")
            self.human_like_delay(6, 10)
            
            # Прокручиваем explore и кликаем на посты
            for explore_cycle in range(random.randint(5, 10)):
                print(f"🔍 Explore цикл {explore_cycle + 1}/10")
                self.human_like_wheel_scroll(total_distance=random.randint(500, 900))
                self.human_like_delay(3, 7)
                
                # 60% шанс кликнуть на пост в explore
                if random.random() < 0.6:
                    try:
                        explore_posts = self.driver.find_elements(By.CSS_SELECTOR, "article a")
                        if explore_posts:
                            post = random.choice(explore_posts[:6])
                            self.human_like_scroll(post)
                            self.human_like_delay(2, 4)
                            post.click()
                            self.human_like_delay(8, 15)
                            
                            # Взаимодействие с постом
                            self.interact_with_post()
                            
                            self.driver.back()
                            self.human_like_delay(3, 6)
                    except:
                        pass
            
            # 3. Reels - просмотр коротких видео
            print("🎬 Переходим в Reels...")
            self.driver.get("https://www.instagram.com/reels/")
            self.human_like_delay(5, 8)
            
            # Прокручиваем reels
            for reels_cycle in range(random.randint(5, 10)):
                print(f"🎬 Reels цикл {reels_cycle + 1}/10")
                self.human_like_wheel_scroll(total_distance=random.randint(300, 700))
                self.human_like_delay(3, 7)
                self.human_like_mouse_movement()
            
            # 4. Случайный профиль пользователя
            print("👤 Изучаем случайный профиль...")
            try:
                self.driver.get("https://www.instagram.com/")
                self.human_like_delay(4, 7)
                
                profile_links = self.driver.find_elements(By.CSS_SELECTOR, "a[href*='/']")
                user_links = [link for link in profile_links if '/p/' not in link.get_attribute('href') and '/reel/' not in link.get_attribute('href') and link.get_attribute('href').count('/') >= 3]
                
                if user_links and random.random() < 0.7:
                    profile = random.choice(user_links[:5])
                    profile_url = profile.get_attribute('href')
                    if profile_url and 'instagram.com' in profile_url:
                        self.human_like_scroll(profile)
                        self.human_like_delay(2, 4)
                        self.driver.get(profile_url)
                        self.human_like_delay(6, 12)
                        
                        # Прокручиваем профиль как настоящий пользователь
                        for profile_cycle in range(random.randint(3, 8)):
                            print(f"👤 Профиль цикл {profile_cycle + 1}/8")
                            self.human_like_wheel_scroll(total_distance=random.randint(300, 800))
                            self.human_like_delay(3, 6)
                            
                            # Случайно кликаем на пост в профиле
                            if random.random() < 0.5:
                                try:
                                    profile_posts = self.driver.find_elements(By.CSS_SELECTOR, "article a")
                                    if profile_posts:
                                        post = random.choice(profile_posts[:5])
                                        self.human_like_scroll(post)
                                        self.human_like_delay(2, 4)
                                        post.click()
                                        self.human_like_delay(5, 10)
                                        
                                        self.interact_with_post()
                                        
                                        self.driver.back()
                                        self.human_like_delay(3, 6)
                                except:
                                    pass
                        
                        # Возвращаемся на главную
                        self.driver.get("https://www.instagram.com/")
                        self.human_like_delay(3, 6)
            except:
                pass
            
            # 5. Дополнительный прогрев на главной
            print("🔥 Дополнительный прогрев на главной...")
            for final_cycle in range(random.randint(3, 6)):
                print(f"🔥 Финальный цикл {final_cycle + 1}/6")
                self.human_like_wheel_scroll(total_distance=random.randint(400, 800))
                self.human_like_delay(3, 6)
                self.human_like_mouse_movement()
            
            print("✅ ОБЯЗАТЕЛЬНЫЙ прогрев завершен!")
            
        except Exception as e:
            print(f"⚠️ Ошибка в имитации пользователя: {e}")
            pass

    def interact_with_post(self):
        """Взаимодействие с постом как настоящий пользователь"""
        try:
            # Случайные действия с постом
            actions = []
            
            # Прокрутка поста (как будто читаем описание)
            self.human_like_wheel_scroll(total_distance=random.randint(100, 300))
            self.human_like_delay(2, 4)
            
            # Случайно ставим лайк (20% шанс)
            if random.random() < 0.2:
                try:
                    like_btn = self.driver.find_element(By.CSS_SELECTOR, "button[aria-label*='like'], button[aria-label*='Unlike']")
                    if like_btn:
                        self.human_like_scroll(like_btn)
                        self.human_like_delay(1, 2)
                        like_btn.click()
                        self.human_like_delay(1, 3)
                        print("❤️ Поставили лайк")
                except:
                    pass
            
            # Случайно открываем комментарии (15% шанс)
            if random.random() < 0.15:
                try:
                    comment_btn = self.driver.find_element(By.CSS_SELECTOR, "button[aria-label*='comment']")
                    if comment_btn:
                        self.human_like_scroll(comment_btn)
                        self.human_like_delay(1, 2)
                        comment_btn.click()
                        self.human_like_delay(2, 5)
                        
                        # Прокручиваем комментарии
                        self.human_like_wheel_scroll(total_distance=random.randint(100, 200))
                        self.human_like_delay(1, 3)
                        
                        # Закрываем комментарии
                        self.driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
                        self.human_like_delay(1, 2)
                        print("💬 Открыли комментарии")
                except:
                    pass
            
            # Случайно сохраняем пост (10% шанс)
            if random.random() < 0.1:
                try:
                    save_btn = self.driver.find_element(By.CSS_SELECTOR, "button[aria-label*='save']")
                    if save_btn:
                        self.human_like_scroll(save_btn)
                        self.human_like_delay(1, 2)
                        save_btn.click()
                        self.human_like_delay(1, 2)
                        print("💾 Сохранили пост")
                except:
                    pass
            
        except Exception as e:
            pass
    
    def simulate_human_behavior(self):
        """Общая симуляция человеческого поведения"""
        # Случайная прокрутка
        if random.choice([True, False]):
            self.human_like_scroll()
        
        # Случайное движение мыши
        if random.choice([True, False]):
            self.human_like_mouse_movement()
        
        # Случайная пауза
        self.human_like_delay(0.5, 2.0)
        
    def get_target_page(self):
        """Получение целевой страницы от пользователя"""
        self.log_step("ПОЛУЧЕНИЕ ЦЕЛЕВОЙ СТРАНИЦЫ", "Запрашиваем у пользователя целевую страницу")
        
        print("\n🎯 ВЫБОР ЦЕЛЕВОЙ СТРАНИЦЫ ДЛЯ МОНИТОРИНГА")
        print("Введите Instagram страницу пользователя:")
        print("Примеры: @username, username, https://www.instagram.com/username/")
        
        while True:
            user_input = input("👉 Введите страницу: ").strip()
            
            if not user_input:
                print("❌ Пустой ввод! Попробуйте еще раз.")
                continue
                
            target_url = self.process_user_input(user_input)
            
            if target_url:
                self.target_page = target_url
                self.username = self.extract_username_from_url(target_url)
                print(f"✅ Целевая страница: {target_url}")
                print(f"👤 Username: {self.username}")
                return True
            else:
                print("❌ Неверный формат! Попробуйте еще раз.")
    
    def process_user_input(self, user_input):
        """Обработка пользовательского ввода"""
        user_input = user_input.strip()
        
        if user_input.startswith("https://www.instagram.com/"):
            return user_input
        elif user_input.startswith("@"):
            username = user_input[1:]
            return f"https://www.instagram.com/{username}/"
        elif "/" not in user_input and not user_input.startswith("http"):
            return f"https://www.instagram.com/{user_input}/"
        
        return None
    
    def extract_username_from_url(self, url):
        """Извлечение username из URL"""
        try:
            parts = url.replace("https://www.instagram.com/", "").rstrip("/")
            username = parts.split("/")[0]
            return username
        except:
            return "unknown_user"
    
    def setup_driver(self):
        """Настройка Chrome драйвера с обходом детекции"""
        self.log_step("НАСТРОЙКА БРАУЗЕРА", "Инициализируем Chrome драйвер с обходом детекции")
        
        chrome_options = Options()
        
        # Основные настройки
        chrome_options.add_argument("--no-sandbox")
        chrome_options.add_argument("--disable-dev-shm-usage")
        chrome_options.add_argument("--disable-gpu")
        chrome_options.add_argument("--window-size=1920,1080")
        chrome_options.add_argument("--disable-notifications")
        chrome_options.add_argument("--disable-popup-blocking")
        chrome_options.add_argument("--disable-extensions")
        
        # ОБХОД ДЕТЕКЦИИ АВТОМАТИЗАЦИИ
        chrome_options.add_argument("--disable-blink-features=AutomationControlled")
        chrome_options.add_experimental_option("excludeSwitches", ["enable-automation"])
        chrome_options.add_experimental_option('useAutomationExtension', False)
        
        # Дополнительные настройки для обхода детекции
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
        
        # Реалистичный User-Agent
        chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36")
        
        # Попытка использовать профиль пользователя Chrome (если доступен)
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
            
            # Дополнительные настройки для обхода детекции
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            self.driver.execute_script("Object.defineProperty(navigator, 'plugins', {get: () => [1, 2, 3, 4, 5]})")
            self.driver.execute_script("Object.defineProperty(navigator, 'languages', {get: () => ['en-US', 'en']})")
            self.driver.execute_script("Object.defineProperty(navigator, 'permissions', {get: () => ({query: () => Promise.resolve({state: 'granted'})})})")
            
            print("✅ Браузер запущен с настройками обхода детекции")
            return True
        except Exception as e:
            print(f"❌ Ошибка запуска браузера: {e}")
            return False
    
    def load_cookies(self):
        """Загрузка куки из файла"""
        self.log_step("ЗАГРУЗКА КУКИ", "Читаем файл cookies.json")
        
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
        self.log_step("УСТАНОВКА КУКИ", "Переходим на Instagram и устанавливаем куки")
        
        try:
            self.driver.get("https://www.instagram.com")
            time.sleep(15)
            
            for cookie in cookies:
                try:
                    cookie_dict = {
                        'name': cookie['name'],
                        'value': cookie['value'],
                        'domain': cookie['domain'],
                        'path': cookie['path'],
                        'secure': cookie.get('secure', False),
                        'httpOnly': cookie.get('httpOnly', False)
                    }
                    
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
        self.log_step("ПРОВЕРКА АВТОРИЗАЦИИ", "Обновляем страницу и проверяем авторизацию")
        
        try:
            self.driver.refresh()
            time.sleep(15)
            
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
        """Открытие целевой страницы с человеческим поведением"""
        self.log_step("ОТКРЫТИЕ ЦЕЛЕВОЙ СТРАНИЦЫ", f"Переходим на {self.target_page}")
        
        try:
            # ОБЯЗАТЕЛЬНОЕ детальное поведение настоящего пользователя перед переходом на целевую страницу
            print("🎭 ОБЯЗАТЕЛЬНЫЙ прогрев перед парсингом...")
            self.chaotic_instagram_behavior()
            
            # Пауза после прогрева для стабилизации
            print("⏳ Пауза после прогрева для стабилизации...")
            self.human_like_delay(10, 15)
            
            # Проверяем, что мы все еще на Instagram
            current_url = self.driver.current_url
            if 'instagram.com' not in current_url:
                print("⚠️ Не на Instagram после прогрева, переходим на главную...")
                self.driver.get("https://www.instagram.com/")
                self.human_like_delay(5, 8)
            
            print(f"🌐 Переходим на целевую страницу: {self.target_page}")
            
            # Пробуем открыть страницу
            try:
                self.driver.get(self.target_page)
                print("✅ Первая попытка открытия страницы успешна")
            except Exception as e:
                print(f"⚠️ Ошибка при первой попытке: {e}")
                # Пробуем альтернативный способ
                print("🔄 Пробуем альтернативный способ открытия...")
                self.driver.execute_script(f"window.location.href = '{self.target_page}';")
                self.human_like_delay(5, 8)
            
            # Ждем загрузки страницы
            self.human_like_delay(15, 20)
            
            # Проверяем, что страница действительно открылась
            current_url = self.driver.current_url
            print(f"✅ Страница открыта: {current_url}")
            
            # Дополнительная проверка загрузки
            try:
                WebDriverWait(self.driver, 30).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "main"))
                )
                print("✅ Основной контент страницы загружен")
            except TimeoutException:
                print("⚠️ Таймаут загрузки основного контента, но продолжаем")
            
            # Легкое "зашумление" сессии внутри домена Instagram (по желанию)
            if random.random() < 0.35:
                self.session_noise_inside_instagram()
            
            # Симуляция человеческого поведения
            self.simulate_human_behavior()
            
            # Финальная проверка загрузки страницы
            try:
                WebDriverWait(self.driver, 30).until(
                    EC.presence_of_element_located((By.CSS_SELECTOR, "main"))
                )
                print("✅ Профиль загружен успешно")
                
                # Проверяем, что мы действительно на нужной странице
                final_url = self.driver.current_url
                if self.target_page.replace('https://www.instagram.com/', '').replace('/', '') in final_url:
                    print(f"✅ Подтверждено: мы на правильной странице {final_url}")
                else:
                    print(f"⚠️ Внимание: URL не совпадает. Ожидали: {self.target_page}, получили: {final_url}")
                
            except TimeoutException:
                print("⚠️ Профиль загружается медленно, но страница открыта")
                # Показываем текущий URL для отладки
                debug_url = self.driver.current_url
                print(f"🔍 Отладочная информация - текущий URL: {debug_url}")
            
            # Дополнительная симуляция поведения
            self.simulate_human_behavior()
            
            # Финальная проверка - убеждаемся, что страница открыта
            final_check_url = self.driver.current_url
            print(f"🔍 Финальная проверка URL: {final_check_url}")
            
            if 'instagram.com' in final_check_url and self.target_page.replace('https://www.instagram.com/', '').replace('/', '') in final_check_url:
                print("✅ Страница успешно открыта и загружена!")
                return True
            else:
                print(f"❌ Проблема: страница не открылась правильно. Ожидали: {self.target_page}, получили: {final_check_url}")
                # Пробуем еще раз
                print("🔄 Пробуем открыть страницу еще раз...")
                self.driver.get(self.target_page)
                self.human_like_delay(10, 15)
                retry_url = self.driver.current_url
                print(f"🔄 Повторная попытка URL: {retry_url}")
                return True  # Возвращаем True в любом случае, чтобы не прерывать процесс
            
        except Exception as e:
            print(f"❌ Ошибка открытия страницы: {e}")
            return False
    
    def click_followers_button(self):
        """Нажатие на кнопку подписчиков с человеческим поведением"""
        self.log_step("ОТКРЫТИЕ СПИСКА ПОДПИСЧИКОВ", "Ищем и нажимаем кнопку 'подписчики'")
        
        try:
            # Хаотическое поведение до нажатия (для снижения детекта)
            if random.random() < 0.6:
                self.pre_followers_noise()
            else:
                self.human_like_delay(15, 15)
            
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
                        followers_button = WebDriverWait(self.driver, 8).until(
                            EC.element_to_be_clickable((By.XPATH, selector))
                        )
                    else:
                        followers_button = WebDriverWait(self.driver, 8).until(
                            EC.element_to_be_clickable((By.CSS_SELECTOR, selector))
                        )
                    
                    if followers_button:
                        print(f"✅ Найдена кнопка подписчиков с селектором: {selector}")
                        break
                        
                except TimeoutException:
                    continue
            
            if not followers_button:
                try:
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
                # Человекоподобная прокрутка к кнопке
                self.human_like_scroll(followers_button)
                
                # Симуляция движения мыши перед кликом
                self.human_like_mouse_movement()
                # Малая прокрутка колесиком у кнопки
                self.human_like_wheel_scroll(total_distance=random.randint(120, 240))
                
                # Человекоподобный клик
                try:
                    actions = ActionChains(self.driver)
                    actions.move_to_element(followers_button).pause(random.uniform(0.1, 0.3)).click().perform()
                except:
                    # Если ActionChains не работает, используем обычный клик
                    followers_button.click()
                
                print("✅ Кнопка 'подписчики' нажата!")
                
                # Человекоподобная задержка после клика
                self.human_like_delay(15, 15)
                
                return True
            else:
                print("❌ Кнопка 'подписчики' не найдена!")
                return False
                
        except Exception as e:
            print(f"❌ Ошибка при нажатии на кнопку подписчиков: {e}")
            return False
    
    def wait_for_page_load(self):
        """Ожидание 2 минуты для полной загрузки страницы"""
        self.log_step("ОЖИДАНИЕ ЗАГРУЗКИ", "Ждем 2 минуты для полной загрузки списка подписчиков", wait_time=120)
        
        print("⏳ Ожидание 2 минуты для полной загрузки...")
        time.sleep(120)  # 2 минуты
        print("✅ Ожидание завершено")
    
    def verify_page_opened(self):
        """Проверка что страница подписчиков открылась"""
        self.log_step("ПРОВЕРКА ОТКРЫТИЯ СТРАНИЦЫ", "Проверяем что диалог подписчиков открыт")
        
        try:
            # Ищем диалог подписчиков
            dialog = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.CSS_SELECTOR, 'div[role="dialog"]'))
            )
            
            if dialog:
                print("✅ Диалог подписчиков открыт")
                
                # Проверяем наличие списка подписчиков
                followers_list = dialog.find_elements(By.CSS_SELECTOR, "a[href*='/']")
                print(f"✅ Найдено {len(followers_list)} элементов в списке подписчиков")
                
                return True
            else:
                print("❌ Диалог подписчиков не найден")
                return False
                
        except TimeoutException:
            print("❌ Диалог подписчиков не открылся в течение 10 секунд")
            return False
        except Exception as e:
            print(f"❌ Ошибка проверки страницы: {e}")
            return False
    
    def run_js_script(self):
        """Запуск JavaScript скрипта для парсинга подписчиков"""
        self.log_step("ЗАПУСК JS СКРИПТА", "Выполняем JavaScript для сбора подписчиков")
        
        try:
            # Сначала проверяем что диалог подписчиков открыт
            print("🔍 Проверяем наличие диалога подписчиков...")
            dialog_check = self.driver.execute_script("""
                const dialog = document.querySelector('div[role="dialog"]');
                if (!dialog) {
                    return {found: false, message: 'Диалог подписчиков не найден'};
                }
                
                const links = dialog.querySelectorAll('a[href*="/"]');
                return {
                    found: true, 
                    message: 'Диалог найден',
                    links_count: links.length,
                    dialog_html: dialog.outerHTML.substring(0, 200) + '...'
                };
            """)
            
            print(f"📊 Результат проверки диалога: {dialog_check}")
            
            if not dialog_check.get('found', False):
                print("❌ Диалог подписчиков не найден! Убедитесь что список подписчиков открыт.")
                return []
            
            # Загружаем JavaScript скрипт из файла
            try:
                with open('instagram_followers_collector.js', 'r', encoding='utf-8') as f:
                    js_script = f.read()
                print("✅ JavaScript скрипт загружен из файла")
            except FileNotFoundError:
                print("⚠️ Файл instagram_followers_collector.js не найден, используем встроенный скрипт")
                js_script = self.get_builtin_js_script()
            
            print("🔄 Выполняем JavaScript скрипт...")
            print("⏳ Это может занять несколько минут...")
            
            # Устанавливаем таймаут для выполнения скрипта (12 часов)
            self.driver.set_script_timeout(43200)  # 12 часов
            
            # Выполняем скрипт с увеличенным таймаутом
            followers_list = self.driver.execute_async_script(f"""
                const callback = arguments[arguments.length - 1];
                const script = {js_script};
                script.then(result => {{
                    console.log('JS скрипт завершен, результат:', result);
                    callback(result);
                }}).catch(error => {{
                    console.error('Ошибка в JS скрипте:', error);
                    callback([]);
                }});
            """)
            
            print(f"📊 Результат выполнения JS скрипта: {type(followers_list)}")
            print(f"📊 Содержимое результата: {followers_list}")
            
            # Fallback: если результат None, пробуем забрать из localStorage (скрипт туда писал резервную копию)
            if followers_list is None:
                try:
                    ls_data = self.driver.execute_script("return localStorage.getItem('instagram_followers_data');")
                    if ls_data:
                        import json as _json
                        data_obj = _json.loads(ls_data)
                        followers_list = {
                            'followers': data_obj.get('followers', []),
                            'total_followers': data_obj.get('total_followers', len(data_obj.get('followers', []))),
                            'done': True,
                            'source': 'localStorage'
                        }
                        print("📦 Данные восстановлены из localStorage")
                    else:
                        print("⚠️ В localStorage нет данных 'instagram_followers_data'")
                except Exception as e:
                    print(f"⚠️ Ошибка чтения из localStorage: {e}")

            # Обрабатываем разные типы возвращаемых данных
            if isinstance(followers_list, dict):
                # Новый формат: объект результата
                done = followers_list.get('done', False)
                if not done:
                    print(f"⚠️ JS сообщил незавершенный сбор: {followers_list}")
                if 'followers' in followers_list:
                    followers_list = followers_list['followers']
                elif 'error' in followers_list:
                    print(f"❌ Ошибка в JS скрипте: {followers_list['error']}")
                    return []
                else:
                    print(f"❌ Неожиданный формат словаря: {followers_list}")
                    return []
            
            if followers_list and len(followers_list) > 0:
                print(f"✅ Собрано {len(followers_list)} подписчиков")
                try:
                    print(f"📋 Первые 5 подписчиков: {followers_list[:5]}")
                except Exception as e:
                    print(f"⚠️ Не удалось показать первые 5: {e}")
                    print(f"📋 Тип данных: {type(followers_list)}")
                return list(followers_list)
            else:
                print("❌ Не удалось собрать подписчиков")
                print("🔍 Проверьте консоль браузера для дополнительной информации")
                
                # Получаем логи из консоли браузера
                try:
                    logs = self.driver.get_log('browser')
                    if logs:
                        print("📝 Логи браузера:")
                        for log in logs[-5:]:  # Последние 5 логов
                            print(f"  {log['level']}: {log['message']}")
                except:
                    print("⚠️ Не удалось получить логи браузера")
                
                return []
                
        except Exception as e:
            print(f"❌ Ошибка при выполнении JS скрипта: {e}")
            print(f"🔍 Тип ошибки: {type(e).__name__}")
            return []
    
    def get_builtin_js_script(self):
        """Встроенный JavaScript скрипт для сбора подписчиков (оптимизированная версия)"""
        return """
        // Сбор всех подписчиков с автоскроллом в диалоге Instagram (адаптирован против антифрода)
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

          // === Эмуляция мыши ===
          const createMouseEvent = (type, x, y, target) => {
            const evt = new MouseEvent(type, {
              bubbles: true,
              cancelable: true,
              view: window,
              clientX: x,
              clientY: y
            });
            (target || document.elementFromPoint(x, y) || document.body).dispatchEvent(evt);
          };

          const moveMousePath = async (points, delayMin=8, delayMax=20) => {
            for (const [x, y, el] of points) {
              createMouseEvent('mousemove', x, y, el);
              if (el) el.dispatchEvent(new MouseEvent('mouseover', { bubbles: true }));
              await sleep(delayMin + Math.random() * (delayMax - delayMin));
            }
          };

          const simulateMouseOverList = async (container) => {
            const rect = container.getBoundingClientRect();
            const px = Math.floor(rect.left + 20 + Math.random() * Math.max(40, rect.width * 0.3));
            const pyStart = Math.floor(rect.top + 40);
            const pyEnd = Math.min(window.innerHeight - 10, rect.bottom - 20);
            const steps = 12 + Math.floor(Math.random() * 10);
            const path = [];
            for (let i = 0; i < steps; i++) {
              const t = i / (steps - 1);
              const y = Math.floor(pyStart + t * (pyEnd - pyStart) + Math.sin(t * Math.PI) * 6);
              path.push([px + Math.floor(Math.sin(t*3.14)*3), y, container]);
            }
            await moveMousePath(path, 10, 25);
          };
          
          // Плавная прокрутка малыми шагами для снижения детекта
          const kineticScroll = async (scrollBox, totalDistance) => {
            // Кинетическая прокрутка с ускорением/торможением через RAF
            const direction = totalDistance >= 0 ? 1 : -1;
            const absDist = Math.max(1, Math.abs(totalDistance));
            const duration = 3000 + Math.random() * 2000; // 3-5 секунд на сегмент (~еще на 25% быстрее)
            const startTop = scrollBox.scrollTop;
            const easeInOutCubic = (t) => (t < 0.5) ? 4 * t * t * t : 1 - Math.pow(-2 * t + 2, 3) / 2;
            await new Promise((resolve) => {
              const start = performance.now();
              const frame = (now) => {
                const t = Math.min(1, (now - start) / duration);
                const eased = easeInOutCubic(t);
                const target = startTop + direction * absDist * eased;
                const delta = target - scrollBox.scrollTop;
                const wheel = new WheelEvent('wheel', { deltaY: delta, bubbles: true, cancelable: true });
                scrollBox.dispatchEvent(wheel);
                scrollBox.scrollTop += delta;
                if (t < 1) {
                  requestAnimationFrame(frame);
                } else {
                  resolve();
                }
              };
              requestAnimationFrame(frame);
            });
          };

          const smoothScrollDown = async (scrollBox) => {
            const remaining = scrollBox.scrollHeight - scrollBox.scrollTop - scrollBox.clientHeight;
            if (remaining <= 0) return;
            // Скроллим сегментами ~40-121px (~1.5x быстрее и длиннее)
            const seg = Math.min(remaining, 40 + Math.floor(Math.random() * 81));
            await kineticScroll(scrollBox, seg);
            // Пауза 0.6-2.4с как будто внимательно читаем/ищем элемент (−40%)
            await simulateMouseOverList(scrollBox);
            await sleep(600 + Math.random() * 1800);
          };

          const smoothScrollUpSmall = async (scrollBox) => {
            // Уменьшаем подъем вверх на ~80%
            const upDistance = 30 + Math.floor(Math.random() * 40);
            await kineticScroll(scrollBox, -upDistance);
          };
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
            console.log('Не удалось найти диалог подписчиков или скроллируемую область. Откройте список подписчиков и попробуйте снова.');
            return { followers: [], total_followers: 0, done: false, reason: 'no_scrollbox' };
          }

          // Прогрев: 40-90с с микродействиями
          console.log('🔥 Начинаем прогрев перед сбором подписчиков...');
          const warmupTime = 40000 + Math.random() * 50000;
          const warmupStart = performance.now();
          while (performance.now() - warmupStart < warmupTime) {
            await simulateMouseOverList(scrollBox);
            if (Math.random() < 0.5) await sleep(500 + Math.random() * 1000);
            if (Math.random() < 0.25) await smoothScrollUpSmall(scrollBox);
            await sleep(700 + Math.random() * 1300);
          }
          console.log('✅ Прогрев завершен, начинаем сбор подписчиков...');

          let stableRounds = 0;
          let prevCount = 0;

          collectNow();

          let forcedRetries = 0;
          let scrollPattern = 0; // Счетчик для паттерна 4 вниз, 1 вверх
          let totalScrolls = 0;
          let lastActionWasDown = false;
          let consecutiveNoNewDown = 0; // Кол-во подряд "вниз" без новых людей
          
          while (true) {
            totalScrolls++;
            console.log(`📜 Цикл прокрутки ${totalScrolls}, собрано: ${usernames.size} подписчиков`);
            
            // Паттерн прокрутки: 4 вниз (сильных), 1 вверх (средняя)
            const beforeCount = usernames.size;
            if (scrollPattern < 4) {
              // Прокручиваем вниз
              console.log('⬇️ Прокручиваем вниз...');
              await smoothScrollDown(scrollBox);
              scrollPattern++;
              lastActionWasDown = true;
            } else {
              // Третий раз - немного вверх, как будто перечитываем
              console.log('⬆️ Возвращаемся вверх для перечитывания...');
              await smoothScrollUpSmall(scrollBox);
              await sleep(2000 + Math.random() * 3000); // 2-5 сек пауза
              scrollPattern = 0; // Сбрасываем счетчик
              lastActionWasDown = false;
            }

            // Дополнительно: иногда случайно прокручиваем вверх
            if (Math.random() < 0.15) {
              console.log('🔄 Случайная прокрутка вверх...');
              await smoothScrollUpSmall(scrollBox);
              await sleep(1000 + Math.random() * 2000);
            }

            // Случайные действия для имитации человека
            if (Math.random() < 0.3) {
              console.log('🎭 Случайные действия...');
              await simulateMouseOverList(scrollBox);
              await sleep(1000 + Math.random() * 3000);
            }

            // Небольшая пауза между шагами прокрутки: 0-1.2с (−40%)
            const waitTime = Math.random() * 1200;
            console.log(`⏳ Короткая пауза ${Math.round(waitTime/1000)} сек...`);
            await sleep(waitTime);

            // Дать контенту дорендериться и собрать
            await simulateMouseOverList(scrollBox);
            collectNow();

            const currCount = usernames.size;
            console.log(`📊 После прокрутки: ${currCount} подписчиков (было: ${prevCount})`);

            if (currCount > prevCount) {
              prevCount = currCount;
              stableRounds = 0;
              console.log('✅ Найдены новые подписчики, продолжаем...');
              if (lastActionWasDown) consecutiveNoNewDown = 0;
            } else {
              stableRounds += 1;
              console.log(`⚠️ Новых подписчиков нет, стабильных раундов: ${stableRounds}`);
              if (lastActionWasDown) {
                if (currCount === beforeCount) {
                  consecutiveNoNewDown += 1;
                  console.log(`⬇️⬇️⬇️ Подряд вниз без новых: ${consecutiveNoNewDown}/3`);
                } else {
                  consecutiveNoNewDown = 0;
                }
              }
            }
            // Если три прокрутки вниз подряд не дали новых — делаем сильный доскролл вниз и завершаем при отсутствии новых
            if (consecutiveNoNewDown >= 3) {
              console.log('🏁 3 прокрутки вниз без новых. Делаем сильный доскролл вниз...');
              const beforeForce = usernames.size;
              try {
                scrollBox.scrollTop = scrollBox.scrollHeight;
                await sleep(1500);
                await kineticScroll(scrollBox, Math.min(3000, scrollBox.scrollHeight));
              } catch (e) {}
              await simulateMouseOverList(scrollBox);
              collectNow();
              const afterForce = usernames.size;
              console.log(`📊 После сильного доскролла: ${afterForce} (было: ${beforeForce})`);
              if (afterForce <= beforeForce) {
                console.log('✅ Новых нет и достигнут конец — завершаем сбор.');
                break;
              }
              consecutiveNoNewDown = 0;
            }

            const nearBottom = (scrollBox.scrollHeight - scrollBox.scrollTop - scrollBox.clientHeight) < 10;
            console.log(`📍 У дна: ${nearBottom}, стабильных раундов: ${stableRounds}`);

            // Усиленная логика остановки: несколько пустых раундов + у дна
            if (stableRounds >= 4 && nearBottom) {
              console.log('🔄 Запускаем форсированные попытки догрузки...');
              // Попробуем 5 форсированных попыток догрузки с разными методами
              if (forcedRetries < 5) {
                forcedRetries++;
                console.log(`🔧 Форсированная попытка догрузки ${forcedRetries}/5`);
                
                // Метод 1: Длинная пауза + скролл
                console.log('⏳ Метод 1: Длинная пауза...');
                await sleep(60000 + Math.random() * 60000); // 1-2 минуты
                await smoothScrollDown(scrollBox);
                
                // Метод 2: Прокрутка вверх и вниз для обновления
                if (forcedRetries > 1) {
                  console.log('🔄 Метод 2: Прокрутка вверх-вниз...');
                  await smoothScrollUpSmall(scrollBox);
                  await sleep(10000 + Math.random() * 20000); // 10-30 сек
                  await smoothScrollDown(scrollBox);
                }
                
                // Метод 3: Имитация кликов по элементам для активации
                if (forcedRetries > 2) {
                  console.log('👆 Метод 3: Имитация кликов...');
                  const elements = scrollBox.querySelectorAll('a, div, span');
                  for (let i = 0; i < Math.min(3, elements.length); i++) {
                    const el = elements[Math.floor(Math.random() * elements.length)];
                    el.dispatchEvent(new MouseEvent('mouseover', { bubbles: true }));
                    el.dispatchEvent(new MouseEvent('click', { bubbles: true }));
                    await sleep(1000 + Math.random() * 2000);
                  }
                }
                
                // Метод 4: Принудительное обновление диалога
                if (forcedRetries > 3) {
                  console.log('🔄 Метод 4: Обновление диалога...');
                  const dialog = document.querySelector('div[role="dialog"]');
                  if (dialog) {
                    dialog.scrollTop = 0;
                    await sleep(5000);
                    dialog.scrollTop = dialog.scrollHeight;
                    await sleep(5000);
                  }
                }
                
                collectNow();
                console.log(`📊 После форсированной попытки: ${usernames.size} подписчиков`);
                continue;
              }
              console.log('🏁 Все форсированные попытки исчерпаны, завершаем сбор...');
              await sleep(5000);
              collectNow();
              break;
            }
          }

          const result = {
            followers: Array.from(usernames),
            total_followers: usernames.size,
            done: true,
            timestamp: new Date().toISOString()
          };

          // Возвращаем объект; Python сохранит в JSON и перейдет к следующему циклу
          return result;
        })();
        """
    
    def create_json_file(self, followers_list):
        """Создание JSON файла с подписчиками"""
        self.log_step("СОЗДАНИЕ JSON ФАЙЛА", f"Сохраняем {len(followers_list)} подписчиков в JSON")
        
        try:
            if not followers_list:
                print("❌ Список подписчиков пуст, нечего сохранять")
                return None, []
            
            unique_followers = list(set(followers_list))
            
            data = {
                "username": self.username,
                "timestamp": datetime.now().isoformat(),
                "iteration": self.iteration,
                "total_followers": len(unique_followers),
                "followers": unique_followers,
                "collection_method": "detailed_monitor",
                "status": "success"
            }
            
            timestamp_str = datetime.now().strftime("%Y%m%d_%H%M%S")
            filename = f"followers_{self.username}_{self.iteration}_{timestamp_str}.json"
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(data, f, ensure_ascii=False, indent=2)
            
            if os.path.exists(filename):
                file_size = os.path.getsize(filename)
                print(f"✅ Данные сохранены в файл: {filename}")
                print(f"📊 Уникальных подписчиков: {len(unique_followers)}")
                print(f"📁 Размер файла: {file_size} байт")
                
                # Создаем резервную копию
                backup_filename = f"backup_{filename}"
                with open(backup_filename, 'w', encoding='utf-8') as f:
                    json.dump(data, f, ensure_ascii=False, indent=2)
                print(f"💾 Резервная копия: {backup_filename}")
                
                return filename, unique_followers
            else:
                print("❌ Файл не был создан")
                return None, []
            
        except Exception as e:
            print(f"❌ Ошибка создания JSON файла: {e}")
            return None, []

    def refresh_user_page_before_next_parse(self):
        """Перезаход на страницу пользователя после сохранения, перед новым парсингом"""
        try:
            print("\n🔄 Обновляем данные: перезаходим на страницу пользователя перед новым парсингом...")
            self.driver.get(self.target_page)
            time.sleep(15)
            print("✅ Страница пользователя обновлена")
            return True
        except Exception as e:
            print(f"⚠️ Не удалось обновить страницу пользователя: {e}")
            return False
    
    def wait_2_minutes(self):
        """Ожидание 5 минут"""
        self.log_step("ОЖИДАНИЕ 5 МИНУТ", "Ждем 5 минут перед следующим циклом", wait_time=300)
        
        print("⏳ Ожидание 5 минут...")
        time.sleep(300)  # 5 минут
        print("✅ Ожидание завершено")
    
    def load_previous_followers(self):
        """Загрузка предыдущего списка подписчиков"""
        try:
            # Ищем все файлы по маске followers_{username}_*.json, сортируем по времени изменения
            pattern_prefix = f"followers_{self.username}_"
            all_json = [f for f in os.listdir('.') if f.startswith(pattern_prefix) and f.endswith('.json')]
            if not all_json:
                print("📄 Предыдущие файлы не найдены по шаблону")
                return []

            # Исключаем текущий файл, если уже определён (по итерации)
            def parse_iteration(name: str):
                try:
                    parts = name.replace('.json','').split('_')
                    # followers, username, iteration, timestamp...
                    return int(parts[2]) if len(parts) > 2 else -1
                except:
                    return -1

            current_iteration = self.iteration
            candidates = [f for f in all_json if parse_iteration(f) < current_iteration]
            if not candidates:
                # fallback: если итерации не распарсились — берём все кроме самого свежего
                candidates = all_json[:]

            # Сортируем по времени изменения (mtime) по убыванию и берём самый свежий из кандидатов
            candidates.sort(key=lambda fn: os.path.getmtime(fn), reverse=True)
            chosen_file = candidates[0]
            print(f"📄 Найден предыдущий файл для сравнения: {chosen_file}")
            with open(chosen_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return data.get('followers', data if isinstance(data, list) else [])

        except Exception as e:
            print(f"⚠️ Ошибка загрузки предыдущих данных: {e}")
            return []
    
    def compare_followers(self, current_followers, previous_followers):
        """Сравнение списков подписчиков и вывод разницы"""
        self.log_step("СРАВНЕНИЕ СПИСКОВ", "Анализируем изменения в списке подписчиков")
        
        try:
            current_set = set(current_followers)
            previous_set = set(previous_followers)
            
            new_followers = list(current_set - previous_set)
            lost_followers = list(previous_set - current_set)
            
            print(f"\n📈 АНАЛИЗ ИЗМЕНЕНИЙ:")
            print(f"📊 Текущих подписчиков: {len(current_followers)}")
            print(f"📊 Предыдущих подписчиков: {len(previous_followers)}")
            print(f"➕ Новых подписчиков: {len(new_followers)}")
            print(f"➖ Потерянных подписчиков: {len(lost_followers)}")
            
            if new_followers:
                print(f"\n🆕 НОВЫЕ ПОДПИСЧИКИ ({len(new_followers)}):")
                for follower in new_followers[:10]:
                    print(f"  + {follower}")
                if len(new_followers) > 10:
                    print(f"  ... и еще {len(new_followers) - 10}")
            
            if lost_followers:
                print(f"\n❌ ПОТЕРЯННЫЕ ПОДПИСЧИКИ ({len(lost_followers)}):")
                for follower in lost_followers[:10]:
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
            
            # Если не нашли кнопку, нажимаем Escape
            from selenium.webdriver.common.keys import Keys
            self.driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
            print("✅ Диалог закрыт клавишей Escape")
            time.sleep(1)
            return True
            
        except Exception as e:
            print(f"⚠️ Ошибка закрытия диалога: {e}")
            return False
    
    def run_monitoring_cycle(self):
        """Запуск одного цикла мониторинга"""
        self.iteration += 1
        
        print(f"\n🔄 НАЧИНАЕМ ЦИКЛ #{self.iteration}")
        print("="*60)
        
        # 1. Авторизация (уже выполнена при запуске)
        print("✅ Авторизация уже выполнена")
        
        # 2. Открытие страницы
        if not self.open_target_page():
            print("❌ Не удалось открыть страницу, пропускаем цикл")
            return False
        
        # 3. Открытие подписчиков
        if not self.click_followers_button():
            print("❌ Не удалось открыть список подписчиков, пропускаем цикл")
            return False
        
        # 4. Ожидание 10 минут
        self.wait_for_page_load()
        
        # 5. Проверка что страница открылась
        if not self.verify_page_opened():
            print("❌ Страница подписчиков не открылась, пропускаем цикл")
            return False
        
        # 6. Запуск JS скрипта
        followers_list = self.run_js_script()
        
        if not followers_list:
            print("❌ Не удалось собрать подписчиков, пропускаем цикл")
            self.close_followers_dialog()
            return False
        
        # 7. Создание JSON файла
        filename, unique_followers = self.create_json_file(followers_list)
        
        if not filename:
            print("❌ Не удалось создать JSON файл, пропускаем цикл")
            self.close_followers_dialog()
            return False
        
        # 8. Ожидание 5 минут
        self.wait_2_minutes()
        
        # 9. Сравнение с предыдущим списком (если не первая итерация)
        if self.iteration > 1:
            # Перед новым парсингом снова заходим на страницу для актуализации данных
            self.refresh_user_page_before_next_parse()
            previous_followers = self.load_previous_followers()
            if previous_followers:
                self.compare_followers(unique_followers, previous_followers)
            else:
                print("📊 Предыдущий список не найден, сравнение невозможно")
        else:
            print("📊 Это первая итерация, сравнение невозможно")
        
        # Закрываем диалог
        self.close_followers_dialog()
        
        # Сохраняем данные
        self.followers_data[self.iteration] = {
            "timestamp": datetime.now().isoformat(),
            "followers": unique_followers,
            "count": len(unique_followers),
            "filename": filename
        }
        
        print(f"✅ Цикл #{self.iteration} завершен успешно")
        return True
    
    def run_continuous_monitoring(self):
        """Запуск непрерывного мониторинга"""
        print("\n" + "=" * 60)
        print("🔄 ЗАПУСК ДЕТАЛЬНОГО МОНИТОРИНГА")
        print("=" * 60)
        print("Бот будет выполнять полный цикл каждые 10 минут")
        print("Нажмите Ctrl+C для остановки")
        print()
        
        try:
            while True:
                # Выполняем цикл мониторинга
                success = self.run_monitoring_cycle()
                
                if success:
                    print(f"\n⏳ Ожидание 10 минут до следующего цикла...")
                    print("Нажмите Ctrl+C для остановки")
                    
                    # Ждем 10 минут (600 секунд)
                    time.sleep(600)
                else:
                    print(f"\n⏳ Ошибка в цикле, ожидание 5 минут перед повтором...")
                    time.sleep(300)  # 5 минут при ошибке
                
        except KeyboardInterrupt:
            print("\n\n🛑 МОНИТОРИНГ ОСТАНОВЛЕН ПОЛЬЗОВАТЕЛЕМ")
            print("=" * 60)
            print(f"📊 Всего выполнено циклов: {self.iteration}")
            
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
                "total_cycles": self.iteration,
                "cycles": self.followers_data
            }
            
            filename = f"detailed_monitoring_report_{self.username}_{datetime.now().strftime('%Y%m%d_%H%M%S')}.json"
            
            with open(filename, 'w', encoding='utf-8') as f:
                json.dump(report, f, ensure_ascii=False, indent=2)
            
            print(f"📄 Итоговый отчет сохранен: {filename}")
            
        except Exception as e:
            print(f"⚠️ Ошибка сохранения отчета: {e}")
    
    def run(self):
        """Основной метод запуска"""
        print("🚀 Запуск Детального Instagram Monitor...")
        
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
    print("🤖 ДЕТАЛЬНЫЙ INSTAGRAM MONITOR")
    print("=" * 60)
    print("Подробное логирование каждого шага с паузами")
    print("Полный цикл: авторизация → страница → подписчики → ожидание → проверка → парсинг → JSON → сравнение")
    print()
    
    monitor = DetailedInstagramMonitor()
    monitor.run()

if __name__ == "__main__":
    main()
