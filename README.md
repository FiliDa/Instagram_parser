# Instagram Browser Automation

Скрипт для автоматизации Instagram браузера с авторизацией по куки.

## Возможности

- ✅ Автоматический запуск браузера Chrome/Chromium
- ✅ Авторизация по куки без ввода логина/пароля
- ✅ Выбор целевой страницы перед запуском
- ✅ Автоматическое открытие нужной страницы
- ✅ Ожидание закрытия браузера пользователем
- ✅ Работа на Windows и Linux системах

## Установка

### 1. Установка зависимостей

```bash
# Ubuntu/Debian
sudo apt update
sudo apt install python3 python3-pip chromium-browser

# Или для Google Chrome
wget -q -O - https://dl.google.com/linux/linux_signing_key.pub | sudo apt-key add -
echo 'deb [arch=amd64] http://dl.google.com/linux/chrome/deb/ stable main' | sudo tee /etc/apt/sources.list.d/google-chrome.list
sudo apt update
sudo apt install google-chrome-stable
```

### 2. Установка Python пакетов

```bash
pip3 install -r requirements.txt
```

### 3. Автоматическая установка и запуск

```bash
chmod +x install_and_run.sh
./install_and_run.sh
```

## Использование

### Новый скрипт с выбором страницы (РЕКОМЕНДУЕТСЯ)

```bash
python3 instagram_browser_with_target.py
```

Или через простой запуск:
```bash
python3 run_with_target.py
```

### Старый скрипт (только авторизация)

```bash
python3 instagram_browser.py
```

### Обновление куки

1. Откройте Instagram в браузере и авторизуйтесь
2. Откройте DevTools (F12)
3. Перейдите в Application/Storage → Cookies → https://www.instagram.com
4. Скопируйте нужные куки в файл `cookies.json` (файл добавлен в .gitignore, не хранится в репозитории)

### Важные куки для Instagram

- `sessionid` - основная сессия
- `csrftoken` - токен безопасности
- `ds_user_id` - ID пользователя
- `datr` - токен устройства
- `ig_did` - ID устройства Instagram

## Структура файлов

```
├── instagram_browser_with_target.py  # НОВЫЙ: Скрипт с выбором страницы
├── run_with_target.py               # Простой запуск нового скрипта
├── instagram_browser.py             # Старый скрипт (только авторизация)
├── cookies.json                     # Файл с куки
├── requirements.txt                 # Python зависимости
├── install_and_run.sh               # Скрипт установки и запуска
└── README.md                       # Документация (этот файл)
```

## Как работает

### Новый скрипт (instagram_browser_with_target.py):
1. Запрашивает у пользователя целевую страницу
2. Запускает Chrome/Chromium браузер
3. Переходит на Instagram.com
4. Устанавливает куки из файла `cookies.json`
5. Проверяет авторизацию
6. Открывает целевую страницу
7. Ждет закрытия браузера пользователем

### Старый скрипт (instagram_browser.py):
1. Запускает Chrome/Chromium браузер
2. Переходит на Instagram.com
3. Устанавливает куки из файла `cookies.json`
4. Проверяет авторизацию
5. Ждет закрытия браузера пользователем

## Примеры использования нового скрипта

### Открытие профиля пользователя:
```
👉 Введите страницу: @username
👉 Введите страницу: username
👉 Введите страницу: https://www.instagram.com/username/
```

### Открытие конкретного поста:
```
👉 Введите страницу: https://www.instagram.com/username/p/ABC123/
```

### Открытие хэштега:
```
👉 Введите страницу: https://www.instagram.com/explore/tags/hashtag/
```

### Открытие локации:
```
👉 Введите страницу: https://www.instagram.com/explore/locations/123456/
```

## Использование с парсингом

После запуска нового скрипта:
1. Введите нужную страницу
2. Браузер откроется авторизованным на этой странице
3. Запустите JavaScript код парсинга в консоли браузера

После запуска старого скрипта:
1. Браузер откроется авторизованным
2. Перейдите к нужному профилю
3. Откройте список подписчиков
4. Запустите JavaScript код парсинга в консоли браузера

## Устранение проблем

### Браузер не запускается
- Убедитесь что установлен Chrome/Chromium
- Проверьте что ChromeDriver совместим с версией браузера

### Авторизация не работает
- Проверьте актуальность куки в `cookies.json`
- Убедитесь что `sessionid` не истек
- Обновите куки из браузера

### Ошибки в Linux
- Установите зависимости: `sudo apt install python3 python3-pip chromium-browser`
- Для headless режима: `sudo apt install xvfb`
