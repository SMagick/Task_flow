from PyQt6.QtWidgets import (QWidget, QVBoxLayout, QLabel, QScrollArea,
                             QMessageBox, QDialog)
from PyQt6.QtCore import Qt, QDate

from task_dialog import TaskDialog
from task_item_widget import TaskItemWidget


def clean_title(title: str) -> str:
    """Очищает название задачи от даты и информации о смещении"""
    import re
    title = re.sub(r'\s*\(\d{2}\.\d{2}(?:\.\d{4})?\)', '', title)
    title = re.sub(r'\s*\[сдвиг[^\]]*\]', '', title)
    title = re.sub(r'\s*\(сдвиг[^\)]*\)', '', title)
    return title.strip()


class WeekTaskList(QWidget):
    """Виджет для отображения задач на один день недели"""
    
    def __init__(self, day_name: str, short_name: str, day_index: int, db, parent=None):
        super().__init__(parent)
        self.day_name = day_name
        self.short_name = short_name
        self.day_index = day_index
        self.db = db
        self.tasks_widgets = []
        self.current_date = None
        self.setup_ui()
    
    def setup_ui(self):
        layout = QVBoxLayout()
        layout.setSpacing(0)
        layout.setContentsMargins(0, 0, 0, 0)
        
        self.header_label = QLabel(f"{self.short_name}\n---")
        self.header_label.setFixedHeight(60)
        self.header_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.header_label.setStyleSheet("""
            QLabel {
                font-size: 20px;
                font-weight: bold;
                color: white;
                background-color: #E65100;
                padding: 6px;
                border: 1px solid #BF360C;
                border-bottom: none;
            }
        """)
        layout.addWidget(self.header_label)
        
        self.tasks_scroll = QScrollArea()
        self.tasks_scroll.setWidgetResizable(True)
        self.tasks_scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        self.tasks_scroll.setStyleSheet("""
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
        
        self.tasks_container = QWidget()
        self.tasks_container.setStyleSheet("background-color: #3D3D3D;")
        self.tasks_layout = QVBoxLayout()
        self.tasks_layout.setAlignment(Qt.AlignmentFlag.AlignTop)
        self.tasks_layout.setSpacing(0)
        self.tasks_layout.setContentsMargins(0, 0, 0, 0)
        self.tasks_container.setLayout(self.tasks_layout)
        
        self.tasks_scroll.setWidget(self.tasks_container)
        layout.addWidget(self.tasks_scroll)
        
        self.setLayout(layout)
    
    def set_date(self, date: QDate):
        self.current_date = date
        self.header_label.setText(f"{self.short_name}\n{date.toString('dd.MM')}")
    
    def is_task_visible_on_date(self, task: dict, date: QDate) -> bool:
        start_date_str = task.get('start_date')
        end_date_str = task.get('end_date')
        
        if not start_date_str and not end_date_str:
            return True
        
        date_str = date.toString("yyyy-MM-dd")
        
        if start_date_str and end_date_str:
            return start_date_str <= date_str <= end_date_str
        elif start_date_str:
            return date_str >= start_date_str
        elif end_date_str:
            return date_str <= end_date_str
        
        return False
    
    def on_task_status_changed(self, task_id, is_completed):
        if is_completed:
            self.db.update_task(task_id, status='done')
        else:
            self.db.update_task(task_id, status='in_progress')
        
        self.refresh_all_views()
    
    def on_task_deleted(self, task_id):
        reply = QMessageBox.question(
            self, "Удаление задачи", "Вы уверены, что хотите удалить эту задачу?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            self.db.delete_task(task_id)
            self.refresh_all_views()
    
    def on_task_edit(self, task_id):
        tasks = self.db.get_tasks()
        task_data = None
        for task in tasks:
            if task['id'] == task_id:
                task_data = task
                break
        
        if task_data:
            dialog = TaskDialog(self, task_data)
            if dialog.exec() == QDialog.DialogCode.Accepted:
                updated_data = dialog.get_task_data()
                self.db.update_task(task_id, **updated_data)
                self.refresh_all_views()
    
    def refresh_all_views(self):
        self.load_tasks()
        main_window = self.window()
        if hasattr(main_window, 'load_all_week_tasks'):
            main_window.load_all_week_tasks()
        if hasattr(main_window, 'priority_week_column'):
            main_window.priority_week_column.load_tasks()
        if hasattr(main_window, 'calendar_view'):
            main_window.calendar_view.load_tasks()
        if hasattr(main_window, 'day_view'):
            main_window.day_view.load_tasks()
    
    def load_tasks(self):
        for widget in self.tasks_widgets:
            widget.deleteLater()
        self.tasks_widgets.clear()
        
        if not self.current_date:
            return
        
        all_tasks = self.db.get_tasks()
        
        day_tasks = []
        for task in all_tasks:
            if self.is_task_visible_on_date(task, self.current_date):
                day_tasks.append(task)
        
        day_tasks.sort(key=lambda x: -x.get('priority', 1))
        
        for task in day_tasks:
            raw_title = task.get('title', 'Без названия')
            clean_task_title = clean_title(raw_title)
            
            cleaned_task = task.copy()
            cleaned_task['title'] = clean_task_title
            
            task_widget = TaskItemWidget(
                cleaned_task, 
                self.current_date, 
                self,
                on_status_changed=self.on_task_status_changed,
                on_delete=self.on_task_deleted,
                on_edit=self.on_task_edit
            )
            task_widget.task_data['id'] = task['id']
            self.tasks_layout.addWidget(task_widget)
            self.tasks_widgets.append(task_widget)
        
        if len(day_tasks) == 0:
            empty_label = QLabel("Нет задач")
            empty_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
            empty_label.setStyleSheet("color: #888; font-size: 11px; padding: 20px;")
            self.tasks_layout.addWidget(empty_label)
            self.tasks_widgets.append(empty_label)