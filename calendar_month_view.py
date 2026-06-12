from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QGridLayout,
                             QPushButton, QLabel, QFrame, QScrollArea)
from PyQt6.QtCore import Qt, QDate

from task_dialog import TaskDialog


def truncate_title(title: str, max_length: int = 15) -> str:
    """Обрезать название задачи до указанной длины"""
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


class CalendarMonthView(QWidget):
    """Виджет месячного календаря - разделение на полосы по задачам"""
    
    def __init__(self, db, parent=None):
        super().__init__(parent)
        self.db = db
        self.current_date = QDate.currentDate()
        self.setup_ui()
        self.load_tasks()
    
    def setup_ui(self):
        main_layout = QVBoxLayout()
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        scroll_area = QScrollArea()
        scroll_area.setWidgetResizable(True)
        scroll_area.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        scroll_area.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll_area.setStyleSheet("""
            QScrollArea {
                border: none;
                background-color: transparent;
            }
            QScrollBar:vertical {
                width: 12px;
                background: #3D3D3D;
                border-radius: 6px;
            }
            QScrollBar::handle:vertical {
                background: #E65100;
                border-radius: 6px;
                min-height: 30px;
            }
            QScrollBar::handle:vertical:hover {
                background: #BF360C;
            }
            QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {
                height: 0px;
            }
        """)
        
        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(10, 0, 10, 10)
        content_layout.setSpacing(0)
        
        weekdays_layout = QHBoxLayout()
        weekdays_layout.setSpacing(0)
        weekdays = ["ПН", "ВТ", "СР", "ЧТ", "ПТ", "СБ", "ВС"]
        for day in weekdays:
            day_label = QLabel(day)
            day_label.setFixedHeight(60)
            day_label.setStyleSheet("""
                QLabel {
                    font-weight: bold;
                    background-color: #E65100;
                    color: white;
                    border: 1px solid #BF360C;
                    font-size: 20px;
                }
            """)
            day_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            weekdays_layout.addWidget(day_label, 1)
        
        content_layout.addLayout(weekdays_layout)
        
        self.calendar_grid = QGridLayout()
        self.calendar_grid.setSpacing(0)
        self.calendar_grid.setContentsMargins(0, 0, 0, 0)
        content_layout.addLayout(self.calendar_grid)
        
        self.day_cells = []
        for row in range(6):
            row_cells = []
            for col in range(7):
                day_frame = QFrame()
                day_frame.setStyleSheet("""
                    QFrame {
                        background-color: #3D3D3D;
                        border: 1px solid #555;
                    }
                """)
                day_layout = QVBoxLayout()
                day_layout.setContentsMargins(0, 0, 0, 0)
                day_layout.setSpacing(0)
                
                header_frame = QFrame()
                header_frame.setFixedHeight(50)
                header_frame.setStyleSheet("""
                    QFrame {
                        background-color: #4D4D4D;
                        border-bottom: 1px solid #555;
                    }
                """)
                header_layout = QHBoxLayout()
                header_layout.setContentsMargins(12, 12, 12, 12)
                
                header_label = QLabel()
                header_label.setStyleSheet("font-weight: bold; font-size: 18px; color: #E65100; border: none;")
                header_label.setAlignment(Qt.AlignmentFlag.AlignLeft)
                header_layout.addWidget(header_label)
                header_frame.setLayout(header_layout)
                day_layout.addWidget(header_frame)
                
                tasks_container = QWidget()
                tasks_container.setStyleSheet("background-color: #3D3D3D;")
                tasks_layout = QVBoxLayout()
                tasks_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
                tasks_layout.setSpacing(2)
                tasks_layout.setContentsMargins(8, 8, 8, 8)
                tasks_container.setLayout(tasks_layout)
                day_layout.addWidget(tasks_container, 1)
                
                day_frame.setLayout(day_layout)
                self.calendar_grid.addWidget(day_frame, row, col)
                row_cells.append({
                    'frame': day_frame,
                    'header_frame': header_frame,
                    'header_label': header_label,
                    'tasks_container': tasks_container,
                    'tasks_layout': tasks_layout,
                    'date': None,
                    'row': row,
                    'col': col
                })
            self.day_cells.append(row_cells)
        for row in range(6):
            self.calendar_grid.setRowStretch(row, 1)
            self.calendar_grid.setRowMinimumHeight(row, 120)
        for col in range(7):
            self.calendar_grid.setColumnStretch(col, 1)
        scroll_area.setWidget(content_widget)
        main_layout.addWidget(scroll_area, 1)
        self.setLayout(main_layout)
    
    def prev_month(self):
        self.current_date = self.current_date.addMonths(-1)
        self.load_tasks()
    
    def next_month(self):
        self.current_date = self.current_date.addMonths(1)
        self.load_tasks()
    
    def go_to_today(self):
        self.current_date = QDate.currentDate()
        self.load_tasks()
    
    def create_task_panel(self, task_info):
        task = task_info['task']
        task_color = task.get('color', '#fff9c4')
        raw_title = task.get('title', 'Без названия')
        clean_task_title = clean_title(raw_title)
        task_priority = task.get('priority', 1)
        
        task_panel = QFrame()
        task_panel.setStyleSheet(f"""
            QFrame {{
                background-color: {task_color};
                border: none;
                border-radius: 5px;
                margin: 2px;
            }}
            QFrame:hover {{
                background-color: {task_color};
            }}
        """)
        
        task_panel.setMinimumHeight(40)
        task_panel.setMaximumHeight(50)
        
        task_layout = QHBoxLayout()
        task_layout.setContentsMargins(12, 8, 12, 8)
        task_layout.setSpacing(8)
        
        task_label = QLabel(truncate_title(clean_task_title, 25))
        task_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #000000; background-color: transparent; border: none;")
        task_label.setWordWrap(True)
        task_label.setToolTip(f"{raw_title}\n{task.get('start_date', '')} - {task.get('end_date', '')}")
        task_label.mouseDoubleClickEvent = lambda e, t=task: self.edit_task(t)
        task_layout.addWidget(task_label, 1)
        
        if task_priority == 3:
            star_label = QLabel("★")
            star_label.setStyleSheet("color: #ff0000; font-size: 18px; font-weight: bold; background-color: transparent; border: none;")
            task_layout.addWidget(star_label)
        
        task_panel.setLayout(task_layout)
        task_panel.setProperty('task_id', task['id'])
        
        return task_panel
    
    def adjust_row_heights(self):
        max_tasks_per_row = {}
        for row in range(6):
            max_tasks = 0
            for col in range(7):
                cell = self.day_cells[row][col]
                if cell['date'] is not None:
                    task_count = cell['tasks_layout'].count()
                    actual_task_count = 0
                    for i in range(task_count):
                        item = cell['tasks_layout'].itemAt(i)
                        if item and item.widget() and not isinstance(item.widget(), QLabel):
                            actual_task_count += 1
                    if actual_task_count > max_tasks:
                        max_tasks = actual_task_count
            max_tasks_per_row[row] = max(1, max_tasks)
        
        for row in range(6):
            base_height = 80 + max_tasks_per_row[row] * 45
            self.calendar_grid.setRowMinimumHeight(row, base_height)
    
    def load_tasks(self):
        all_tasks = self.db.get_active_tasks()
        
        first_day = QDate(self.current_date.year(), self.current_date.month(), 1)
        last_day = QDate(self.current_date.year(), self.current_date.month(), 
                        self.current_date.daysInMonth())
        
        date_tasks = {}
        
        for task in all_tasks:
            start_date_str = task.get('start_date')
            end_date_str = task.get('end_date')
            task_title = task.get('title', 'Без названия')
            task_priority = task.get('priority', 1)
            task_color = task.get('color', '#fff9c4')
            
            if not start_date_str and not end_date_str:
                continue
            
            if start_date_str and end_date_str:
                task_start = QDate.fromString(start_date_str, "yyyy-MM-dd")
                task_end = QDate.fromString(end_date_str, "yyyy-MM-dd")
            elif start_date_str:
                task_start = QDate.fromString(start_date_str, "yyyy-MM-dd")
                task_end = task_start
            elif end_date_str:
                task_start = QDate.fromString(end_date_str, "yyyy-MM-dd")
                task_end = task_start
            else:
                continue
            
            range_start = task_start if task_start >= first_day else first_day
            range_end = task_end if task_end <= last_day else last_day
            
            if range_start > last_day or range_end < first_day:
                continue
            
            current = range_start
            while current <= range_end:
                date_str = current.toString("yyyy-MM-dd")
                
                if date_str not in date_tasks:
                    date_tasks[date_str] = []
                
                date_tasks[date_str].append({
                    'title': task_title,
                    'priority': task_priority,
                    'color': task_color,
                    'task': task
                })
                
                current = current.addDays(1)
        
        start_weekday = first_day.dayOfWeek() - 1
        
        days_in_month = self.current_date.daysInMonth()
        weekday_names = ["ПН", "ВТ", "СР", "ЧТ", "ПТ", "СБ", "ВС"]
        
        day = 1
        for row in range(6):
            for col in range(7):
                cell = self.day_cells[row][col]
                self.clear_cell(cell)
                
                if row == 0 and col < start_weekday:
                    cell['header_label'].setText("")
                    cell['frame'].setEnabled(False)
                    cell['frame'].setStyleSheet("""
                        QFrame {
                            background-color: #2D2D2D;
                            border: 1px solid #444;
                        }
                    """)
                elif day <= days_in_month:
                    current_day_date = QDate(self.current_date.year(), self.current_date.month(), day)
                    cell['date'] = current_day_date
                    
                    weekday_idx = current_day_date.dayOfWeek() - 1
                    weekday_short = weekday_names[weekday_idx]
                    header_text = f"{day} {weekday_short}"
                    cell['header_label'].setText(header_text)
                    cell['frame'].setEnabled(True)
                    
                    if current_day_date == QDate.currentDate():
                        cell['frame'].setStyleSheet("""
                            QFrame {
                                background-color: #4D4D4D;
                                border: 2px solid #E65100;
                            }
                        """)
                    else:
                        cell['frame'].setStyleSheet("""
                            QFrame {
                                background-color: #3D3D3D;
                                border: 1px solid #555;
                            }
                            QFrame:hover {
                                background-color: #4D4D4D;
                                border: 1px solid #E65100;
                            }
                        """)
                    date_str = current_day_date.toString("yyyy-MM-dd")
                    tasks = date_tasks.get(date_str, [])
                    
                    if len(tasks) > 0:
                        tasks.sort(key=lambda x: -x['priority'])
                        
                        for task_info in tasks:
                            task_panel = self.create_task_panel(task_info)
                            cell['tasks_layout'].addWidget(task_panel)
                    else:
                        empty_label = QLabel("—")
                        empty_label.setStyleSheet("color: #666; font-size: 18px; background-color: transparent; border: none;")
                        empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
                        cell['tasks_layout'].addWidget(empty_label)
                    day += 1
                else:
                    cell['header_label'].setText("")
                    cell['frame'].setEnabled(False)
                    cell['frame'].setStyleSheet("""
                        QFrame {
                            background-color: #2D2D2D;
                            border: 1px solid #444;
                        }
                    """)
        self.adjust_row_heights()
    
    def clear_cell(self, cell):
        while cell['tasks_layout'].count():
            item = cell['tasks_layout'].takeAt(0)
            if item.widget():
                item.widget().deleteLater()
    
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
                if hasattr(self.parent(), 'day_view'):
                    self.parent().day_view.load_tasks()