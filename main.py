import sys
from PyQt5.QtWidgets import QApplication, QSystemTrayIcon, QMenu
from PyQt5.QtGui import QIcon
from gui_pyqt import TaskManagerMainWindow, FloatingWindow #, SystemTrayApp
from task_manager import TaskManager


class SystemTrayApp(QApplication):
    def __init__(self, argv):
        super().__init__(argv)
        self.task_manager = TaskManager()

        self.main_window = TaskManagerMainWindow(self.task_manager)
        self.floating_window = FloatingWindow(self.task_manager)
        self.floating_window.task_completed_signal.connect(self.main_window.load_tasks) # Connect signal

        self.init_tray_icon()

    def init_tray_icon(self):
        icon_path = "tomato.ico"
        try:
            self.tray_icon = QSystemTrayIcon(QIcon(icon_path), self)
        except FileNotFoundError:
            print(f"警告: 未找到图标文件 '{icon_path}'，将使用默认图标。")
            self.tray_icon = QSystemTrayIcon(QIcon(), self) # Fallback to an empty icon

        self.tray_icon.setToolTip("番茄工作法任务管理")

        menu = QMenu()
        show_main_action = menu.addAction("显示管理界面")
        show_main_action.triggered.connect(self.main_window.show)

        show_floating_action = menu.addAction("显示悬浮窗")
        show_floating_action.triggered.connect(self.floating_window.show)

        hide_floating_action = menu.addAction("隐藏悬浮窗")
        hide_floating_action.triggered.connect(self.floating_window.hide)

        quit_action = menu.addAction("退出")
        quit_action.triggered.connect(self.quit)

        self.tray_icon.setContextMenu(menu)
        self.tray_icon.show()
        self.tray_icon.activated.connect(self.on_tray_icon_activated)

    def on_tray_icon_activated(self, reason):
        if reason == QSystemTrayIcon.Trigger:  # Left-click
            self.floating_window.show()
        elif reason == QSystemTrayIcon.Context: # Right-click (handled by menu)
            pass

    def quit(self):
        self.floating_window.close()
        self.main_window.close()
        super().quit()


if __name__ == "__main__":
    # Make sure to have a 'tomato.ico' file in the same directory
    # For now, let's just make sure the app runs without it crashing
    # You can create a simple 16x16 or 32x32 .ico file and place it there.
    # Example: you can use an online converter to convert a PNG to ICO.
    
    app = SystemTrayApp(sys.argv)
    app.floating_window.show() # Start with floating window
    sys.exit(app.exec_()) 