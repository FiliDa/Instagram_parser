#!/usr/bin/env python3
"""
Telegram Bot для Instagram Follower API
Управление Instagram мониторингом через Telegram
"""

import asyncio
import json
import requests
import logging
from datetime import datetime
from telegram import Update, InlineKeyboardButton, InlineKeyboardMarkup
from telegram.ext import Application, CommandHandler, CallbackQueryHandler, ContextTypes
from telegram.constants import ParseMode
import os

# Настройка логирования
logging.basicConfig(
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s',
    level=logging.INFO
)
logger = logging.getLogger(__name__)

# Конфигурация
TELEGRAM_TOKEN = os.getenv("TELEGRAM_BOT_TOKEN", "")
API_BASE_URL = "http://localhost:8000"

class InstagramTelegramBot:
    def __init__(self):
        self.api_url = API_BASE_URL
        
    async def start(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда /start"""
        welcome_text = """
🤖 *Instagram Follower Bot*

Добро пожаловать! Этот бот поможет вам мониторить подписчиков Instagram.

*Доступные команды:*
/start - Начать работу
/help - Помощь
/bots - Список активных ботов
/start_bot - Запустить новый бот
/status - Статус API

*Быстрые действия:*
• Мониторинг подписчиков
• Автоматическое сканирование
• Уведомления об изменениях
• Экспорт данных

Используйте /help для получения подробной информации.
        """
        
        keyboard = [
            [InlineKeyboardButton("📊 Мои боты", callback_data="my_bots")],
            [InlineKeyboardButton("🚀 Запустить бота", callback_data="start_bot")],
            [InlineKeyboardButton("📈 Статус", callback_data="status")],
            [InlineKeyboardButton("❓ Помощь", callback_data="help")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            welcome_text,
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=reply_markup
        )
    
    async def help_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда /help"""
        help_text = """
📚 *Помощь по Instagram Follower Bot*

*Основные команды:*

🤖 *Управление ботами:*
/start_bot - Запустить новый бот для мониторинга
/bots - Показать все активные боты
/stop_bot - Остановить бота

📊 *Мониторинг:*
/status - Статус системы
/followers - Получить данные о подписчиках
/latest - Последние данные

⚙️ *Настройки:*
• Автоматическое сканирование каждые 10 минут
• Поддержка гигантских аккаунтов (до 20 часов работы)
• Двойное сканирование с перезагрузкой страницы
• Экспорт в JSON формате

*Примеры использования:*
1. `/start_bot username` - Запустить мониторинг пользователя
2. `/bots` - Посмотреть активные боты
3. `/followers bot_id` - Получить данные подписчиков

*Поддерживаемые аккаунты:*
• Обычные аккаунты (до 100K подписчиков)
• Крупные аккаунты (до 1M подписчиков)
• Гигантские аккаунты (1M+ подписчиков)

Для получения помощи используйте кнопки ниже.
        """
        
        keyboard = [
            [InlineKeyboardButton("🚀 Запустить бота", callback_data="start_bot")],
            [InlineKeyboardButton("📊 Мои боты", callback_data="my_bots")],
            [InlineKeyboardButton("📈 Статус", callback_data="status")],
            [InlineKeyboardButton("🔙 Назад", callback_data="back_to_main")]
        ]
        reply_markup = InlineKeyboardMarkup(keyboard)
        
        await update.message.reply_text(
            help_text,
            parse_mode=ParseMode.MARKDOWN,
            reply_markup=reply_markup
        )
    
    async def start_bot_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда /start_bot"""
        if not context.args:
            await update.message.reply_text(
                "❌ Укажите username для мониторинга\n"
                "Пример: `/start_bot username`",
                parse_mode=ParseMode.MARKDOWN
            )
            return
        
        username = context.args[0]
        await self.start_bot_process(update, username)
    
    async def start_bot_process(self, update: Update, context: str, username: str = None):
        """Процесс запуска бота"""
        if not username:
            await update.message.reply_text(
                "Введите username для мониторинга:",
                reply_markup=InlineKeyboardMarkup([[
                    InlineKeyboardButton("❌ Отмена", callback_data="cancel")
                ]])
            )
            return
        
        try:
            # Отправляем запрос к API
            response = requests.post(f"{self.api_url}/bots/start", json={
                "username": username,
                "cookies_file": "cookies.json",
                "max_iterations": 10,
                "delay_between_iterations": 600
            })
            
            if response.status_code == 200:
                data = response.json()
                bot_id = data["bot_id"]
                
                success_text = f"""
✅ *Бот успешно запущен!*

*Детали:*
• Username: `{username}`
• Bot ID: `{bot_id}`
• Статус: Запускается...
• Время: {datetime.now().strftime('%H:%M:%S')}

*Что происходит:*
1. 🔐 Авторизация в Instagram
2. 🌐 Открытие страницы {username}
3. 👥 Сканирование подписчиков
4. 🔄 Повторное сканирование с перезагрузкой
5. 💾 Сохранение данных

Используйте /bots для отслеживания прогресса.
                """
                
                keyboard = [
                    [InlineKeyboardButton("📊 Мои боты", callback_data="my_bots")],
                    [InlineKeyboardButton("📈 Статус бота", callback_data=f"bot_status_{bot_id}")],
                    [InlineKeyboardButton("🛑 Остановить", callback_data=f"stop_bot_{bot_id}")]
                ]
                reply_markup = InlineKeyboardMarkup(keyboard)
                
                await update.message.reply_text(
                    success_text,
                    parse_mode=ParseMode.MARKDOWN,
                    reply_markup=reply_markup
                )
            else:
                error_data = response.json()
                await update.message.reply_text(
                    f"❌ Ошибка запуска бота: {error_data.get('detail', 'Неизвестная ошибка')}"
                )
                
        except Exception as e:
            await update.message.reply_text(f"❌ Ошибка: {str(e)}")
    
    async def bots_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда /bots"""
        try:
            response = requests.get(f"{self.api_url}/bots")
            if response.status_code == 200:
                bots = response.json()
                
                if not bots:
                    await update.message.reply_text("📊 Активных ботов нет")
                    return
                
                text = "📊 *Активные боты:*\n\n"
                keyboard = []
                
                for bot in bots:
                    status_emoji = {
                        "running": "🟢",
                        "starting": "🟡", 
                        "completed": "✅",
                        "error": "❌"
                    }.get(bot["status"], "⚪")
                    
                    text += f"""
{status_emoji} *{bot['username']}*
• ID: `{bot['bot_id']}`
• Статус: {bot['status']}
• Итерация: {bot['iteration']}
• Подписчиков: {bot['total_followers']}
• Обновлено: {bot['last_update'][:19]}
"""
                    keyboard.append([
                        InlineKeyboardButton(f"📈 {bot['username']}", callback_data=f"bot_status_{bot['bot_id']}"),
                        InlineKeyboardButton("🛑", callback_data=f"stop_bot_{bot['bot_id']}")
                    ])
                
                keyboard.append([InlineKeyboardButton("🔄 Обновить", callback_data="my_bots")])
                keyboard.append([InlineKeyboardButton("🔙 Назад", callback_data="back_to_main")])
                
                reply_markup = InlineKeyboardMarkup(keyboard)
                
                await update.message.reply_text(
                    text,
                    parse_mode=ParseMode.MARKDOWN,
                    reply_markup=reply_markup
                )
            else:
                await update.message.reply_text("❌ Ошибка получения списка ботов")
                
        except Exception as e:
            await update.message.reply_text(f"❌ Ошибка: {str(e)}")
    
    async def status_command(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Команда /status"""
        try:
            response = requests.get(f"{self.api_url}/health")
            if response.status_code == 200:
                data = response.json()
                
                status_text = f"""
📈 *Статус системы*

• Статус: {data['status']}
• Активных ботов: {data['active_bots']}
• Работающих ботов: {data['running_bots']}
• Время: {data['timestamp'][:19]}

*API статус:* ✅ Работает
*Telegram Bot:* ✅ Работает
                """
                
                keyboard = [
                    [InlineKeyboardButton("📊 Мои боты", callback_data="my_bots")],
                    [InlineKeyboardButton("🔄 Обновить", callback_data="status")],
                    [InlineKeyboardButton("🔙 Назад", callback_data="back_to_main")]
                ]
                reply_markup = InlineKeyboardMarkup(keyboard)
                
                await update.message.reply_text(
                    status_text,
                    parse_mode=ParseMode.MARKDOWN,
                    reply_markup=reply_markup
                )
            else:
                await update.message.reply_text("❌ API недоступен")
                
        except Exception as e:
            await update.message.reply_text(f"❌ Ошибка: {str(e)}")
    
    async def button_callback(self, update: Update, context: ContextTypes.DEFAULT_TYPE):
        """Обработка нажатий кнопок"""
        query = update.callback_query
        await query.answer()
        
        data = query.data
        
        if data == "my_bots":
            await self.bots_command(update, context)
        elif data == "start_bot":
            await self.start_bot_process(update, context)
        elif data == "status":
            await self.status_command(update, context)
        elif data == "help":
            await self.help_command(update, context)
        elif data == "back_to_main":
            await self.start(update, context)
        elif data.startswith("bot_status_"):
            bot_id = data.replace("bot_status_", "")
            await self.show_bot_status(update, context, bot_id)
        elif data.startswith("stop_bot_"):
            bot_id = data.replace("stop_bot_", "")
            await self.stop_bot(update, context, bot_id)
        elif data == "cancel":
            await query.edit_message_text("❌ Операция отменена")
    
    async def show_bot_status(self, update: Update, context: ContextTypes.DEFAULT_TYPE, bot_id: str):
        """Показать статус конкретного бота"""
        try:
            response = requests.get(f"{self.api_url}/bots/{bot_id}")
            if response.status_code == 200:
                bot = response.json()
                
                status_emoji = {
                    "running": "🟢",
                    "starting": "🟡",
                    "completed": "✅", 
                    "error": "❌"
                }.get(bot["status"], "⚪")
                
                text = f"""
{status_emoji} *Статус бота*

• Username: `{bot['username']}`
• ID: `{bot['bot_id']}`
• Статус: {bot['status']}
• Итерация: {bot['iteration']}
• Подписчиков: {bot['total_followers']}
• Работает: {'Да' if bot['is_running'] else 'Нет'}
• Обновлено: {bot['last_update'][:19]}
                """
                
                keyboard = [
                    [InlineKeyboardButton("📊 Подписчики", callback_data=f"followers_{bot_id}")],
                    [InlineKeyboardButton("🔄 Обновить", callback_data=f"bot_status_{bot_id}")],
                    [InlineKeyboardButton("🛑 Остановить", callback_data=f"stop_bot_{bot_id}")],
                    [InlineKeyboardButton("🔙 Назад", callback_data="my_bots")]
                ]
                reply_markup = InlineKeyboardMarkup(keyboard)
                
                await query.edit_message_text(
                    text,
                    parse_mode=ParseMode.MARKDOWN,
                    reply_markup=reply_markup
                )
            else:
                await query.edit_message_text("❌ Бот не найден")
                
        except Exception as e:
            await query.edit_message_text(f"❌ Ошибка: {str(e)}")
    
    async def stop_bot(self, update: Update, context: ContextTypes.DEFAULT_TYPE, bot_id: str):
        """Остановить бота"""
        try:
            response = requests.delete(f"{self.api_url}/bots/{bot_id}")
            if response.status_code == 200:
                await query.edit_message_text(f"✅ Бот {bot_id} остановлен")
            else:
                await query.edit_message_text("❌ Ошибка остановки бота")
                
        except Exception as e:
            await query.edit_message_text(f"❌ Ошибка: {str(e)}")

def main():
    """Запуск Telegram бота"""
    print("🤖 Запуск Instagram Telegram Bot...")
    print(f"📡 API URL: {API_BASE_URL}")
    
    # Создаем приложение
    if not TELEGRAM_TOKEN:
        raise RuntimeError("TELEGRAM_BOT_TOKEN не задан. Установите переменную окружения.")
    application = Application.builder().token(TELEGRAM_TOKEN).build()
    
    # Создаем экземпляр бота
    bot = InstagramTelegramBot()
    
    # Добавляем обработчики команд
    application.add_handler(CommandHandler("start", bot.start))
    application.add_handler(CommandHandler("help", bot.help_command))
    application.add_handler(CommandHandler("bots", bot.bots_command))
    application.add_handler(CommandHandler("status", bot.status_command))
    application.add_handler(CommandHandler("start_bot", bot.start_bot_command))
    
    # Добавляем обработчик кнопок
    application.add_handler(CallbackQueryHandler(bot.button_callback))
    
    print("✅ Telegram Bot запущен!")
    print("📱 Используйте /start для начала работы")
    
    # Запускаем бота
    application.run_polling()

if __name__ == "__main__":
    main()
