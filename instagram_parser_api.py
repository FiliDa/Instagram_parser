#!/usr/bin/env python3
"""
Instagram Parser API - FastAPI REST API для парсинга подписчиков Instagram
Соответствует спецификации OpenAPI из файла API INST.yaml
"""

import json
import os
import time
import uuid
from datetime import datetime
from typing import Dict, List, Optional, Any
from fastapi import FastAPI, HTTPException, BackgroundTasks
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from pydantic import BaseModel, Field, HttpUrl
import uvicorn

# Импортируем наш парсер
from headless_parser import HeadlessInstagramParser

app = FastAPI(
    title="Instagram Parser API",
    description="API для парсинга подписчиков Instagram",
    version="2.0",
    docs_url="/docs",
    redoc_url="/redoc"
)

# CORS настройки
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Глобальные переменные для управления задачами
active_jobs = {}

# Модели данных
class ParseRequest(BaseModel):
    url: HttpUrl = Field(..., description="URL профиля Instagram для парсинга")
    job_name: Optional[str] = Field(None, description="Опциональное имя задачи для идентификации")

class JobStatus(BaseModel):
    job_id: str = Field(..., description="Уникальный идентификатор задачи")
    status: str = Field(..., description="Текущий статус задачи", enum=["queued", "running", "completed", "failed"])
    progress: Optional[str] = Field(None, description="Текстовое описание прогресса")
    started_at: datetime = Field(..., description="Время начала выполнения")
    completed_at: Optional[datetime] = Field(None, description="Время завершения выполнения")

class Error(BaseModel):
    error: str = Field(..., description="Описание ошибки")
    detail: Optional[str] = Field(None, description="Детальная информация об ошибке")

class ParseResult(BaseModel):
    job_id: str = Field(..., description="Уникальный идентификатор задачи")
    status: str = Field(..., description="Статус задачи", enum=["completed", "failed"])
    username: Optional[str] = Field(None, description="Имя пользователя Instagram")
    current_followers: Optional[int] = Field(None, description="Текущее количество подписчиков")
    new_followers: Optional[List[str]] = Field(None, description="Список новых подписчиков")
    lost_followers: Optional[List[str]] = Field(None, description="Список отписавшихся подписчиков")
    new_count: Optional[int] = Field(None, description="Количество новых подписчиков")
    lost_count: Optional[int] = Field(None, description="Количество отписавшихся подписчиков")
    timestamp: Optional[datetime] = Field(None, description="Время завершения парсинга")
    followers_list: Optional[List[str]] = Field(None, description="Полный список подписчиков")

@app.get("/health")
async def health_check():
    """Проверка здоровья сервиса"""
    return {
        "status": "healthy",
        "timestamp": datetime.now().isoformat()
    }

@app.post("/parse", response_model=JobStatus)
async def start_parsing(request: ParseRequest, background_tasks: BackgroundTasks):
    """Запуск парсинга подписчиков"""
    try:
        # Генерируем уникальный ID для задачи
        job_id = str(uuid.uuid4())
        
        # Создаем экземпляр парсера
        parser = HeadlessInstagramParser(cookies_file="cookies.json", max_workers=4)
        
        # Сохраняем задачу
        active_jobs[job_id] = {
            "parser": parser,
            "url": str(request.url),
            "job_name": request.job_name,
            "status": "queued",
            "progress": "В очереди",
            "started_at": datetime.now().isoformat(),
            "completed_at": None,
            "result": None
        }
        
        # Запускаем задачу в фоне
        background_tasks.add_task(run_parsing_job, job_id)
        
        return JobStatus(
            job_id=job_id,
            status="queued",
            progress="Задача добавлена в очередь",
            started_at=datetime.now(),
            completed_at=None
        )
        
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

async def run_parsing_job(job_id: str):
    """Выполнение задачи парсинга в фоне"""
    job = active_jobs[job_id]
    parser = job["parser"]
    url = job["url"]
    
    try:
        # Обновляем статус
        job["status"] = "running"
        job["progress"] = "Запуск парсинга"
        
        # Запускаем парсинг
        result = parser.parse_account(url)
        
        # Обновляем статус и результат
        job["status"] = result.get("status", "failed")
        job["progress"] = "Завершено" if job["status"] == "completed" else "Ошибка"
        job["completed_at"] = datetime.now().isoformat()
        job["result"] = result
        
    except Exception as e:
        job["status"] = "failed"
        job["progress"] = f"Ошибка: {str(e)}"
        job["completed_at"] = datetime.now().isoformat()
        job["result"] = {"error": str(e)}

@app.get("/status/{job_id}", response_model=JobStatus)
async def get_job_status(job_id: str):
    """Получение статуса задачи"""
    if job_id not in active_jobs:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    
    job = active_jobs[job_id]
    
    # Преобразуем строки ISO в datetime объекты
    started_at = datetime.fromisoformat(job["started_at"]) if isinstance(job["started_at"], str) else job["started_at"]
    completed_at = datetime.fromisoformat(job["completed_at"]) if job["completed_at"] and isinstance(job["completed_at"], str) else job["completed_at"]
    
    return JobStatus(
        job_id=job_id,
        status=job["status"],
        progress=job["progress"],
        started_at=started_at,
        completed_at=completed_at
    )

@app.get("/result/{job_id}")
async def get_job_result(job_id: str):
    """Получение результатов парсинга"""
    if job_id not in active_jobs:
        raise HTTPException(status_code=404, detail="Задача не найдена")
    
    job = active_jobs[job_id]
    
    # Если задача еще выполняется
    if job["status"] == "running" or job["status"] == "queued":
        return {"status": "running"}
    
    # Если задача завершилась с ошибкой
    if job["status"] == "failed":
        return {
            "status": "failed",
            "error": job.get("result", {}).get("error", "Неизвестная ошибка")
        }
    
    # Если задача успешно завершена
    if job["result"]:
        result = job["result"]
        
        # Преобразуем timestamp в ISO формат, если он не строка
        if "timestamp" in result and not isinstance(result["timestamp"], str):
            result["timestamp"] = result["timestamp"].isoformat()
        
        return ParseResult(
            job_id=job_id,
            status="completed",
            username=result.get("username"),
            current_followers=result.get("current_followers"),
            new_followers=result.get("new_followers"),
            lost_followers=result.get("lost_followers"),
            new_count=result.get("new_count"),
            lost_count=result.get("lost_count"),
            timestamp=result.get("timestamp"),
            followers_list=result.get("followers_list")
        )
    
    # Если результат отсутствует
    return {
        "status": "failed",
        "error": "Результаты отсутствуют"
    }

# Запуск сервера
if __name__ == "__main__":
    uvicorn.run("instagram_parser_api:app", host="0.0.0.0", port=8080, reload=True)