#!/usr/bin/env python3
"""
Instagram Follower API - FastAPI REST API для Instagram мониторинга
Предоставляет эндпоинты для управления Instagram ботом
"""

import asyncio
import json
import os
import time
from datetime import datetime
from typing import Optional, List, Dict, Any
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
import uvicorn

# Импортируем наш монитор
from detailed_instagram_monitor import DetailedInstagramMonitor

app = FastAPI(
    title="Instagram Follower API",
    description="REST API для мониторинга подписчиков Instagram",
    version="1.0.0"
)

# CORS настройки
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Глобальные переменные для управления ботом
active_bots = {}
bot_tasks = {}

class BotRequest(BaseModel):
    username: str
    cookies_file: Optional[str] = "cookies.json"
    max_iterations: Optional[int] = 10
    delay_between_iterations: Optional[int] = 600  # 10 минут

class BotResponse(BaseModel):
    bot_id: str
    status: str
    message: str
    username: str
    created_at: str

class BotStatus(BaseModel):
    bot_id: str
    status: str
    username: str
    iteration: int
    total_followers: int
    last_update: str
    is_running: bool

class FollowersData(BaseModel):
    bot_id: str
    username: str
    iteration: int
    total_followers: int
    followers: List[str]
    timestamp: str
    filename: str

@app.get("/")
async def root():
    """Корневой эндпоинт"""
    return {
        "message": "Instagram Follower API",
        "version": "1.0.0",
        "status": "running",
        "active_bots": len(active_bots)
    }

@app.post("/bots/start", response_model=BotResponse)
async def start_bot(request: BotRequest, background_tasks: BackgroundTasks):
    """Запуск нового бота для мониторинга"""
    try:
        # Генерируем уникальный ID для бота
        bot_id = f"bot_{int(time.time())}_{request.username}"
        
        # Создаем экземпляр монитора
        monitor = DetailedInstagramMonitor(cookies_file=request.cookies_file)
        monitor.target_page = f"https://www.instagram.com/{request.username}/"
        monitor.username = request.username
        
        # Сохраняем бота
        active_bots[bot_id] = {
            "monitor": monitor,
            "username": request.username,
            "status": "starting",
            "iteration": 0,
            "total_followers": 0,
            "created_at": datetime.now().isoformat(),
            "last_update": datetime.now().isoformat(),
            "is_running": False
        }
        
        # Запускаем бота в фоне
        task = asyncio.create_task(run_bot_background(bot_id, request.max_iterations, request.delay_between_iterations))
        bot_tasks[bot_id] = task
        
        return BotResponse(
            bot_id=bot_id,
            status="started",
            message=f"Бот запущен для {request.username}",
            username=request.username,
            created_at=datetime.now().isoformat()
        )
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка запуска бота: {str(e)}")

async def run_bot_background(bot_id: str, max_iterations: int, delay: int):
    """Фоновый запуск бота"""
    try:
        bot_data = active_bots[bot_id]
        monitor = bot_data["monitor"]
        
        # Обновляем статус
        bot_data["status"] = "running"
        bot_data["is_running"] = True
        
        # Настройка драйвера
        if not monitor.setup_driver():
            bot_data["status"] = "error"
            bot_data["is_running"] = False
            return
        
        # Загрузка куки
        cookies = monitor.load_cookies()
        if not cookies:
            bot_data["status"] = "error"
            bot_data["is_running"] = False
            return
        
        # Установка куки
        if not monitor.set_cookies(cookies):
            bot_data["status"] = "error"
            bot_data["is_running"] = False
            return
        
        # Проверка авторизации
        if not monitor.verify_auth():
            bot_data["status"] = "error"
            bot_data["is_running"] = False
            return
        
        # Запуск циклов мониторинга
        for iteration in range(1, max_iterations + 1):
            if bot_id not in active_bots:
                break
                
            bot_data["iteration"] = iteration
            bot_data["last_update"] = datetime.now().isoformat()
            
            # Выполняем цикл мониторинга
            success = monitor.run_monitoring_cycle()
            
            if success:
                bot_data["status"] = "running"
            else:
                bot_data["status"] = "error"
                break
            
            # Ожидание между итерациями
            if iteration < max_iterations:
                await asyncio.sleep(delay)
        
        # Завершение работы
        bot_data["status"] = "completed"
        bot_data["is_running"] = False
        
        # Закрытие браузера
        try:
            monitor.driver.quit()
        except:
            pass
            
    except Exception as e:
        if bot_id in active_bots:
            active_bots[bot_id]["status"] = "error"
            active_bots[bot_id]["is_running"] = False
            active_bots[bot_id]["error"] = str(e)

@app.get("/bots", response_model=List[BotStatus])
async def get_bots():
    """Получение списка всех ботов"""
    bots = []
    for bot_id, bot_data in active_bots.items():
        bots.append(BotStatus(
            bot_id=bot_id,
            status=bot_data["status"],
            username=bot_data["username"],
            iteration=bot_data["iteration"],
            total_followers=bot_data["total_followers"],
            last_update=bot_data["last_update"],
            is_running=bot_data["is_running"]
        ))
    return bots

@app.get("/bots/{bot_id}", response_model=BotStatus)
async def get_bot(bot_id: str):
    """Получение информации о конкретном боте"""
    if bot_id not in active_bots:
        raise HTTPException(status_code=404, detail="Бот не найден")
    
    bot_data = active_bots[bot_id]
    return BotStatus(
        bot_id=bot_id,
        status=bot_data["status"],
        username=bot_data["username"],
        iteration=bot_data["iteration"],
        total_followers=bot_data["total_followers"],
        last_update=bot_data["last_update"],
        is_running=bot_data["is_running"]
    )

@app.delete("/bots/{bot_id}")
async def stop_bot(bot_id: str):
    """Остановка бота"""
    if bot_id not in active_bots:
        raise HTTPException(status_code=404, detail="Бот не найден")
    
    # Останавливаем задачу
    if bot_id in bot_tasks:
        bot_tasks[bot_id].cancel()
        del bot_tasks[bot_id]
    
    # Закрываем браузер
    try:
        monitor = active_bots[bot_id]["monitor"]
        if monitor.driver:
            monitor.driver.quit()
    except:
        pass
    
    # Удаляем бота
    del active_bots[bot_id]
    
    return {"message": f"Бот {bot_id} остановлен"}

@app.get("/bots/{bot_id}/followers", response_model=List[FollowersData])
async def get_bot_followers(bot_id: str):
    """Получение данных о подписчиках бота"""
    if bot_id not in active_bots:
        raise HTTPException(status_code=404, detail="Бот не найден")
    
    bot_data = active_bots[bot_id]
    monitor = bot_data["monitor"]
    
    # Ищем файлы с данными
    followers_data = []
    username = bot_data["username"]
    
    for filename in os.listdir("."):
        if filename.startswith(f"followers_{username}_") and filename.endswith(".json"):
            try:
                with open(filename, 'r', encoding='utf-8') as f:
                    data = json.load(f)
                
                followers_data.append(FollowersData(
                    bot_id=bot_id,
                    username=username,
                    iteration=data.get("iteration", 0),
                    total_followers=len(data.get("followers", [])),
                    followers=data.get("followers", []),
                    timestamp=data.get("timestamp", ""),
                    filename=filename
                ))
            except:
                continue
    
    return sorted(followers_data, key=lambda x: x.iteration, reverse=True)

@app.get("/bots/{bot_id}/latest")
async def get_latest_followers(bot_id: str):
    """Получение последних данных о подписчиках"""
    if bot_id not in active_bots:
        raise HTTPException(status_code=404, detail="Бот не найден")
    
    bot_data = active_bots[bot_id]
    username = bot_data["username"]
    
    # Ищем самый новый файл
    latest_file = None
    latest_time = 0
    
    for filename in os.listdir("."):
        if filename.startswith(f"followers_{username}_") and filename.endswith(".json"):
            try:
                file_time = os.path.getmtime(filename)
                if file_time > latest_time:
                    latest_time = file_time
                    latest_file = filename
            except:
                continue
    
    if not latest_file:
        raise HTTPException(status_code=404, detail="Данные о подписчиках не найдены")
    
    try:
        with open(latest_file, 'r', encoding='utf-8') as f:
            data = json.load(f)
        
        return {
            "bot_id": bot_id,
            "username": username,
            "filename": latest_file,
            "total_followers": len(data.get("followers", [])),
            "followers": data.get("followers", []),
            "timestamp": data.get("timestamp", ""),
            "iteration": data.get("iteration", 0)
        }
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Ошибка чтения файла: {str(e)}")

@app.get("/health")
async def health_check():
    """Проверка здоровья API"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat(),
        "active_bots": len(active_bots),
        "running_bots": sum(1 for bot in active_bots.values() if bot["is_running"])
    }

if __name__ == "__main__":
    print("🚀 Запуск Instagram Follower API...")
    print("📡 API будет доступен по адресу: http://localhost:8000")
    print("📚 Документация: http://localhost:8000/docs")
    
    uvicorn.run(
        "instagram_api:app",
        host="0.0.0.0",
        port=8000,
        reload=True,
        log_level="info"
    )
