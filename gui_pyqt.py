from PyQt5.QtWidgets import QApplication, QWidget, QLabel, QVBoxLayout, QHBoxLayout, QPushButton, QLineEdit, QListWidget, QListWidgetItem, QDialog, QMessageBox
from PyQt5.QtCore import Qt, QTimer, pyqtSignal
from PyQt5.QtGui import QFont
import sys
from task_manager import TaskManager, Task


class FloatingWindow(QWidget):
    task_completed_signal = pyqtSignal()  # Signal to notify main app when a task is completed

    def __init__(self, task_manager):
        super().__init__()
        self.task_manager = task_manager
        self.current_task = None

        self.setWindowFlags(Qt.FramelessWindowHint | Qt.WindowStaysOnTopHint) # No border, always on top
        self.setAttribute(Qt.WA_TranslucentBackground) # Transparent background

        self.init_ui()
        self.load_next_task()

        self.move_start_position = None

        self.timer = QTimer(self)
        self.timer.timeout.connect(self.load_next_task)
        self.timer.start(5000) # Update every 5 seconds

    def init_ui(self):
        self.main_layout = QVBoxLayout()
        self.setLayout(self.main_layout)

        self.task_label = QLabel("当前无任务", self)
        self.task_label.setFont(QFont("Arial", 12, QFont.Bold))
        self.task_label.setAlignment(Qt.AlignCenter)
        self.task_label.setStyleSheet("color: white; background-color: rgba(0, 0, 0, 150); padding: 10px; border-radius: 5px;")
        self.main_layout.addWidget(self.task_label)

        self.complete_button = QPushButton("完成任务", self)
        self.complete_button.setStyleSheet("background-color: #4CAF50; color: white; padding: 5px; border-radius: 3px;")
        self.complete_button.clicked.connect(self.complete_current_task)
        self.main_layout.addWidget(self.complete_button)

        self.setFixedSize(200, 100)

    def load_next_task(self):
        next_short_task = self.task_manager.get_next_task(task_type="short")
        if next_short_task:
            self.current_task = next_short_task
            self.task_label.setText(f"当前任务:\n{self.current_task.name}\n预计: {self.current_task.estimated_time}min")
            self.complete_button.setEnabled(True)

            # Prompt for estimated time if not set or is 0
            if self.current_task.estimated_time == 0:
                self.prompt_for_estimated_time(self.current_task)

        else:
            self.current_task = None
            self.task_label.setText("当前无短时间任务")
            self.complete_button.setEnabled(False)

    def prompt_for_estimated_time(self, task):
        dialog = QDialog(self)
        dialog.setWindowTitle("输入预计完成时间")
        dialog_layout = QVBoxLayout()
        dialog.setLayout(dialog_layout)

        label = QLabel(f"请为任务 '{task.name}' 输入预计完成时间 (分钟):")
        dialog_layout.addWidget(label)

        time_input = QLineEdit(self)
        time_input.setPlaceholderText("例如: 25")
        dialog_layout.addWidget(time_input)

        ok_button = QPushButton("确定", self)
        ok_button.clicked.connect(dialog.accept)
        dialog_layout.addWidget(ok_button)

        if dialog.exec_() == QDialog.Accepted:
            try:
                estimated_time = int(time_input.text())
                if estimated_time > 0:
                    self.task_manager.update_task_estimated_time(task.id, estimated_time)
                    QMessageBox.information(self, "成功", "预计完成时间已更新。")
                    self.load_next_task() # Reload task to update display
                else:
                    QMessageBox.warning(self, "无效输入", "请输入一个正整数。")
            except ValueError:
                QMessageBox.warning(self, "无效输入", "请输入一个有效的数字。")

    def complete_current_task(self):
        if self.current_task:
            self.task_manager.complete_task(self.current_task.id)
            QMessageBox.information(self, "任务完成", f"任务 '{self.current_task.name}' 已完成！")
            self.task_completed_signal.emit() # Emit signal
            self.load_next_task()

    def mousePressEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.move_start_position = event.globalPos()

    def mouseMoveEvent(self, event):
        if event.buttons() == Qt.LeftButton and self.move_start_position:
            diff = event.globalPos() - self.move_start_position
            self.move(self.pos() + diff)
            self.move_start_position = event.globalPos()

    def mouseReleaseEvent(self, event):
        if event.button() == Qt.LeftButton:
            self.move_start_position = None


class TaskManagerMainWindow(QWidget):
    def __init__(self, task_manager):
        super().__init__()
        self.task_manager = task_manager
        self.init_ui()
        self.load_tasks()

    def init_ui(self):
        self.setWindowTitle("番茄工作法任务管理")
        self.setGeometry(100, 100, 600, 400)

        main_layout = QVBoxLayout()

        # Task List
        self.task_list_widget = QListWidget(self)
        self.task_list_widget.itemDoubleClicked.connect(self.edit_task_dialog)
        main_layout.addWidget(self.task_list_widget)

        # Add Task Section
        add_task_layout = QHBoxLayout()
        self.task_name_input = QLineEdit(self)
        self.task_name_input.setPlaceholderText("任务名称")
        add_task_layout.addWidget(self.task_name_input)

        self.task_type_short_button = QPushButton("短时间任务", self)
        self.task_type_short_button.setCheckable(True)
        self.task_type_short_button.setChecked(True) # Default
        add_task_layout.addWidget(self.task_type_short_button)

        self.task_type_long_button = QPushButton("长时间任务", self)
        self.task_type_long_button.setCheckable(True)
        add_task_layout.addWidget(self.task_type_long_button)

        self.task_type_short_button.clicked.connect(lambda: self.toggle_task_type_button(self.task_type_short_button, self.task_type_long_button))
        self.task_type_long_button.clicked.connect(lambda: self.toggle_task_type_button(self.task_type_long_button, self.task_type_short_button))

        self.add_button = QPushButton("添加任务", self)
        self.add_button.clicked.connect(self.add_new_task)
        add_task_layout.addWidget(self.add_button)
        main_layout.addLayout(add_task_layout)

        # Action Buttons
        action_layout = QHBoxLayout()
        self.complete_button = QPushButton("标记为完成", self)
        self.complete_button.clicked.connect(self.complete_selected_task)
        action_layout.addWidget(self.complete_button)

        self.delete_button = QPushButton("删除任务", self)
        self.delete_button.clicked.connect(self.delete_selected_task)
        action_layout.addWidget(self.delete_button)
        main_layout.addLayout(action_layout)

        self.setLayout(main_layout)

    def toggle_task_type_button(self, checked_button, unchecked_button):
        checked_button.setChecked(True)
        unchecked_button.setChecked(False)

    def load_tasks(self):
        self.task_list_widget.clear()
        tasks = self.task_manager.get_all_tasks()
        for task in tasks:
            status = "(已完成)" if task.is_completed else ""
            item_text = f"ID: {task.id} | {task.name} | 类型: {task.task_type} | 预计: {task.estimated_time}min {status}"
            list_item = QListWidgetItem(item_text)
            list_item.setData(Qt.UserRole, task.id) # Store task ID in item data
            if task.is_completed:
                list_item.setFlags(list_item.flags() & ~Qt.ItemIsSelectable) # Make completed tasks non-selectable
                list_item.setForeground(Qt.gray) # Grey out completed tasks
            self.task_list_widget.addItem(list_item)

    def add_new_task(self):
        task_name = self.task_name_input.text().strip()
        if not task_name:
            QMessageBox.warning(self, "输入错误", "任务名称不能为空。")
            return

        task_type = "short" if self.task_type_short_button.isChecked() else "long"
        self.task_manager.add_task(task_name, task_type)
        self.task_name_input.clear()
        self.load_tasks()

    def get_selected_task_id(self):
        selected_items = self.task_list_widget.selectedItems()
        if selected_items:
            return selected_items[0].data(Qt.UserRole)
        return None

    def complete_selected_task(self):
        task_id = self.get_selected_task_id()
        if task_id:
            self.task_manager.complete_task(task_id)
            self.load_tasks()
        else:
            QMessageBox.warning(self, "选择错误", "请选择一个要完成的任务。")

    def delete_selected_task(self):
        task_id = self.get_selected_task_id()
        if task_id:
            reply = QMessageBox.question(self, "删除任务", "确定要删除选定的任务吗？",
                                     QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
            if reply == QMessageBox.Yes:
                self.task_manager.delete_task(task_id)
                self.load_tasks()
        else:
            QMessageBox.warning(self, "选择错误", "请选择一个要删除的任务。")

    def edit_task_dialog(self, item):
        task_id = item.data(Qt.UserRole)
        tasks = self.task_manager.get_all_tasks()
        task_to_edit = next((t for t in tasks if t.id == task_id), None)

        if task_to_edit:
            dialog = QDialog(self)
            dialog.setWindowTitle(f"编辑任务: {task_to_edit.name}")
            dialog_layout = QVBoxLayout()
            dialog.setLayout(dialog_layout)

            # Name
            name_layout = QHBoxLayout()
            name_layout.addWidget(QLabel("名称:"))
            name_input = QLineEdit(task_to_edit.name, self)
            name_layout.addWidget(name_input)
            dialog_layout.addLayout(name_layout)

            # Type
            type_layout = QHBoxLayout()
            type_layout.addWidget(QLabel("类型:"))
            type_short_btn = QPushButton("短时间", self)
            type_short_btn.setCheckable(True)
            type_long_btn = QPushButton("长时间", self)
            type_long_btn.setCheckable(True)

            if task_to_edit.task_type == "short":
                type_short_btn.setChecked(True)
            else:
                type_long_btn.setChecked(True)

            type_short_btn.clicked.connect(lambda: self.toggle_task_type_button(type_short_btn, type_long_btn))
            type_long_btn.clicked.connect(lambda: self.toggle_task_type_button(type_long_btn, type_short_btn))

            type_layout.addWidget(type_short_btn)
            type_layout.addWidget(type_long_btn)
            dialog_layout.addLayout(type_layout)

            # Estimated Time
            time_layout = QHBoxLayout()
            time_layout.addWidget(QLabel("预计时间 (分钟):"))
            time_input = QLineEdit(str(task_to_edit.estimated_time), self)
            time_layout.addWidget(time_input)
            dialog_layout.addLayout(time_layout)

            # Buttons
            button_layout = QHBoxLayout()
            save_button = QPushButton("保存", self)
            save_button.clicked.connect(dialog.accept)
            cancel_button = QPushButton("取消", self)
            cancel_button.clicked.connect(dialog.reject)
            button_layout.addWidget(save_button)
            button_layout.addWidget(cancel_button)
            dialog_layout.addLayout(button_layout)

            if dialog.exec_() == QDialog.Accepted:
                new_name = name_input.text().strip()
                new_type = "short" if type_short_btn.isChecked() else "long"
                try:
                    new_estimated_time = int(time_input.text())
                    if new_estimated_time < 0:
                        raise ValueError("时间不能为负数")
                except ValueError:
                    QMessageBox.warning(self, "输入错误", "预计时间请输入有效的正整数。")
                    return

                # Update task in DB (assuming TaskManager has an update_task method)
                self.task_manager.update_task(task_id, new_name, new_type, new_estimated_time)
                self.load_tasks()
            

class SystemTrayApp(QApplication):
    def __init__(self, argv):
        super().__init__(argv)
        self.task_manager = TaskManager()

        self.main_window = TaskManagerMainWindow(self.task_manager)
        self.floating_window = FloatingWindow(self.task_manager)
        self.floating_window.task_completed_signal.connect(self.main_window.load_tasks) # Connect signal

    def show_main_window(self):
        self.main_window.show()

    def show_floating_window(self):
        self.floating_window.show()


if __name__ == "__main__":
    app = SystemTrayApp(sys.argv)
    app.show_floating_window() # Start with floating window
    sys.exit(app.exec_()) 