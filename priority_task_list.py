from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QLabel, QScrollArea, 
                             QFrame, QHBoxLayout, QPushButton)
from PyQt6.QtCore import Qt, QDate


def truncate_title(title: str, max_length: int = 30) -> str:
    if not title:
        return "Без названия"
    if len(title) > max_length:
        return title[:max_length] + "..."
    return title


class PriorityWeekColumn(QWidget):
    """Колонка для отображения задач с приоритетом 3 на неделю"""
    
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.db = db
        self.current_week_start = None
        self.setup_ui()
    
    def setup_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(0)
        layout.setContentsMargins(0, 0, 0, 0)
        
        self.header_label = QLabel("ПРИОРИТЕТЫ\nНЕДЕЛИ")
        self.header_label.setFixedHeight(60)
        self.header_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.header_label.setStyleSheet("""
            QLabel {
                font-size: 16px;
                font-weight: bold;
                color: white;
                background-color: #E65100;
                padding: 6px;
                border: 1px solid #BF360C;
                border-bottom: none;
            }
        """)
        layout.addWidget(self.header_label)
        
        self.scroll_area = QScrollArea()
        self.scroll_area.setWidgetResizable(True)
        self.scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.scroll_area.setStyleSheet("""
            QScrollArea {
                border: 1px solid #555;
                background-color: #3D3D3D;
            }
            QScrollBar:vertical {
                width: 8px;
                background: #3D3D3D;
            }
            QScrollBar::handle:vertical {
                background: #E65100;
                border-radius: 4px;
            }
            QScrollBar::handle:vertical:hover {
                background: #BF360C;
            }
        """)
        
        self.container = QWidget()
        self.container.setStyleSheet("background-color: #3D3D3D;")
        self.tasks_layout = QVBoxLayout()
        self.tasks_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.tasks_layout.setSpacing(5)
        self.tasks_layout.setContentsMargins(5, 5, 5, 5)
        self.container.setLayout(self.tasks_layout)
        
        self.scroll_area.setWidget(self.container)
        layout.addWidget(self.scroll_area)
        
        self.setLayout(layout)
    
    def set_week_start(self, week_start: QDate):
        self.current_week_start = week_start
    
    def load_tasks(self):
        while self.tasks_layout.count():
            item = self.tasks_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        if not self.current_week_start:
            empty_label = QLabel("Нет задач")
            empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            empty_label.setStyleSheet("color: #888; font-size: 13px; padding: 20px;")
            self.tasks_layout.addWidget(empty_label)
            return
        
        week_end = self.current_week_start.addDays(6)
        all_tasks = self.db.get_tasks()
        
        priority_tasks = []
        for task in all_tasks:
            if task.get('priority', 1) != 3:
                continue
            if task.get('status') == 'done':
                continue
            
            start_date_str = task.get('start_date')
            end_date_str = task.get('end_date')
            
            in_week = False
            
            if start_date_str and end_date_str:
                task_start = QDate.fromString(start_date_str, "yyyy-MM-dd")
                task_end = QDate.fromString(end_date_str, "yyyy-MM-dd")
                in_week = (task_start <= week_end and task_end >= self.current_week_start)
            elif start_date_str:
                task_start = QDate.fromString(start_date_str, "yyyy-MM-dd")
                in_week = (task_start <= week_end)
            elif end_date_str:
                task_end = QDate.fromString(end_date_str, "yyyy-MM-dd")
                in_week = (task_end >= self.current_week_start)
            else:
                in_week = True
            
            if in_week:
                priority_tasks.append(task)
        
        priority_tasks.sort(key=lambda x: x.get('start_date', '9999-99-99'))
        
        if len(priority_tasks) == 0:
            empty_label = QLabel("Нет задач\nвысшего\nприоритета")
            empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            empty_label.setStyleSheet("color: #888; font-size: 13px; padding: 20px;")
            self.tasks_layout.addWidget(empty_label)
        else:
            for task in priority_tasks:
                task_widget = self.create_task_panel(task)
                self.tasks_layout.addWidget(task_widget)
    
    def create_task_panel(self, task):
        panel = QFrame()
        panel.setStyleSheet("""
            QFrame {
                background-color: #D32F2F;
                border-radius: 5px;
                margin: 3px;
            }
            QFrame:hover {
                background-color: #B71C1C;
            }
        """)
        
        layout = QVBoxLayout()
        layout.setContentsMargins(10, 8, 10, 8)
        layout.setSpacing(4)
        
        title_text = task.get('title', 'Без названия')
        start_time = task.get('start_time', '')
        end_time = task.get('end_time', '')
        
        if start_time and end_time:
            time_str = f"{start_time}-{end_time}"
        elif start_time:
            time_str = f"с {start_time}"
        elif end_time:
            time_str = f"до {end_time}"
        else:
            time_str = "время не указано"
        
        full_text = f"{title_text} [{time_str}]"
        if len(full_text) > 35:
            full_text = full_text[:32] + "..."
        
        title_label = QLabel(full_text)
        title_label.setStyleSheet("font-size: 12px; font-weight: bold; color: white; background-color: transparent; border: none;")
        title_label.setWordWrap(True)
        title_label.setAlignment(Qt.AlignmentFlag.AlignLeft)
        title_label.setToolTip(f"{title_text}\nВремя: {start_time} - {end_time}")
        layout.addWidget(title_label)
        
        panel.setLayout(layout)
        return panel