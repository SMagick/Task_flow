from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
                             QPushButton, QLabel, QFrame, QDialog, QScrollArea)
from PyQt6.QtCore import Qt, QDate

from task_dialog import TaskDialog


def truncate_title(title: str, max_length: int = 40) -> str:
    if not title:
        return "Без названия"
    if len(title) > max_length:
        return title[:max_length] + "..."
    return title


def clean_title(title: str) -> str:
    """Очищает название задачи от даты и информации о смещении"""
    import re
    title = re.sub(r'\s*\(\d{2}\.\d{2}(?:\.\d{4})?\)', '', title)
    title = re.sub(r'\s*\[сдвиг[^\]]*\]', '', title)
    title = re.sub(r'\s*\(сдвиг[^\)]*\)', '', title)
    return title.strip()


class DayScheduleView(QWidget):
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.db = db
        self.current_date = QDate.currentDate()
        self.setup_ui()
        self.load_tasks()
    
    def setup_ui(self):
        layout = QVBoxLayout()
        layout.setContentsMargins(0, 0, 0, 0)
        
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: transparent;
            }
            QScrollBar:vertical {
                width: 10px;
                background: #3D3D3D;
            }
            QScrollBar::handle:vertical {
                background: #E65100;
                border-radius: 5px;
            }
        """)
        
        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(0, 0, 0, 0)
        content_layout.setSpacing(0)
        
        self.schedule_grid = QGridLayout()
        self.schedule_grid.setSpacing(0)
        self.schedule_grid.setContentsMargins(0, 0, 0, 0)
        
        time_header = QLabel("Время")
        time_header.setFixedHeight(60)
        time_header.setStyleSheet("""
            QLabel {
                background-color: #E65100;
                color: white;
                font-weight: bold;
                font-size: 20px;
                padding: 10px;
                border: 1px solid #BF360C;
            }
        """)
        time_header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.schedule_grid.addWidget(time_header, 0, 0)
        
        task_header = QLabel("Задачи")
        task_header.setFixedHeight(60)
        task_header.setStyleSheet("""
            QLabel {
                background-color: #E65100;
                color: white;
                font-weight: bold;
                font-size: 20px;
                padding: 10px;
                border: 1px solid #BF360C;
            }
        """)
        task_header.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.schedule_grid.addWidget(task_header, 0, 1)
        
        self.hour_rows = []
        for hour in range(24):
            time_cell = QWidget()
            time_cell.setStyleSheet("""
                QWidget {
                    background-color: #3D3D3D;
                    border: 1px solid #555;
                }
            """)
            time_layout = QVBoxLayout()
            time_layout.setContentsMargins(0, 0, 0, 0)
            time_layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
            
            hour_label = QLabel(f"{hour:02d}:00")
            hour_label.setStyleSheet("""
                QLabel {
                    font-weight: bold;
                    color: #E0E0E0;
                    font-size: 16px;
                    background-color: transparent;
                    border: none;
                }
            """)
            hour_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            time_layout.addWidget(hour_label)
            time_cell.setLayout(time_layout)
            
            task_cell = QFrame()
            task_cell.setStyleSheet("""
                QFrame {
                    background-color: #3D3D3D;
                    border: 1px solid #555;
                }
                QFrame:hover {
                    background-color: #4D4D4D;
                }
            """)
            task_layout = QVBoxLayout()
            task_layout.setContentsMargins(8, 8, 8, 8)
            task_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
            task_cell.setLayout(task_layout)
            
            self.schedule_grid.addWidget(time_cell, hour + 1, 0)
            self.schedule_grid.addWidget(task_cell, hour + 1, 1)
            
            self.hour_rows.append({
                'hour': hour,
                'time_cell': time_cell,
                'task_cell': task_cell,
                'task_layout': task_layout,
                'tasks': []
            })
        
        self.schedule_grid.setColumnStretch(0, 1)
        self.schedule_grid.setColumnStretch(1, 6)
        
        for row in range(25):
            self.schedule_grid.setRowStretch(row, 0)
        
        content_layout.addLayout(self.schedule_grid)
        scroll_area.setWidget(content_widget)
        layout.addWidget(scroll_area)
        
        self.setLayout(layout)
    
    def update_day_label(self):
        pass
    
    def update_row_heights(self):
        for row_data in self.hour_rows:
            task_count = row_data['task_layout'].count()
            actual_task_count = 0
            for i in range(task_count):
                item = row_data['task_layout'].itemAt(i)
                if item and item.widget():
                    text = item.widget().text() if hasattr(item.widget(), 'text') else ""
                    if text != "—":
                        actual_task_count += 1
            
            height = max(50, actual_task_count * 55 + 10)
            
            row_data['time_cell'].setMinimumHeight(height)
            row_data['task_cell'].setMinimumHeight(height)
    
    def prev_day(self):
        self.current_date = self.current_date.addDays(-1)
        self.load_tasks()
    
    def next_day(self):
        self.current_date = self.current_date.addDays(1)
        self.load_tasks()
    
    def go_to_today(self):
        self.current_date = QDate.currentDate()
        self.load_tasks()
    
    def is_task_visible_on_date(self, task: dict, date: QDate) -> bool:
        start_date_str = task.get('start_date')
        end_date_str = task.get('end_date')
        date_str = date.toString("yyyy-MM-dd")
        
        if not start_date_str and not end_date_str:
            return True
        
        if start_date_str and end_date_str:
            return start_date_str <= date_str <= end_date_str
        elif start_date_str:
            return date_str >= start_date_str
        elif end_date_str:
            return date_str <= end_date_str
        
        return False
    
    def get_task_start_hour(self, task: dict, current_date: QDate) -> int:
        start_time_str = task.get('start_time', '00:00')
        start_date_str = task.get('start_date')
        date_str = current_date.toString("yyyy-MM-dd")
        
        start_hour = 0
        
        try:
            if start_date_str == date_str:
                start_hour = int(start_time_str.split(':')[0])
            else:
                start_hour = 0
        except:
            start_hour = 0
        
        return start_hour
    
    def get_task_end_hour(self, task: dict, current_date: QDate) -> int:
        end_time_str = task.get('end_time', '23:59')
        end_date_str = task.get('end_date')
        date_str = current_date.toString("yyyy-MM-dd")
        
        end_hour = 23
        
        try:
            if end_date_str == date_str:
                end_hour = int(end_time_str.split(':')[0])
            else:
                end_hour = 23
        except:
            end_hour = 23
        
        return end_hour
    
    def get_task_start_minutes(self, task: dict, current_date: QDate) -> int:
        start_time_str = task.get('start_time', '00:00')
        start_date_str = task.get('start_date')
        date_str = current_date.toString("yyyy-MM-dd")
        
        try:
            if start_date_str == date_str:
                parts = start_time_str.split(':')
                return int(parts[0]) * 60 + int(parts[1])
            else:
                return 0
        except:
            return 0
    
    def load_tasks(self):
        for row in self.hour_rows:
            while row['task_layout'].count():
                item = row['task_layout'].takeAt(0)
                if item.widget():
                    item.widget().deleteLater()
            row['tasks'].clear()
        
        all_tasks = self.db.get_active_tasks()
        
        day_tasks = []
        for task in all_tasks:
            if self.is_task_visible_on_date(task, self.current_date):
                day_tasks.append(task)
        
        meeting_hours = set()
        
        for task in day_tasks:
            if task.get('meeting', 0) == 1:
                start_hour = self.get_task_start_hour(task, self.current_date)
                end_hour = self.get_task_end_hour(task, self.current_date)
                for hour in range(start_hour, end_hour + 1):
                    if 0 <= hour < 24:
                        meeting_hours.add(hour)
        
        tasks_to_display = []
        
        for task in day_tasks:
            if task.get('meeting', 0) == 1:
                start_hour = self.get_task_start_hour(task, self.current_date)
                end_hour = self.get_task_end_hour(task, self.current_date)
                task_start_minutes = self.get_task_start_minutes(task, self.current_date)
                for hour in range(start_hour, end_hour + 1):
                    if 0 <= hour < 24:
                        tasks_to_display.append({
                            'task': task,
                            'hour': hour,
                            'start_minutes': task_start_minutes,
                            'is_meeting': True
                        })
        
        for task in day_tasks:
            if task.get('meeting', 0) != 1:
                start_hour = self.get_task_start_hour(task, self.current_date)
                end_hour = self.get_task_end_hour(task, self.current_date)
                task_start_minutes = self.get_task_start_minutes(task, self.current_date)
                
                for hour in range(start_hour, end_hour + 1):
                    if 0 <= hour < 24 and hour not in meeting_hours:
                        tasks_to_display.append({
                            'task': task,
                            'hour': hour,
                            'start_minutes': task_start_minutes,
                            'is_meeting': False
                        })
        
        tasks_to_display.sort(key=lambda x: (x['hour'], x['start_minutes']))
        
        for item in tasks_to_display:
            hour = item['hour']
            task = item['task']
            task_meeting = item['is_meeting']
            
            if 0 <= hour < 24:
                row = self.hour_rows[hour]
                
                task_color = task.get('color', '#fff9c4')
                raw_title = task.get('title', 'Без названия')
                clean_task_title = clean_title(raw_title)
                task_priority = task.get('priority', 1)
                start_time_str = task.get('start_time', '00:00')
                end_time_str = task.get('end_time', '23:59')
                start_date_str = task.get('start_date', '')
                end_date_str = task.get('end_date', '')
                
                task_frame = QFrame()
                
                if task_meeting:
                    task_frame.setStyleSheet(f"""
                        QFrame {{
                            background-color: {task_color};
                            border-radius: 6px;
                            margin: 3px;
                            border: 3px solid #E65100;
                        }}
                        QFrame:hover {{
                            border: 3px solid #BF360C;
                            margin: 3px;
                        }}
                    """)
                else:
                    task_frame.setStyleSheet(f"""
                        QFrame {{
                            background-color: {task_color};
                            border-radius: 6px;
                            margin: 3px;
                            border: none;
                        }}
                        QFrame:hover {{
                            border: none;
                            margin: 3px;
                        }}
                    """)
                
                task_layout = QHBoxLayout()
                task_layout.setContentsMargins(8, 5, 8, 5)
                
                time_info = f"{start_time_str}-{end_time_str}"
                task_label = QLabel(f"{truncate_title(clean_task_title, 40)} [{time_info}]")
                task_label.setStyleSheet("font-size: 14px; font-weight: bold; color: #000000; background-color: transparent; border: none;")
                task_label.setWordWrap(True)
                task_label.setToolTip(f"{raw_title}\n{start_date_str} {start_time_str} - {end_date_str} {end_time_str}\n{'【ВСТРЕЧА】' if task_meeting else ''}")
                task_label.mouseDoubleClickEvent = lambda e, t=task: self.edit_task(t)
                task_layout.addWidget(task_label, 1)
                
                if task_priority == 3:
                    star_label = QLabel("★")
                    star_label.setStyleSheet("color: #ff0000; font-size: 18px; font-weight: bold; background-color: transparent; border: none;")
                    task_layout.addWidget(star_label)
                
                task_frame.setLayout(task_layout)
                row['task_layout'].addWidget(task_frame)
                row['tasks'].append(task_frame)
        
        for row in self.hour_rows:
            if row['task_layout'].count() == 0:
                empty_label = QLabel("—")
                empty_label.setStyleSheet("color: #666; font-size: 18px; background-color: transparent; border: none;")
                empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
                row['task_layout'].addWidget(empty_label)
        
        self.update_row_heights()
    
    def edit_task(self, task):
        dialog = TaskDialog(self, task)
        if dialog.exec():
            updated_data = dialog.get_task_data()
            self.db.update_task(task['id'], **updated_data)
            self.load_tasks()
            if self.parent():
                if hasattr(self.parent(), 'load_all_week_tasks'):
                    self.parent().load_all_week_tasks()
                if hasattr(self.parent(), 'priority_week_column'):
                    self.parent().priority_week_column.load_tasks()
                if hasattr(self.parent(), 'calendar_view'):
                    self.parent().calendar_view.load_tasks()