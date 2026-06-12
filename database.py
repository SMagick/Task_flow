import sqlite3
from datetime import datetime
from typing import List, Dict, Optional
import random


class Database:
    def __init__(self, db_path="task_flow.db"):
        self.db_path = db_path
        self.init_db()
    
    def get_connection(self):
        return sqlite3.connect(self.db_path)
    
    def init_db(self):
        """Создание таблиц"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            
            cursor.execute('''
                CREATE TABLE IF NOT EXISTS tasks (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    title TEXT NOT NULL,
                    description TEXT,
                    status TEXT DEFAULT 'in_progress',
                    priority INTEGER DEFAULT 1,
                    created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                    start_date TEXT,
                    start_time TEXT,
                    end_date TEXT,
                    end_time TEXT,
                    auto_complete INTEGER DEFAULT 0,
                    meeting INTEGER DEFAULT 0,
                    color TEXT DEFAULT '#fff9c4',
                    series_id TEXT
                )
            ''')
            
            cursor.execute("PRAGMA table_info(tasks)")
            columns = [column[1] for column in cursor.fetchall()]
            if 'meeting' not in columns:
                cursor.execute("ALTER TABLE tasks ADD COLUMN meeting INTEGER DEFAULT 0")
            if 'series_id' not in columns:
                cursor.execute("ALTER TABLE tasks ADD COLUMN series_id TEXT")
            
            conn.commit()
    
    def get_random_color(self) -> str:
        """Получить случайный цвет из палитры"""
        colors = [
            '#FFCDD2', '#F8BBD0', '#E1BEE7', '#C5E1A5', '#C8E6C9',
            '#BBDEFB', '#B3E5FC', '#FFE0B2', '#FFCCBC', '#D1C4E9'
        ]
        return random.choice(colors)
    
    def generate_series_id(self) -> str:
        """Сгенерировать уникальный ID для серии повторяющихся задач"""
        import uuid
        return str(uuid.uuid4())
        
    def get_tasks(self, status: Optional[str] = None) -> List[Dict]:
        """Получить задачи с возможной фильтрацией по статусу"""
        with self.get_connection() as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            if status:
                cursor.execute(
                    "SELECT * FROM tasks WHERE status = ? ORDER BY priority DESC, created_at DESC",
                    (status,)
                )
            else:
                cursor.execute("SELECT * FROM tasks ORDER BY priority DESC, created_at DESC")
            
            return [dict(row) for row in cursor.fetchall()]
    
    def get_active_tasks(self) -> List[Dict]:
        """Получить только активные (не выполненные) задачи"""
        with self.get_connection() as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            cursor.execute(
                "SELECT * FROM tasks WHERE status != 'done' ORDER BY priority DESC, created_at DESC"
            )
            return [dict(row) for row in cursor.fetchall()]
    
    def add_task(self, title: str, description: str = "", 
                 start_date: str = "", start_time: str = "",
                 end_date: str = "", end_time: str = "",
                 priority: int = 1, auto_complete: bool = False,
                 meeting: bool = False,
                 color: str = None,
                 series_id: str = None) -> int:
        """Добавить новую задачу"""
        if color is None:
            color = self.get_random_color()
        
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute('''
                INSERT INTO tasks (title, description, start_date, start_time, end_date, end_time, priority, status, auto_complete, meeting, color, series_id)
                VALUES (?, ?, ?, ?, ?, ?, ?, 'in_progress', ?, ?, ?, ?)
            ''', (title, description, start_date, start_time, end_date, end_time, priority, 1 if auto_complete else 0, 1 if meeting else 0, color, series_id))
            conn.commit()
            return cursor.lastrowid
    
    def update_task(self, task_id: int, **kwargs):
        """Обновить задачу"""
        allowed_fields = ['title', 'description', 'status', 'priority', 
                         'start_date', 'start_time', 'end_date', 'end_time', 
                         'auto_complete', 'meeting', 'color', 'series_id']
        updates = {k: v for k, v in kwargs.items() if k in allowed_fields}
        
        if updates:
            with self.get_connection() as conn:
                cursor = conn.cursor()
                set_clause = ", ".join([f"{k} = ?" for k in updates.keys()])
                values = list(updates.values()) + [task_id]
                cursor.execute(f"UPDATE tasks SET {set_clause} WHERE id = ?", values)
                conn.commit()
    
    def delete_task(self, task_id: int):
        """Удалить задачу"""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM tasks WHERE id = ?", (task_id,))
            conn.commit()
    
    def check_and_update_tasks(self):
        """
        Проверить задачи:
        1. Если наступила дата/время окончания И auto_complete = 1 -> переместить в 'done'
        2. Если наступила дата/время окончания И meeting = 1 -> переместить в 'done'
        """
        current_datetime = datetime.now()
        today = current_datetime.date().isoformat()
        current_time = current_datetime.strftime("%H:%M")
        
        updated_count = 0
        messages = []
        
        with self.get_connection() as conn:
            conn.row_factory = sqlite3.Row
            cursor = conn.cursor()
            
            cursor.execute('''
                SELECT id, title, end_date, end_time, meeting, auto_complete FROM tasks 
                WHERE status = 'in_progress' 
                AND (auto_complete = 1 OR meeting = 1)
                AND end_date IS NOT NULL 
                AND end_date != ''
                AND end_date <= ?
            ''', (today,))
            tasks_to_complete = cursor.fetchall()
            
            for task in tasks_to_complete:
                should_complete = True
                end_time = task['end_time']
                
                if end_time and task['end_date'] == today:
                    if end_time > current_time:
                        should_complete = False
                
                if should_complete:
                    cursor.execute('''
                        UPDATE tasks SET status = 'done' WHERE id = ?
                    ''', (task['id'],))
                    updated_count += 1
                    if task['meeting']:
                        messages.append(f"'{task['title']}' → Встреча завершена")
                    else:
                        messages.append(f"'{task['title']}' → Выполнено (авто-завершение)")
            
            conn.commit()
            
        return updated_count, messages