import sys
from PyQt6.QtWidgets import QApplication, QMainWindow
from MainWindowEx import MainWindowEx

if __name__ == "__main__":
    app = QApplication(sys.argv)

    main_window_instance = QMainWindow()

    myWindow = MainWindowEx()
    myWindow.setupUi(main_window_instance)

    myWindow.connectMySQL()
    myWindow.selectAllStudent()

    main_window_instance.show()

    sys.exit(app.exec())