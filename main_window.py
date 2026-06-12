from PyQt6.QtWidgets import (
    QMainWindow, QWidget, QVBoxLayout, QHBoxLayout,
    QPushButton, QLabel, QMessageBox, QDialog,
    QStackedWidget, QProgressBar
)
from PyQt6.QtCore import Qt, QTimer, QDate
from PyQt6.QtGui import QAction

from database import Database
from task_dialog import TaskDialog
from weather_widget import WeatherWidget
from priority_task_list import PriorityWeekColumn
from calendar_month_view import CalendarMonthView
from week_task_list import WeekTaskList
from day_schedule_view import DayScheduleView


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.db = Database()
        self.current_date = QDate.currentDate()
        self.view_mode = 'week'
        self.setup_ui()
        self.load_all_week_tasks()
                
        self.timer = QTimer()
        self.timer.timeout.connect(self.auto_check_tasks)
        self.timer.start(30000)
        self.auto_check_tasks()
    
    def auto_check_tasks(self):
        updated_count, messages = self.db.check_and_update_tasks()
        if updated_count > 0:
            self.update_progress()
            self.load_all_week_tasks()
            if self.view_mode == 'month' and hasattr(self, 'calendar_view'):
                self.calendar_view.load_tasks()
            if self.view_mode == 'day' and hasattr(self, 'day_view'):
                self.day_view.load_tasks()
            if hasattr(self, 'priority_week_column'):
                self.priority_week_column.load_tasks()
            self.statusBar().showMessage(f"Обновлено {updated_count} задач", 3000)
    
    def calculate_week_progress(self) -> tuple:
        """Рассчитывает прогресс выполнения задач за текущую неделю"""
        start_of_week = self.get_start_of_week()
        end_of_week = start_of_week.addDays(6)
        
        all_tasks = self.db.get_tasks()
        
        total_tasks = 0
        completed_tasks = 0
        
        for task in all_tasks:
            start_date_str = task.get('start_date')
            end_date_str = task.get('end_date')
            
            in_week = False
            
            if start_date_str and end_date_str:
                task_start = QDate.fromString(start_date_str, "yyyy-MM-dd")
                task_end = QDate.fromString(end_date_str, "yyyy-MM-dd")
                in_week = (task_start <= end_of_week and task_end >= start_of_week)
            elif start_date_str:
                task_start = QDate.fromString(start_date_str, "yyyy-MM-dd")
                in_week = (task_start <= end_of_week)
            elif end_date_str:
                task_end = QDate.fromString(end_date_str, "yyyy-MM-dd")
                in_week = (task_end >= start_of_week)
            else:
                in_week = True
            
            if in_week:
                total_tasks += 1
                if task.get('status') == 'done':
                    completed_tasks += 1
        
        if total_tasks == 0:
            return 0, 0
        
        return completed_tasks, total_tasks
    
    def calculate_day_progress(self) -> tuple:
        """Рассчитывает прогресс выполнения задач за текущий день"""
        date_str = self.current_date.toString("yyyy-MM-dd")
        
        all_tasks = self.db.get_tasks()
        
        total_tasks = 0
        completed_tasks = 0
        
        for task in all_tasks:
            start_date_str = task.get('start_date')
            end_date_str = task.get('end_date')
            
            in_day = False
            
            if start_date_str and end_date_str:
                in_day = (start_date_str <= date_str <= end_date_str)
            elif start_date_str:
                in_day = (date_str >= start_date_str)
            elif end_date_str:
                in_day = (date_str <= end_date_str)
            else:
                in_day = True
            
            if in_day:
                total_tasks += 1
                if task.get('status') == 'done':
                    completed_tasks += 1
        
        if total_tasks == 0:
            return 0, 0
        
        return completed_tasks, total_tasks
    
    def calculate_month_progress(self) -> tuple:
        """Рассчитывает прогресс выполнения задач за текущий месяц"""
        first_day = QDate(self.current_date.year(), self.current_date.month(), 1)
        last_day = QDate(self.current_date.year(), self.current_date.month(), 
                        self.current_date.daysInMonth())
        
        all_tasks = self.db.get_tasks()
        
        total_tasks = 0
        completed_tasks = 0
        
        for task in all_tasks:
            start_date_str = task.get('start_date')
            end_date_str = task.get('end_date')
            
            in_month = False
            
            if start_date_str and end_date_str:
                task_start = QDate.fromString(start_date_str, "yyyy-MM-dd")
                task_end = QDate.fromString(end_date_str, "yyyy-MM-dd")
                in_month = (task_start <= last_day and task_end >= first_day)
            elif start_date_str:
                task_start = QDate.fromString(start_date_str, "yyyy-MM-dd")
                in_month = (task_start <= last_day)
            elif end_date_str:
                task_end = QDate.fromString(end_date_str, "yyyy-MM-dd")
                in_month = (task_end >= first_day)
            else:
                in_month = True
            
            if in_month:
                total_tasks += 1
                if task.get('status') == 'done':
                    completed_tasks += 1
        
        if total_tasks == 0:
            return 0, 0
        
        return completed_tasks, total_tasks
    
    def update_progress(self):
        """Обновляет прогресс-бар в зависимости от текущей вкладки"""
        if self.view_mode == 'week':
            completed, total = self.calculate_week_progress()
            period_text = "Неделя"
        elif self.view_mode == 'day':
            completed, total = self.calculate_day_progress()
            period_text = "День"
        else:  # month
            completed, total = self.calculate_month_progress()
            period_text = "Месяц"
        
        if total == 0:
            self.progress_bar.setValue(0)
            self.progress_bar.setFormat(f"{period_text}: 0/0 (0%)")
        else:
            percent = int((completed / total) * 100)
            self.progress_bar.setValue(percent)
            self.progress_bar.setFormat(f"{period_text}: {completed}/{total} ({percent}%)")
    
    def show_day_view(self):
        self.view_mode = 'day'
        self.day_btn.setStyleSheet("""
            QPushButton {
                background-color: #8B0000;
                color: white;
                border: none;
                padding: 8px 16px;
                font-weight: bold;
                border-radius: 5px;
            }
        """)
        self.week_btn.setStyleSheet("""
            QPushButton {
                background-color: #E65100;
                color: white;
                border: none;
                padding: 8px 16px;
                font-weight: bold;
                border-radius: 5px;
            }
        """)
        self.month_btn.setStyleSheet("""
            QPushButton {
                background-color: #E65100;
                color: white;
                border: none;
                padding: 8px 16px;
                font-weight: bold;
                border-radius: 5px;
            }
        """)
        self.stacked_widget.setCurrentIndex(2)
        self.day_view.load_tasks()
        self.update_period_label()
        self.update_progress()
        self.statusBar().showMessage("Дневной просмотр", 2000)
    
    def show_week_view(self):
        self.view_mode = 'week'
        self.day_btn.setStyleSheet("""
            QPushButton {
                background-color: #E65100;
                color: white;
                border: none;
                padding: 8px 16px;
                font-weight: bold;
                border-radius: 5px;
            }
        """)
        self.week_btn.setStyleSheet("""
            QPushButton {
                background-color: #8B0000;
                color: white;
                border: none;
                padding: 8px 16px;
                font-weight: bold;
                border-radius: 5px;
            }
        """)
        self.month_btn.setStyleSheet("""
            QPushButton {
                background-color: #E65100;
                color: white;
                border: none;
                padding: 8px 16px;
                font-weight: bold;
                border-radius: 5px;
            }
        """)
        self.stacked_widget.setCurrentIndex(0)
        self.load_all_week_tasks()
        self.update_period_label()
        self.update_progress()
        self.statusBar().showMessage("Недельный просмотр", 2000)
    
    def show_month_view(self):
        self.view_mode = 'month'
        self.day_btn.setStyleSheet("""
            QPushButton {
                background-color: #E65100;
                color: white;
                border: none;
                padding: 8px 16px;
                font-weight: bold;
                border-radius: 5px;
            }
        """)
        self.week_btn.setStyleSheet("""
            QPushButton {
                background-color: #E65100;
                color: white;
                border: none;
                padding: 8px 16px;
                font-weight: bold;
                border-radius: 5px;
            }
        """)
        self.month_btn.setStyleSheet("""
            QPushButton {
                background-color: #8B0000;
                color: white;
                border: none;
                padding: 8px 16px;
                font-weight: bold;
                border-radius: 5px;
            }
        """)
        self.stacked_widget.setCurrentIndex(1)
        self.calendar_view.load_tasks()
        self.update_period_label()
        self.update_progress()
        self.statusBar().showMessage("Месячный просмотр", 2000)
    
    def setup_ui(self):
        self.setWindowTitle("Task Flow - Органайзер задач")
        self.setMinimumSize(1300, 800)
        self.setStyleSheet("""
            QMainWindow {
                background-color: #2D2D2D;
            }
            QStatusBar {
                background-color: #3D3D3D;
                color: #E0E0E0;
            }
            QLabel {
                color: #E0E0E0;
            }
            QScrollArea {
                background-color: #3D3D3D;
                border: none;
            }
            QScrollBar:vertical {
                background-color: #3D3D3D;
                width: 10px;
            }
            QScrollBar::handle:vertical {
                background-color: #E65100;
                border-radius: 5px;
            }
            QScrollBar::handle:vertical:hover {
                background-color: #BF360C;
            }
            QProgressBar {
                background-color: #3D3D3D;
                border: 1px solid #555;
                border-radius: 5px;
                text-align: center;
                color: #E0E0E0;
                font-weight: bold;
                font-size: 12px;
            }
            QProgressBar::chunk {
                background-color: #E65100;
                border-radius: 5px;
            }
        """)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        main_h_layout = QHBoxLayout()
        main_h_layout.setContentsMargins(10, 10, 10, 10)
        main_h_layout.setSpacing(15)
        central_widget.setLayout(main_h_layout)
        
        right_panel = QWidget()
        right_panel.setStyleSheet("background-color: #2D2D2D;")
        right_layout = QVBoxLayout()
        right_layout.setContentsMargins(0, 0, 0, 0)
        right_layout.setSpacing(10)
        
        top_panel = QHBoxLayout()
        top_panel.setSpacing(15)
        
        title_label = QLabel("Task Flow")
        title_label.setStyleSheet("font-size: 20px; font-weight: bold; color: #E65100;")
        top_panel.addWidget(title_label)
        
        self.progress_bar = QProgressBar()
        self.progress_bar.setFixedHeight(36)  
        self.progress_bar.setMinimumWidth(300)
        self.progress_bar.setValue(0)
        self.progress_bar.setFormat("Неделя: 0/0 (0%)")
        top_panel.addWidget(self.progress_bar, 1)  
        
        quick_insert_btn = QPushButton("Быстрая вставка")
        quick_insert_btn.setFixedHeight(36)
        quick_insert_btn.setStyleSheet("""
            QPushButton {
                background-color: #2196F3;
                color: white;
                border: none;
                padding: 10px 24px;
                font-weight: bold;
                font-size: 14px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #1976D2;
            }
        """)
        quick_insert_btn.clicked.connect(self.quick_insert_task)
        top_panel.addWidget(quick_insert_btn)
        
        repeat_task_btn = QPushButton("Постоянные")
        repeat_task_btn.setFixedHeight(36)
        repeat_task_btn.setStyleSheet("""
            QPushButton {
                background-color: #9C27B0;
                color: white;
                border: none;
                padding: 10px 24px;
                font-weight: bold;
                font-size: 14px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #7B1FA2;
            }
        """)
        repeat_task_btn.clicked.connect(self.add_repeat_tasks)
        top_panel.addWidget(repeat_task_btn)
        
        add_task_btn = QPushButton("+ Добавить задачу")
        add_task_btn.setFixedHeight(36)
        add_task_btn.setStyleSheet("""
            QPushButton {
                background-color: #4CAF50;
                color: white;
                border: none;
                padding: 10px 24px;
                font-weight: bold;
                font-size: 14px;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #45A049;
            }
        """)
        add_task_btn.clicked.connect(self.add_new_task)
        top_panel.addWidget(add_task_btn)
        
        top_panel.addSpacing(20)
        
        self.prev_btn = QPushButton("<")
        self.prev_btn.setFixedHeight(36)
        self.prev_btn.setFixedWidth(40)
        self.prev_btn.setStyleSheet("""
            QPushButton {
                background-color: #2D2D2D;
                color: white;
                border: 1px solid #E65100;
                padding: 8px 16px;
                font-weight: bold;
                border-radius: 5px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #E65100;
                color: white;
                border: 1px solid #E65100;
            }
        """)
        self.prev_btn.clicked.connect(self.prev_period)
        top_panel.addWidget(self.prev_btn)
        
        self.period_label = QLabel()
        self.period_label.setStyleSheet("font-size: 16px; font-weight: bold; color: #E65100; min-width: 200px;")
        self.period_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        top_panel.addWidget(self.period_label)
        
        self.next_btn = QPushButton(">")
        self.next_btn.setFixedHeight(36)
        self.next_btn.setFixedWidth(40)
        self.next_btn.setStyleSheet("""
            QPushButton {
                background-color: #2D2D2D;
                color: white;
                border: 1px solid #E65100;
                padding: 8px 16px;
                font-weight: bold;
                border-radius: 5px;
                font-size: 14px;
            }
            QPushButton:hover {
                background-color: #E65100;
                color: white;
                border: 1px solid #E65100;
            }
        """)
        self.next_btn.clicked.connect(self.next_period)
        top_panel.addWidget(self.next_btn)
        
        top_panel.addSpacing(10)
        
        today_btn = QPushButton("Сегодня")
        today_btn.setFixedHeight(36)
        today_btn.setStyleSheet("""
            QPushButton {
                background-color: #E65100;
                color: white;
                border: none;
                padding: 8px 16px;
                font-weight: bold;
                border-radius: 5px;
            }
            QPushButton:hover {
                background-color: #BF360C;
            }
        """)
        today_btn.clicked.connect(self.go_to_today)
        top_panel.addWidget(today_btn)
        
        top_panel.addSpacing(20)
        
        self.day_btn = QPushButton("День")
        self.day_btn.setFixedHeight(36)
        self.day_btn.setStyleSheet("""
            QPushButton {
                background-color: #E65100;
                color: white;
                border: none;
                padding: 8px 16px;
                font-weight: bold;
                border-radius: 5px;
            }
        """)
        self.day_btn.clicked.connect(self.show_day_view)
        top_panel.addWidget(self.day_btn)
        
        self.week_btn = QPushButton("Неделя")
        self.week_btn.setFixedHeight(36)
        self.week_btn.setStyleSheet("""
            QPushButton {
                background-color: #E65100;
                color: white;
                border: none;
                padding: 8px 16px;
                font-weight: bold;
                border-radius: 5px;
            }
        """)
        self.week_btn.clicked.connect(self.show_week_view)
        top_panel.addWidget(self.week_btn)
        
        self.month_btn = QPushButton("Месяц")
        self.month_btn.setFixedHeight(36)
        self.month_btn.setStyleSheet("""
            QPushButton {
                background-color: #E65100;
                color: white;
                border: none;
                padding: 8px 16px;
                font-weight: bold;
                border-radius: 5px;
            }
        """)
        self.month_btn.clicked.connect(self.show_month_view)
        top_panel.addWidget(self.month_btn)
        
        self.weather_widget = WeatherWidget()
        top_panel.addWidget(self.weather_widget)
        
        right_layout.addLayout(top_panel)

        self.stacked_widget = QStackedWidget()
        
        week_widget = QWidget()
        week_widget.setStyleSheet("background-color: #2D2D2D;")
        week_layout = QHBoxLayout()
        week_layout.setSpacing(0)
        week_layout.setContentsMargins(0, 0, 0, 0)
        
        self.priority_week_column = PriorityWeekColumn(self.db, self)
        week_layout.addWidget(self.priority_week_column, 1)
        
        weekdays = [
            ("ПН", "Понедельник", 0),
            ("ВТ", "Вторник", 1),
            ("СР", "Среда", 2),
            ("ЧТ", "Четверг", 3),
            ("ПТ", "Пятница", 4),
            ("СБ", "Суббота", 5),
            ("ВС", "Воскресенье", 6)
        ]
        
        self.week_columns = []
        
        for short_name, full_name, day_index in weekdays:
            day_widget = WeekTaskList(full_name, short_name, day_index, self.db, self)
            week_layout.addWidget(day_widget, 1)
            self.week_columns.append(day_widget)
        
        week_widget.setLayout(week_layout)
        self.stacked_widget.addWidget(week_widget)
        
        self.calendar_view = CalendarMonthView(self.db, self)
        self.stacked_widget.addWidget(self.calendar_view)
        
        self.day_view = DayScheduleView(self.db, self)
        self.stacked_widget.addWidget(self.day_view)
        
        right_layout.addWidget(self.stacked_widget)
        
        right_panel.setLayout(right_layout)
        main_h_layout.addWidget(right_panel, 1)
        
        self.week_btn.setStyleSheet("""
            QPushButton {
                background-color: #8B0000;
                color: white;
                border: none;
                padding: 8px 16px;
                font-weight: bold;
                border-radius: 5px;
            }
        """)
        self.update_period_label()
        self.update_progress()
    
    def update_period_label(self):
        if self.view_mode == 'week':
            start_of_week = self.get_start_of_week()
            end_of_week = start_of_week.addDays(6)
            self.period_label.setText(f"{start_of_week.toString('dd.MM')} — {end_of_week.toString('dd.MM.yyyy')}")
        elif self.view_mode == 'day':
            self.period_label.setText(self.current_date.toString("dd.MM.yyyy"))
        elif self.view_mode == 'month':
            self.period_label.setText(self.current_date.toString("MMMM yyyy").capitalize())
    
    def get_start_of_week(self):
        weekday = self.current_date.dayOfWeek()
        days_to_monday = weekday - 1 if weekday != 7 else 6
        return self.current_date.addDays(-days_to_monday)
    
    def prev_period(self):
        if self.view_mode == 'week':
            self.current_date = self.current_date.addDays(-7)
            self.update_period_label()
            self.load_all_week_tasks()
        elif self.view_mode == 'month':
            self.calendar_view.prev_month()
            self.update_period_label()
        elif self.view_mode == 'day':
            self.day_view.prev_day()
            self.current_date = self.day_view.current_date
            self.update_period_label()
        self.update_progress()
    
    def next_period(self):
        if self.view_mode == 'week':
            self.current_date = self.current_date.addDays(7)
            self.update_period_label()
            self.load_all_week_tasks()
        elif self.view_mode == 'month':
            self.calendar_view.next_month()
            self.update_period_label()
        elif self.view_mode == 'day':
            self.day_view.next_day()
            self.current_date = self.day_view.current_date
            self.update_period_label()
        self.update_progress()
    
    def go_to_today(self):
        self.current_date = QDate.currentDate()
        if self.view_mode == 'week':
            self.update_period_label()
            self.load_all_week_tasks()
        elif self.view_mode == 'month':
            self.calendar_view.go_to_today()
            self.update_period_label()
        elif self.view_mode == 'day':
            self.day_view.go_to_today()
            self.current_date = self.day_view.current_date
            self.update_period_label()
        self.update_progress()
    
    def load_all_week_tasks(self):
        start_of_week = self.get_start_of_week()
        for i, column in enumerate(self.week_columns):
            day_date = start_of_week.addDays(i)
            column.set_date(day_date)
            column.load_tasks()
        
        if hasattr(self, 'priority_week_column'):
            self.priority_week_column.set_week_start(start_of_week)
            self.priority_week_column.load_tasks()
    
    def add_new_task(self):
        dialog = TaskDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            task_data = dialog.get_task_data()
            if 'status' in task_data:
                del task_data['status']
            self.db.add_task(**task_data)
            self.update_progress()
            self.load_all_week_tasks()
            if self.view_mode == 'month' and hasattr(self, 'calendar_view'):
                self.calendar_view.load_tasks()
            if self.view_mode == 'day' and hasattr(self, 'day_view'):
                self.day_view.load_tasks()
            if hasattr(self, 'priority_week_column'):
                self.priority_week_column.load_tasks()
    
    def add_repeat_tasks(self):
        from repeat_task_dialog import RepeatTaskDialog
        dialog = RepeatTaskDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            tasks = dialog.get_tasks()
            for task_data in tasks:
                self.db.add_task(**task_data)
            
            self.update_progress()
            self.load_all_week_tasks()
            if self.view_mode == 'month' and hasattr(self, 'calendar_view'):
                self.calendar_view.load_tasks()
            if self.view_mode == 'day' and hasattr(self, 'day_view'):
                self.day_view.load_tasks()
            if hasattr(self, 'priority_week_column'):
                self.priority_week_column.load_tasks()
            
            self.statusBar().showMessage(f"Создано {len(tasks)} повторяющихся задач", 3000)
    
    def quick_insert_task(self):
        from quick_insert_dialog import QuickInsertDialog
        dialog = QuickInsertDialog(self)
        if dialog.exec() == QDialog.DialogCode.Accepted:
            self.update_progress()
            self.load_all_week_tasks()
            if self.view_mode == 'month' and hasattr(self, 'calendar_view'):
                self.calendar_view.load_tasks()
            if self.view_mode == 'day' and hasattr(self, 'day_view'):
                self.day_view.load_tasks()
            if hasattr(self, 'priority_week_column'):
                self.priority_week_column.load_tasks()