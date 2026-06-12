from PyQt6.QtWidgets import (
    QDialog, QVBoxLayout, QHBoxLayout, QFormLayout,
    QLineEdit, QTextEdit, QPushButton, QComboBox,
    QDateEdit, QMessageBox, QLabel, QSpinBox, QTimeEdit,
    QGroupBox
)
from PyQt6.QtCore import QDate, QTime, Qt
from datetime import datetime, timedelta
from typing import List, Dict


class QuickInsertDialog(QDialog):
    def __init__(self, parent=None):
        super().__init__(parent)
        self.setup_ui()
    
    def setup_ui(self):
        self.setWindowTitle("Быстрая вставка задачи")
        self.setMinimumSize(550, 650)
        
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
        
        form_layout = QFormLayout()
        form_layout.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        
        self.title_edit = QLineEdit()
        self.title_edit.setPlaceholderText("Введите название задачи")
        form_layout.addRow("Название:", self.title_edit)
        
        self.desc_edit = QTextEdit()
        self.desc_edit.setPlaceholderText("Описание задачи...")
        self.desc_edit.setMaximumHeight(80)
        form_layout.addRow("Описание:", self.desc_edit)
        
        self.priority_combo = QComboBox()
        self.priority_combo.addItems(["Низкий", "Средний", "Высокий"])
        form_layout.addRow("Приоритет:", self.priority_combo)
        
        self.duration = QSpinBox()
        self.duration.setRange(1, 24)
        self.duration.setValue(2)
        self.duration.setSuffix(" часов")
        form_layout.addRow("Длительность:", self.duration)
        
        layout.addLayout(form_layout)
        
        period_group = QGroupBox("Период поиска свободного времени")
        period_layout = QFormLayout()
        period_layout.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        
        self.start_date = QDateEdit()
        self.start_date.setCalendarPopup(True)
        self.start_date.setDate(QDate.currentDate())
        self.start_date.setDisplayFormat("dd.MM.yyyy")
        period_layout.addRow("Начать поиск с:", self.start_date)
        
        self.end_date = QDateEdit()
        self.end_date.setCalendarPopup(True)
        self.end_date.setDate(QDate.currentDate().addMonths(1))
        self.end_date.setDisplayFormat("dd.MM.yyyy")
        period_layout.addRow("Дата окончания:", self.end_date)
        
        self.desired_start_time = QTimeEdit()
        self.desired_start_time.setTime(QTime(10, 0))
        self.desired_start_time.setDisplayFormat("HH:mm")
        period_layout.addRow("Желаемое время:", self.desired_start_time)
        
        period_group.setLayout(period_layout)
        layout.addWidget(period_group)
        
        shift_group = QGroupBox("Настройки смещения при конфликте")
        shift_layout = QFormLayout()
        shift_layout.setLabelAlignment(Qt.AlignmentFlag.AlignRight)
        
        self.shift_step = QSpinBox()
        self.shift_step.setRange(1, 60)
        self.shift_step.setValue(15)
        self.shift_step.setSuffix(" минут")
        self.shift_step.setToolTip("Шаг смещения задачи при конфликте (например, 15 минут)")
        shift_layout.addRow("Шаг смещения:", self.shift_step)
        
        self.max_shifts = QSpinBox()
        self.max_shifts.setRange(1, 48)
        self.max_shifts.setValue(12)
        self.max_shifts.setSuffix(" шагов")
        self.max_shifts.setToolTip("Максимальное количество попыток смещения")
        shift_layout.addRow("Макс. шагов:", self.max_shifts)
        
        shift_group.setLayout(shift_layout)
        layout.addWidget(shift_group)
        
        layout.addStretch()
        
        buttons_layout = QHBoxLayout()
        
        self.create_btn = QPushButton("Найти и вставить")
        self.create_btn.clicked.connect(self.on_create)
        
        self.cancel_btn = QPushButton("Отмена")
        self.cancel_btn.setObjectName("cancel_btn")
        self.cancel_btn.clicked.connect(self.reject)
        
        buttons_layout.addStretch()
        buttons_layout.addWidget(self.create_btn)
        buttons_layout.addWidget(self.cancel_btn)
        
        layout.addLayout(buttons_layout)
    
    def check_task_conflict(self, db, start_datetime, end_datetime) -> bool:
        """Проверяет пересечение задачи с другими активными задачами"""
        date_str = start_datetime.strftime("%Y-%m-%d")
        start_time_str = start_datetime.strftime("%H:%M")
        end_time_str = end_datetime.strftime("%H:%M")
        
        tasks = db.get_active_tasks()
        
        for task in tasks:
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
    
    def find_best_slot(self, db, start_date, end_date, desired_time, duration_hours, shift_minutes, max_shifts):
        """Находит первый свободный слот в указанном диапазоне дат"""
        current_date = start_date
        
        while current_date <= end_date:
            original_start = datetime.combine(current_date, desired_time)
            
            final_start, final_end, shift_count = self.find_free_slot(
                db, original_start, duration_hours, max_shifts, shift_minutes, current_date
            )
            
            if final_start and final_end:
                return final_start, final_end, shift_count, current_date
            
            current_date += timedelta(days=1)
        
        return None, None, None, None
    
    def on_create(self):
        db = self.parent().db if self.parent() else None
        if not db:
            QMessageBox.warning(self, "Ошибка", "Не удалось получить доступ к базе данных!")
            self.reject()
            return
        
        title = self.title_edit.text().strip()
        if not title:
            QMessageBox.warning(self, "Ошибка", "Введите название задачи!")
            self.reject()
            return
        
        description = self.desc_edit.toPlainText()
        priority_map = {"Низкий": 1, "Средний": 2, "Высокий": 3}
        priority = priority_map[self.priority_combo.currentText()]
        duration_hours = self.duration.value()
        start_search = self.start_date.date().toPyDate()
        end_search = self.end_date.date().toPyDate()
        desired_time = self.desired_start_time.time().toPyTime()
        shift_minutes = self.shift_step.value()
        max_shifts = self.max_shifts.value()
        
        final_start, final_end, shift_count, found_date = self.find_best_slot(
            db, start_search, end_search, desired_time, duration_hours, shift_minutes, max_shifts
        )
        
        if final_start and final_end:
            shift_info = ""
            if shift_count > 0:
                shift_minutes_total = shift_count * shift_minutes
                shift_hours = shift_minutes_total // 60
                shift_mins = shift_minutes_total % 60
                if shift_hours > 0:
                    shift_info = f" (сдвиг +{shift_hours}ч {shift_mins}мин)"
                else:
                    shift_info = f" (сдвиг +{shift_mins}мин)"
            
            task_data = {
                'title': f"{title}{shift_info}",
                'description': description,
                'start_date': final_start.strftime("%Y-%m-%d"),
                'start_time': final_start.strftime("%H:%M"),
                'end_date': final_end.strftime("%Y-%m-%d"),
                'end_time': final_end.strftime("%H:%M"),
                'priority': priority,
                'auto_complete': False,
                'meeting': False,
                'color': None,
                'series_id': None
            }
            
            db.add_task(**task_data)
            
            result_msg = f"Задача создана!\n\n"
            result_msg += f"Дата: {final_start.strftime('%d.%m.%Y')}\n"
            result_msg += f"Время: {final_start.strftime('%H:%M')} - {final_end.strftime('%H:%M')}\n"
            if shift_count > 0:
                result_msg += f"Задача смещена на {shift_count * shift_minutes} минут от желаемого времени"
            
            QMessageBox.information(self, "Успешно", result_msg)
            self.accept()
        else:
            QMessageBox.warning(self, "Не найдено", 
                f"Не удалось найти свободное время в период с {start_search.strftime('%d.%m.%Y')} по {end_search.strftime('%d.%m.%Y')}\n\n"
                f"Попробуйте увеличить период поиска или изменить настройки.")
            self.reject()