#!/usr/bin/env python3
"""
Headless Instagram Parser - многопоточный парсер подписчиков Instagram
Работает в фоновом режиме без GUI для использования на серверах
"""

import json
import os
import time
import uuid
import logging
from datetime import datetime
from typing import Dict, List, Set, Optional, Any
from concurrent.futures import ThreadPoolExecutor, as_completed
from selenium import webdriver
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.common.exceptions import TimeoutException, NoSuchElementException

# Настройка логирования
logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    handlers=[
        logging.FileHandler("parser.log"),
        logging.StreamHandler()
    ]
)
logger = logging.getLogger("HeadlessParser")

class HeadlessInstagramParser:
    """Класс для парсинга подписчиков Instagram в headless режиме"""
    
    def __init__(self, cookies_file: str = "cookies.json", max_workers: int = 4):
        """
        Инициализация парсера
        
        Args:
            cookies_file: Путь к файлу с куки для авторизации
            max_workers: Максимальное количество потоков
        """
        self.cookies_file = cookies_file
        self.max_workers = max_workers
        self.driver = None
        self.target_page = None
        self.username = None
        self.job_id = str(uuid.uuid4())
        self.status = "initialized"
        self.progress = "Инициализация"
        self.started_at = datetime.now().isoformat()
        self.completed_at = None
        self.followers = set()
        self.previous_followers = set()
        self.results_dir = "results"
        
        # Создаем директорию для результатов, если её нет
        if not os.path.exists(self.results_dir):
            os.makedirs(self.results_dir)
    
    def setup_driver(self) -> bool:
        """
        Настройка драйвера Chrome в headless режиме
        
        Returns:
            bool: True если драйвер успешно настроен, иначе False
        """
        try:
            chrome_options = Options()
            chrome_options.add_argument("--headless")
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-gpu")
            chrome_options.add_argument("--window-size=1920,1080")
            chrome_options.add_argument("--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/90.0.4430.212 Safari/537.36")
            
            # Отключаем изображения для ускорения загрузки
            prefs = {"profile.managed_default_content_settings.images": 2}
            chrome_options.add_experimental_option("prefs", prefs)
            
            self.driver = webdriver.Chrome(options=chrome_options)
            self.driver.set_page_load_timeout(30)
            logger.info("Драйвер Chrome успешно настроен в headless режиме")
            return True
        except Exception as e:
            logger.error(f"Ошибка при настройке драйвера: {str(e)}")
            return False
    
    def load_cookies(self) -> List[Dict]:
        """
        Загрузка куки из файла
        
        Returns:
            List[Dict]: Список куки или пустой список в случае ошибки
        """
        try:
            with open(self.cookies_file, 'r', encoding='utf-8') as f:
                cookies = json.load(f)
            logger.info(f"Загружено {len(cookies)} куки из файла {self.cookies_file}")
            return cookies
        except Exception as e:
            logger.error(f"Ошибка при загрузке куки: {str(e)}")
            return []
    
    def set_cookies(self, cookies: List[Dict]) -> bool:
        """
        Установка куки в браузер
        
        Args:
            cookies: Список куки для установки
            
        Returns:
            bool: True если куки успешно установлены, иначе False
        """
        try:
            # Сначала открываем Instagram
            self.driver.get("https://www.instagram.com/")
            time.sleep(2)
            
            # Устанавливаем куки
            for cookie in cookies:
                if 'sameSite' in cookie and cookie['sameSite'] == 'None':
                    cookie['sameSite'] = 'Strict'
                try:
                    self.driver.add_cookie(cookie)
                except Exception as e:
                    logger.warning(f"Не удалось установить куки {cookie.get('name')}: {str(e)}")
            
            # Перезагружаем страницу с куки
            self.driver.get("https://www.instagram.com/")
            time.sleep(3)
            logger.info("Куки успешно установлены")
            return True
        except Exception as e:
            logger.error(f"Ошибка при установке куки: {str(e)}")
            return False
    
    def verify_auth(self) -> bool:
        """
        Проверка авторизации
        
        Returns:
            bool: True если авторизация успешна, иначе False
        """
        try:
            # Проверяем наличие элементов, которые видны только авторизованным пользователям
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.XPATH, "//div[@role='dialog'] | //section[@class='_aano'] | //a[contains(@href, '/direct/inbox/')] | //span[text()='Search']"))
            )
            logger.info("Авторизация успешна")
            return True
        except TimeoutException:
            logger.error("Ошибка авторизации: не найдены элементы авторизованного пользователя")
            return False
        except Exception as e:
            logger.error(f"Ошибка при проверке авторизации: {str(e)}")
            return False
    
    def open_target_page(self) -> bool:
        """
        Открытие целевой страницы
        
        Returns:
            bool: True если страница успешно открыта, иначе False
        """
        try:
            if not self.target_page:
                logger.error("Целевая страница не указана")
                return False
            
            self.driver.get(self.target_page)
            time.sleep(5)
            
            # Проверяем, что страница загрузилась
            try:
                username_element = WebDriverWait(self.driver, 10).until(
                    EC.presence_of_element_located((By.XPATH, "//h2[contains(@class, '_aacl')]"))
                )
                self.username = username_element.text
                logger.info(f"Открыта страница пользователя: {self.username}")
                return True
            except TimeoutException:
                logger.error("Не удалось найти имя пользователя на странице")
                return False
        except Exception as e:
            logger.error(f"Ошибка при открытии целевой страницы: {str(e)}")
            return False
    
    def open_followers_dialog(self) -> bool:
        """
        Открытие диалога с подписчиками
        
        Returns:
            bool: True если диалог успешно открыт, иначе False
        """
        try:
            # Находим ссылку на подписчиков и кликаем
            followers_link = WebDriverWait(self.driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, "//a[contains(@href, '/followers')]"))
            )
            followers_link.click()
            time.sleep(3)
            
            # Проверяем, что диалог открылся
            WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.XPATH, "//div[@role='dialog']"))
            )
            logger.info("Диалог с подписчиками успешно открыт")
            return True
        except TimeoutException:
            logger.error("Не удалось открыть диалог с подписчиками")
            return False
        except Exception as e:
            logger.error(f"Ошибка при открытии диалога с подписчиками: {str(e)}")
            return False
    
    def scroll_followers_dialog(self, max_scrolls: int = 100) -> List[str]:
        """
        Прокрутка диалога с подписчиками и сбор имен
        
        Args:
            max_scrolls: Максимальное количество прокруток
            
        Returns:
            List[str]: Список имен подписчиков
        """
        followers = set()
        scroll_count = 0
        last_height = 0
        
        try:
            # Находим контейнер для прокрутки
            scroll_box = WebDriverWait(self.driver, 10).until(
                EC.presence_of_element_located((By.XPATH, "//div[@role='dialog']//div[contains(@class, '_aano')]"))
            )
            
            while scroll_count < max_scrolls:
                # Собираем имена подписчиков
                follower_elements = self.driver.find_elements(By.XPATH, "//div[@role='dialog']//a[contains(@class, 'notranslate')]")
                for element in follower_elements:
                    followers.add(element.text)
                
                # Прокручиваем диалог
                self.driver.execute_script("arguments[0].scrollTop = arguments[0].scrollHeight", scroll_box)
                time.sleep(2)
                
                # Проверяем, достигли ли конца списка
                new_height = self.driver.execute_script("return arguments[0].scrollHeight", scroll_box)
                if new_height == last_height:
                    # Пробуем еще раз прокрутить и проверить
                    time.sleep(3)
                    self.driver.execute_script("arguments[0].scrollTop = arguments[0].scrollHeight", scroll_box)
                    new_height = self.driver.execute_script("return arguments[0].scrollHeight", scroll_box)
                    if new_height == last_height:
                        logger.info(f"Достигнут конец списка подписчиков после {scroll_count} прокруток")
                        break
                
                last_height = new_height
                scroll_count += 1
                
                # Обновляем прогресс
                self.progress = f"Собрано {len(followers)} подписчиков, прокрутка {scroll_count}/{max_scrolls}"
                logger.info(self.progress)
        
        except Exception as e:
            logger.error(f"Ошибка при прокрутке диалога с подписчиками: {str(e)}")
        
        return list(followers)
    
    def collect_followers_in_chunks(self, chunk_size: int = 20, max_chunks: int = 5) -> List[str]:
        """
        Сбор подписчиков порциями с перезагрузкой диалога
        
        Args:
            chunk_size: Количество прокруток в одной порции
            max_chunks: Максимальное количество порций
            
        Returns:
            List[str]: Объединенный список подписчиков
        """
        all_followers = set()
        
        for chunk in range(max_chunks):
            logger.info(f"Начинаем сбор порции {chunk+1}/{max_chunks}")
            
            # Открываем страницу и диалог заново
            if chunk > 0:
                self.driver.get(self.target_page)
                time.sleep(3)
                if not self.open_followers_dialog():
                    continue
            
            # Собираем подписчиков в текущей порции
            chunk_followers = self.scroll_followers_dialog(max_scrolls=chunk_size)
            all_followers.update(chunk_followers)
            
            logger.info(f"Порция {chunk+1}: собрано {len(chunk_followers)} подписчиков, всего уникальных: {len(all_followers)}")
            
            # Обновляем прогресс
            self.progress = f"Обработано {chunk+1}/{max_chunks} порций, собрано {len(all_followers)} подписчиков"
        
        return list(all_followers)
    
    def process_account(self, url: str) -> Dict[str, Any]:
        """
        Обработка одного аккаунта в отдельном потоке
        
        Args:
            url: URL профиля Instagram
            
        Returns:
            Dict[str, Any]: Результаты парсинга
        """
        result = {
            "status": "failed",
            "url": url,
            "followers": [],
            "error": None
        }
        
        local_driver = None
        
        try:
            # Извлекаем имя пользователя из URL
            username = url.strip("/").split("/")[-1]
            if not username:
                result["error"] = "Не удалось извлечь имя пользователя из URL"
                return result
            
            # Настраиваем локальный драйвер для этого потока
            chrome_options = Options()
            chrome_options.add_argument("--headless")
            chrome_options.add_argument("--no-sandbox")
            chrome_options.add_argument("--disable-dev-shm-usage")
            chrome_options.add_argument("--disable-gpu")
            chrome_options.add_argument("--window-size=1920,1080")
            
            local_driver = webdriver.Chrome(options=chrome_options)
            local_driver.set_page_load_timeout(30)
            
            # Загружаем и устанавливаем куки
            cookies = self.load_cookies()
            if not cookies:
                result["error"] = "Не удалось загрузить куки"
                return result
            
            local_driver.get("https://www.instagram.com/")
            time.sleep(2)
            
            for cookie in cookies:
                if 'sameSite' in cookie and cookie['sameSite'] == 'None':
                    cookie['sameSite'] = 'Strict'
                try:
                    local_driver.add_cookie(cookie)
                except Exception:
                    pass
            
            # Открываем страницу пользователя
            local_driver.get(f"https://www.instagram.com/{username}/")
            time.sleep(5)
            
            # Открываем диалог с подписчиками
            followers_link = WebDriverWait(local_driver, 10).until(
                EC.element_to_be_clickable((By.XPATH, "//a[contains(@href, '/followers')]"))
            )
            followers_link.click()
            time.sleep(3)
            
            # Прокручиваем и собираем подписчиков
            scroll_box = WebDriverWait(local_driver, 10).until(
                EC.presence_of_element_located((By.XPATH, "//div[@role='dialog']//div[contains(@class, '_aano')]"))
            )
            
            followers = set()
            scroll_count = 0
            last_height = 0
            
            while scroll_count < 50:  # Ограничиваем количество прокруток для каждого потока
                follower_elements = local_driver.find_elements(By.XPATH, "//div[@role='dialog']//a[contains(@class, 'notranslate')]")
                for element in follower_elements:
                    followers.add(element.text)
                
                local_driver.execute_script("arguments[0].scrollTop = arguments[0].scrollHeight", scroll_box)
                time.sleep(2)
                
                new_height = local_driver.execute_script("return arguments[0].scrollHeight", scroll_box)
                if new_height == last_height:
                    time.sleep(3)
                    local_driver.execute_script("arguments[0].scrollTop = arguments[0].scrollHeight", scroll_box)
                    new_height = local_driver.execute_script("return arguments[0].scrollHeight", scroll_box)
                    if new_height == last_height:
                        break
                
                last_height = new_height
                scroll_count += 1
            
            result["status"] = "completed"
            result["followers"] = list(followers)
            
            logger.info(f"Успешно собрано {len(followers)} подписчиков для {username}")
            
        except Exception as e:
            result["error"] = str(e)
            logger.error(f"Ошибка при обработке аккаунта {url}: {str(e)}")
        
        finally:
            # Закрываем локальный драйвер
            if local_driver:
                try:
                    local_driver.quit()
                except:
                    pass
        
        return result
    
    def parse_multiple_accounts(self, urls: List[str]) -> Dict[str, Any]:
        """
        Многопоточный парсинг нескольких аккаунтов
        
        Args:
            urls: Список URL профилей Instagram
            
        Returns:
            Dict[str, Any]: Результаты парсинга для всех аккаунтов
        """
        results = {}
        
        with ThreadPoolExecutor(max_workers=self.max_workers) as executor:
            future_to_url = {executor.submit(self.process_account, url): url for url in urls}
            
            for future in as_completed(future_to_url):
                url = future_to_url[future]
                try:
                    result = future.result()
                    results[url] = result
                except Exception as e:
                    results[url] = {
                        "status": "failed",
                        "url": url,
                        "followers": [],
                        "error": str(e)
                    }
        
        return results
    
    def parse_account(self, url: str) -> Dict[str, Any]:
        """
        Парсинг одного аккаунта
        
        Args:
            url: URL профиля Instagram
            
        Returns:
            Dict[str, Any]: Результаты парсинга
        """
        self.target_page = url
        self.status = "running"
        self.progress = "Запуск браузера"
        
        result = {
            "job_id": self.job_id,
            "status": "failed",
            "username": None,
            "current_followers": 0,
            "new_followers": [],
            "lost_followers": [],
            "new_count": 0,
            "lost_count": 0,
            "timestamp": datetime.now().isoformat(),
            "followers_list": []
        }
        
        try:
            # Настраиваем драйвер
            if not self.setup_driver():
                self.status = "failed"
                return result
            
            # Загружаем куки
            cookies = self.load_cookies()
            if not cookies:
                self.status = "failed"
                return result
            
            # Устанавливаем куки
            if not self.set_cookies(cookies):
                self.status = "failed"
                return result
            
            # Проверяем авторизацию
            if not self.verify_auth():
                self.status = "failed"
                return result
            
            # Открываем целевую страницу
            if not self.open_target_page():
                self.status = "failed"
                return result
            
            # Извлекаем имя пользователя из URL
            username = url.strip("/").split("/")[-1]
            result["username"] = username or self.username
            
            # Загружаем предыдущие результаты, если есть
            previous_file = os.path.join(self.results_dir, f"{result['username']}_followers.json")
            if os.path.exists(previous_file):
                try:
                    with open(previous_file, 'r', encoding='utf-8') as f:
                        previous_data = json.load(f)
                        self.previous_followers = set(previous_data.get("followers_list", []))
                except Exception as e:
                    logger.warning(f"Не удалось загрузить предыдущие результаты: {str(e)}")
            
            # Открываем диалог с подписчиками
            if not self.open_followers_dialog():
                self.status = "failed"
                return result
            
            # Собираем подписчиков
            self.progress = "Сбор подписчиков"
            followers_list = self.collect_followers_in_chunks()
            self.followers = set(followers_list)
            
            # Обновляем результаты
            result["status"] = "completed"
            result["current_followers"] = len(self.followers)
            result["followers_list"] = list(self.followers)
            
            # Сравниваем с предыдущими результатами
            if self.previous_followers:
                new_followers = self.followers - self.previous_followers
                lost_followers = self.previous_followers - self.followers
                
                result["new_followers"] = list(new_followers)
                result["lost_followers"] = list(lost_followers)
                result["new_count"] = len(new_followers)
                result["lost_count"] = len(lost_followers)
            
            # Сохраняем результаты
            output_file = os.path.join(self.results_dir, f"{result['username']}_followers.json")
            with open(output_file, 'w', encoding='utf-8') as f:
                json.dump(result, f, ensure_ascii=False, indent=2)
            
            logger.info(f"Результаты сохранены в {output_file}")
            
            self.status = "completed"
            self.completed_at = datetime.now().isoformat()
            
        except Exception as e:
            logger.error(f"Ошибка при парсинге аккаунта: {str(e)}")
            self.status = "failed"
            result["error"] = str(e)
        
        finally:
            # Закрываем драйвер
            if self.driver:
                try:
                    self.driver.quit()
                except:
                    pass
        
        return result
    
    def get_status(self) -> Dict[str, Any]:
        """
        Получение текущего статуса задачи
        
        Returns:
            Dict[str, Any]: Статус задачи
        """
        return {
            "job_id": self.job_id,
            "status": self.status,
            "progress": self.progress,
            "started_at": self.started_at,
            "completed_at": self.completed_at
        }


# Пример использования
if __name__ == "__main__":
    parser = HeadlessInstagramParser(cookies_file="cookies.json", max_workers=4)
    result = parser.parse_account("https://www.instagram.com/instagram/")
    print(json.dumps(result, indent=2, ensure_ascii=False))