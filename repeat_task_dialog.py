from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout,
    QLineEdit, QTextEdit, QPushButton, QComboBox,
    QDateEdit, QMessageBox, QLabel, QSpinBox, QTimeEdit,
    QTabWidget, QWidget, QCheckBox, QGroupBox
)
from PyQt6.QtCore import QDate, QTime, Qt
from datetime import datetime, timedelta
from typing import List, Dict


class RepeatTaskDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
    
    def setup_ui(self):
        self.setWindowTitle("Создание повторяющихся задач")
        self.setMinimumSize(700, 800)
        
        self.setStyleSheet("""
            QDialog {
                background-color: #2D2D2D;
            }
            QLabel {
                color: #E0E0E0;
                background-color: transparent;
            }
            QLineEdit, QTextEdit, QComboBox, QDateEdit, QTimeEdit, QSpinBox {
                background-color: #3D3D3D;
                color: #E0E0E0;
                border: 1px solid #555;
                border-radius: 5px;
                padding: 5px;
            }
            QLineEdit:focus, QTextEdit:focus, QComboBox:focus, QDateEdit:focus, QTimeEdit:focus, QSpinBox:focus {
                border: 1px solid #E65100;
            }
            QTextEdit {
                background-color: #3D3D3D;
                color: #E0E0E0;
            }
            QComboBox::drop-down {
                border: none;
            }
            QComboBox::down-arrow {
                image: none;
                border: none;
            }
            QComboBox QAbstractItemView {
                background-color: #3D3D3D;
                color: #E0E0E0;
                selection-background-color: #E65100;
                border: 1px solid #555;
            }
            QGroupBox {
                color: #E65100;
                font-weight: bold;
                border: 1px solid #555;
                border-radius: 5px;
                margin-top: 10px;
            }
            QGroupBox::title {
                subcontrol-origin: margin;
                left: 10px;
                padding: 0 5px 0 5px;
            }
            QCheckBox {
                color: #E0E0E0;
                spacing: 8px;
            }
            QCheckBox::indicator {
                width: 18px;
                height: 18px;
                border-radius: 3px;
                border: 1px solid #555;
                background-color: #3D3D3D;
            }
            QCheckBox::indicator:checked {
                background-color: #E65100;
                border: 1px solid #E65100;
            }
            QCheckBox::indicator:hover {
                border: 1px solid #E65100;
            }
            QTabWidget::pane {
                background-color: #2D2D2D;
                border: 1px solid #555;
                border-radius: 5px;
            }
            QTabBar::tab {
                background-color: #3D3D3D;
                color: #E0E0E0;
                padding: 8px 16px;
                margin-right: 2px;
                border-top-left-radius: 5px;
                border-top-right-radius: 5px;
            }
            QTabBar::tab:selected {
                background-color: #E65100;
                color: white;
            }
            QTabBar::tab:hover {
                background-color: #BF360C;
                color: white;
            }
            QPushButton {
                background-color: #E65100;
                color: white;
                border: none;
                padding: 8px 20px;
                border-radius: 5px;
                font-weight: bold;
            }
            QPushButton:hover {
                background-color: #BF360C;
            }
            QPushButton#cancel_btn {
                background-color: #555;
                color: white;
            }
            QPushButton#cancel_btn:hover {
                background-color: #666;
            }
            QSpinBox::up-button, QSpinBox::down-button {
                background-color: #555;
                border: none;
                width: 16px;
            }
            QSpinBox::up-button:hover, QSpinBox::down-button:hover {
                background-color: #E65100;
            }
        """)
        
        layout = QVBoxLayout()
        self.setLayout(layout)
        
        self.tab_widget = QTabWidget()
        
        self.weekly_tab = QWidget()
        self.setup_weekly_tab()
        self.tab_widget.addTab(self.weekly_tab, "Еженедельно")
        
        self.monthly_tab = QWidget()
        self.setup_monthly_tab()
        self.tab_widget.addTab(self.monthly_tab, "Ежемесячно")
        
        layout.addWidget(self.tab_widget)
        
        buttons_layout = QHBoxLayout()
        
        self.create_btn = QPushButton("Создать задачи")
        self.create_btn.clicked.connect(self.on_create)
        
        self.cancel_btn = QPushButton("Отмена")
        self.cancel_btn.setObjectName("cancel_btn")
        self.cancel_btn.clicked.connect(self.reject)
        
        buttons_layout.addStretch()
        buttons_layout.addWidget(self.create_btn)
        buttons_layout.addWidget(self.cancel_btn)
        
        layout.addLayout(buttons_layout)
    
    def setup_weekly_tab(self):
        layout = QVBoxLayout()
        layout.setSpacing(15)
        
        form_layout = QFormLayout()
        form_layout.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        
        self.weekly_title_edit = QLineEdit()
        self.weekly_title_edit.setPlaceholderText("Введите название задачи")
        form_layout.addRow("Название:", self.weekly_title_edit)
        
        self.weekly_desc_edit = QTextEdit()
        self.weekly_desc_edit.setPlaceholderText("Описание задачи...")
        self.weekly_desc_edit.setMaximumHeight(80)
        form_layout.addRow("Описание:", self.weekly_desc_edit)
        
        self.weekly_duration = QSpinBox()
        self.weekly_duration.setRange(1, 24)
        self.weekly_duration.setValue(2)
        self.weekly_duration.setSuffix(" часов")
        form_layout.addRow("Длительность:", self.weekly_duration)
        
        layout.addLayout(form_layout)
        
        days_group = QGroupBox("Дни недели для повторения")
        days_layout = QHBoxLayout()
        days_layout.setSpacing(15)
        
        self.weekdays = {}
        weekdays_list = ["ПН", "ВТ", "СР", "ЧТ", "ПТ", "СБ", "ВС"]
        for i, day in enumerate(weekdays_list):
            cb = QCheckBox(day)
            self.weekdays[i] = cb
            days_layout.addWidget(cb)
        
        days_group.setLayout(days_layout)
        layout.addWidget(days_group)
        
        period_group = QGroupBox("Период создания задач")
        period_layout = QFormLayout()
        period_layout.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        
        self.weekly_start_date = QDateEdit()
        self.weekly_start_date.setCalendarPopup(True)
        self.weekly_start_date.setDate(QDate.currentDate())
        self.weekly_start_date.setDisplayFormat("dd.MM.yyyy")
        period_layout.addRow("Дата начала:", self.weekly_start_date)
        
        self.weekly_end_date = QDateEdit()
        self.weekly_end_date.setCalendarPopup(True)
        self.weekly_end_date.setDate(QDate.currentDate().addMonths(3))
        self.weekly_end_date.setDisplayFormat("dd.MM.yyyy")
        period_layout.addRow("Дата окончания:", self.weekly_end_date)
        
        self.weekly_start_time = QTimeEdit()
        self.weekly_start_time.setTime(QTime(10, 0))
        self.weekly_start_time.setDisplayFormat("HH:mm")
        period_layout.addRow("Время начала:", self.weekly_start_time)
        
        self.weekly_shift_step = QSpinBox()
        self.weekly_shift_step.setRange(1, 60)
        self.weekly_shift_step.setValue(15)
        self.weekly_shift_step.setSuffix(" минут")
        self.weekly_shift_step.setToolTip("Шаг смещения задачи при конфликте (например, 15 минут)")
        period_layout.addRow("Шаг смещения:", self.weekly_shift_step)
        
        self.weekly_max_shift = QSpinBox()
        self.weekly_max_shift.setRange(1, 48)
        self.weekly_max_shift.setValue(12)
        self.weekly_max_shift.setSuffix(" шагов")
        period_layout.addRow("Макс. шагов:", self.weekly_max_shift)
        
        period_group.setLayout(period_layout)
        layout.addWidget(period_group)
        
        layout.addStretch()
        self.weekly_tab.setLayout(layout)
    
    def setup_monthly_tab(self):
        layout = QVBoxLayout()
        layout.setSpacing(15)
        
        form_layout = QFormLayout()
        form_layout.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        
        self.monthly_title_edit = QLineEdit()
        self.monthly_title_edit.setPlaceholderText("Введите название задачи")
        form_layout.addRow("Название:", self.monthly_title_edit)
        
        self.monthly_desc_edit = QTextEdit()
        self.monthly_desc_edit.setPlaceholderText("Описание задачи...")
        self.monthly_desc_edit.setMaximumHeight(80)
        form_layout.addRow("Описание:", self.monthly_desc_edit)
        
        self.monthly_duration = QSpinBox()
        self.monthly_duration.setRange(1, 24)
        self.monthly_duration.setValue(2)
        self.monthly_duration.setSuffix(" часов")
        form_layout.addRow("Длительность:", self.monthly_duration)
        
        layout.addLayout(form_layout)
        
        day_group = QGroupBox("День месяца")
        day_layout = QHBoxLayout()
        day_layout.setSpacing(10)
        
        day_layout.addWidget(QLabel("Каждого"))
        self.monthly_day = QSpinBox()
        self.monthly_day.setRange(1, 28)
        self.monthly_day.setValue(1)
        self.monthly_day.setMinimumWidth(60)
        day_layout.addWidget(self.monthly_day)
        day_layout.addWidget(QLabel("числа месяца"))
        day_layout.addStretch()
        
        day_group.setLayout(day_layout)
        layout.addWidget(day_group)
        
        period_group = QGroupBox("Период создания задач")
        period_layout = QFormLayout()
        period_layout.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        
        self.monthly_start_date = QDateEdit()
        self.monthly_start_date.setCalendarPopup(True)
        self.monthly_start_date.setDate(QDate.currentDate())
        self.monthly_start_date.setDisplayFormat("dd.MM.yyyy")
        period_layout.addRow("Дата начала:", self.monthly_start_date)
        
        self.monthly_end_date = QDateEdit()
        self.monthly_end_date.setCalendarPopup(True)
        self.monthly_end_date.setDate(QDate.currentDate().addMonths(12))
        self.monthly_end_date.setDisplayFormat("dd.MM.yyyy")
        period_layout.addRow("Дата окончания:", self.monthly_end_date)
        
        self.monthly_start_time = QTimeEdit()
        self.monthly_start_time.setTime(QTime(10, 0))
        self.monthly_start_time.setDisplayFormat("HH:mm")
        period_layout.addRow("Время начала:", self.monthly_start_time)
        
        self.monthly_shift_step = QSpinBox()
        self.monthly_shift_step.setRange(1, 60)
        self.monthly_shift_step.setValue(15)
        self.monthly_shift_step.setSuffix(" минут")
        self.monthly_shift_step.setToolTip("Шаг смещения задачи при конфликте (например, 15 минут)")
        period_layout.addRow("Шаг смещения:", self.monthly_shift_step)
        
        self.monthly_max_shift = QSpinBox()
        self.monthly_max_shift.setRange(1, 48)
        self.monthly_max_shift.setValue(12)
        self.monthly_max_shift.setSuffix(" шагов")
        period_layout.addRow("Макс. шагов:", self.monthly_max_shift)
        
        period_group.setLayout(period_layout)
        layout.addWidget(period_group)
        
        layout.addStretch()
        self.monthly_tab.setLayout(layout)
    
    def check_task_conflict(self, db, start_datetime, end_datetime, exclude_task_id=None) -> bool:
        """
        Проверяет пересечение задачи с другими активными задачами
        Конфликтуем ТОЛЬКО с ВСТРЕЧАМИ и ДРУГИМИ ПОВТОРКАМИ
        Обычные задачи НЕ вызывают конфликт
        """
        date_str = start_datetime.strftime("%Y-%m-%d")
        start_time_str = start_datetime.strftime("%H:%M")
        end_time_str = end_datetime.strftime("%H:%M")
        
        tasks = db.get_active_tasks()
        
        for task in tasks:
            if exclude_task_id and task.get('id') == exclude_task_id:
                continue
            
            task_meeting = task.get('meeting', 0) == 1
            
            if not task_meeting:
                continue
            
            task_start_date = task.get('start_date')
            task_end_date = task.get('end_date')
            task_start_time = task.get('start_time', '00:00')
            task_end_time = task.get('end_time', '23:59')
            
            if task_start_date <= date_str <= task_end_date:
                if not (end_time_str <= task_start_time or start_time_str >= task_end_time):
                    return True 
        return False
    
    def find_free_slot(self, db, start_datetime, duration_hours, max_shifts, shift_minutes, original_date):
        """Поиск свободного временного слота для задачи"""
        for shift in range(max_shifts + 1):
            if shift == 0:
                current_start = start_datetime
            else:
                current_start = start_datetime + timedelta(minutes=shift * shift_minutes)
            
            if current_start.date() != original_date:
                if shift >= max_shifts:
                    break
                continue
            
            current_end = current_start + timedelta(hours=duration_hours)
            
            if current_end.date() != original_date and current_end.hour > 0:
                if shift >= max_shifts:
                    break
                continue
            
            if not self.check_task_conflict(db, current_start, current_end):
                return current_start, current_end, shift
        
        return None, None, max_shifts + 1
    
    def generate_weekly_tasks(self, db) -> List[Dict]:
        """Генерирует еженедельные задачи с автоматическим смещением при конфликте"""
        tasks = []
        
        title = self.weekly_title_edit.text().strip()
        if not title:
            QMessageBox.warning(self, "Ошибка", "Введите название задачи!")
            return []
        
        description = self.weekly_desc_edit.toPlainText()
        duration_hours = self.weekly_duration.value()
        start_date = self.weekly_start_date.date().toPyDate()
        end_date = self.weekly_end_date.date().toPyDate()
        start_time = self.weekly_start_time.time().toPyTime()
        shift_minutes = self.weekly_shift_step.value()
        max_shifts = self.weekly_max_shift.value()
        
        selected_days = [day for day, cb in self.weekdays.items() if cb.isChecked()]
        if not selected_days:
            QMessageBox.warning(self, "Ошибка", "Выберите хотя бы один день недели!")
            return []
        
        series_id = db.generate_series_id()
        series_color = db.get_random_color()
        
        current_date = start_date
        created_count = 0
        conflicts = 0
        shifts = []
        
        while current_date <= end_date:
            weekday = current_date.weekday()
            
            if weekday in selected_days:
                original_start = datetime.combine(current_date, start_time)
                
                final_start, final_end, shift_count = self.find_free_slot(
                    db, original_start, duration_hours, max_shifts, shift_minutes, current_date
                )
                
                if final_start and final_end:
                    if shift_count > 0:
                        shifts.append(shift_count)
                    
                    shift_info = ""
                    if shift_count > 0:
                        shift_minutes_total = shift_count * shift_minutes
                        shift_hours = shift_minutes_total // 60
                        shift_mins = shift_minutes_total % 60
                        if shift_hours > 0:
                            shift_info = f" [сдвиг +{shift_hours}ч {shift_mins}мин, начало в {final_start.strftime('%H:%M')}]"
                        else:
                            shift_info = f" [сдвиг +{shift_mins}мин, начало в {final_start.strftime('%H:%M')}]"
                    
                    tasks.append({
                        'title': f"{title} ({current_date.strftime('%d.%m')}){shift_info}",
                        'description': description,
                        'start_date': final_start.strftime("%Y-%m-%d"),
                        'start_time': final_start.strftime("%H:%M"),
                        'end_date': final_end.strftime("%Y-%m-%d"),
                        'end_time': final_end.strftime("%H:%M"),
                        'priority': 1,
                        'auto_complete': False,
                        'meeting': False,
                        'color': series_color,
                        'series_id': series_id
                    })
                    created_count += 1
                else:
                    conflicts += 1
            
            current_date += timedelta(days=1)
        
        msg = f"✅ Создано задач: {created_count}\n"
        if conflicts > 0:
            msg += f"⚠️ Пропущено (не найдено свободное время из-за встреч): {conflicts}\n"
        if shifts:
            avg_shift = sum(shifts) / len(shifts)
            avg_minutes = avg_shift * shift_minutes
            avg_hours = int(avg_minutes // 60)
            avg_mins = int(avg_minutes % 60)
            msg += f"📊 Среднее смещение: {avg_hours}ч {avg_mins}мин ({avg_shift:.1f} шагов)"
        
        if created_count > 0:
            QMessageBox.information(self, "Результат", msg)
        else:
            QMessageBox.warning(self, "Результат", "Не удалось создать ни одной задачи!")
        
        return tasks
    
    def generate_monthly_tasks(self, db) -> List[Dict]:
        """Генерирует ежемесячные задачи с автоматическим смещением при конфликте"""
        tasks = []
        
        title = self.monthly_title_edit.text().strip()
        if not title:
            QMessageBox.warning(self, "Ошибка", "Введите название задачи!")
            return []
        
        description = self.monthly_desc_edit.toPlainText()
        duration_hours = self.monthly_duration.value()
        start_date = self.monthly_start_date.date().toPyDate()
        end_date = self.monthly_end_date.date().toPyDate()
        start_time = self.monthly_start_time.time().toPyTime()
        shift_minutes = self.monthly_shift_step.value()
        day_of_month = self.monthly_day.value()
        max_shifts = self.monthly_max_shift.value()
        
        series_id = db.generate_series_id()
        series_color = db.get_random_color()
        
        current_date = start_date
        created_count = 0
        conflicts = 0
        shifts = []
        
        while current_date <= end_date:
            try:
                target_date = current_date.replace(day=day_of_month)
            except ValueError:
                current_date = (current_date.replace(day=1) + timedelta(days=32)).replace(day=1)
                continue
            
            if target_date < current_date:
                current_date = (current_date.replace(day=1) + timedelta(days=32)).replace(day=1)
                continue
            
            if target_date > end_date:
                break
            
            original_start = datetime.combine(target_date, start_time)
            
            final_start, final_end, shift_count = self.find_free_slot(
                db, original_start, duration_hours, max_shifts, shift_minutes, target_date
            )
            
            if final_start and final_end:
                if shift_count > 0:
                    shifts.append(shift_count)
                
                shift_info = ""
                if shift_count > 0:
                    shift_minutes_total = shift_count * shift_minutes
                    shift_hours = shift_minutes_total // 60
                    shift_mins = shift_minutes_total % 60
                    if shift_hours > 0:
                        shift_info = f" [сдвиг +{shift_hours}ч {shift_mins}мин, начало в {final_start.strftime('%H:%M')}]"
                    else:
                        shift_info = f" [сдвиг +{shift_mins}мин, начало в {final_start.strftime('%H:%M')}]"
                
                tasks.append({
                    'title': f"{title} ({target_date.strftime('%d.%m.%Y')}){shift_info}",
                    'description': description,
                    'start_date': final_start.strftime("%Y-%m-%d"),
                    'start_time': final_start.strftime("%H:%M"),
                    'end_date': final_end.strftime("%Y-%m-%d"),
                    'end_time': final_end.strftime("%H:%M"),
                    'priority': 1,
                    'auto_complete': False,
                    'meeting': False,
                    'color': series_color,
                    'series_id': series_id
                })
                created_count += 1
            else:
                conflicts += 1
            
            current_date = (current_date.replace(day=1) + timedelta(days=32)).replace(day=1)
        
        msg = f"✅ Создано задач: {created_count}\n"
        if conflicts > 0:
            msg += f"⚠️ Пропущено (не найдено свободное время из-за встреч): {conflicts}\n"
        if shifts:
            avg_shift = sum(shifts) / len(shifts)
            avg_minutes = avg_shift * shift_minutes
            avg_hours = int(avg_minutes // 60)
            avg_mins = int(avg_minutes % 60)
            msg += f"📊 Среднее смещение: {avg_hours}ч {avg_mins}мин ({avg_shift:.1f} шагов)"
        
        if created_count > 0:
            QMessageBox.information(self, "Результат", msg)
        else:
            QMessageBox.warning(self, "Результат", "Не удалось создать ни одной задачи!")
        
        return tasks
    
    def on_create(self):
        current_tab = self.tab_widget.currentIndex()
        db = self.parent().db if self.parent() else None
        
        if not db:
            QMessageBox.warning(self, "Ошибка", "Не удалось получить доступ к базе данных!")
            self.reject()
            return
        
        if current_tab == 0:
            tasks = self.generate_weekly_tasks(db)
        else:
            tasks = self.generate_monthly_tasks(db)
        
        if tasks:
            self.tasks_to_create = tasks
            self.accept()
        else:
            self.reject()
    
    def get_tasks(self):
        return getattr(self, 'tasks_to_create', [])