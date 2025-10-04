import base64
import traceback
import mysql.connector
from PyQt6.QtGui import QPixmap
from PyQt6.QtWidgets import QTableWidgetItem, QFileDialog, QMessageBox
from MainWindow import Ui_MainWindow

class MainWindowEx(Ui_MainWindow):
    def __init__(self):
        super().__init__()
        self.default_avatar = "images/ic_no_avatar.jpg"
        self.id = None
        self.code = None
        self.name = None
        self.age = None
        self.avatar = None  # Always str base64 or None
        self.intro = None

    def setupUi(self, MainWindow):
        super().setupUi(MainWindow)
        self.MainWindow = MainWindow
        self.tableWidgetStudent.itemSelectionChanged.connect(self.processItemSelection)
        self.pushButtonAvatar.clicked.connect(self.pickAvatar)
        self.pushButtonRemoveAvatar.clicked.connect(self.removeAvatar)
        self.pushButtonInsert.clicked.connect(self.processInsert)
        self.pushButtonUpdate.clicked.connect(self.processUpdate)
        self.pushButtonRemove.clicked.connect(self.processRemove)
        self.pushButtonNew.clicked.connect(self.clearData)

    def show(self):
        self.MainWindow.show()

    def connectMySQL(self):
        server = "127.0.0.1"
        port = 3306
        database = "studentmanagement"
        username = "root"
        password = "Trang.9905"

        self.conn = mysql.connector.connect(
            host=server,
            port=port,
            database=database,
            user=username,
            password=password,
            use_pure=True
        )

    def selectAllStudent(self):
        try:
            cursor = self.conn.cursor()
            sql = "select * from student"
            cursor.execute(sql)
            dataset = cursor.fetchall()
            self.tableWidgetStudent.setRowCount(0)
            for item in dataset:
                row = self.tableWidgetStudent.rowCount()
                self.tableWidgetStudent.insertRow(row)

                self.tableWidgetStudent.setItem(row, 0, QTableWidgetItem(str(item[0])))
                self.tableWidgetStudent.setItem(row, 1, QTableWidgetItem(item[1]))
                self.tableWidgetStudent.setItem(row, 2, QTableWidgetItem(item[2]))
                self.tableWidgetStudent.setItem(row, 3, QTableWidgetItem(str(item[3])))

            cursor.close()
        except mysql.connector.Error as err:
            print(f"MySQL Error: {err}")
            QMessageBox.warning(self.MainWindow, "Database Error", f"Failed to load students: {err}")
        except Exception as e:
            print(f"Unexpected error: {e}")
            traceback.print_exc()

    def processItemSelection(self):
        row = self.tableWidgetStudent.currentRow()
        if row == -1:
            return
        try:
            id_str = self.tableWidgetStudent.item(row, 0).text()
            self.id = int(id_str)
            cursor = self.conn.cursor()
            sql = "select * from student where Id=%s"
            val = (self.id,)
            cursor.execute(sql, val)
            item = cursor.fetchone()
            if item != None:
                self.id = item[0]
                self.code = item[1]
                self.name = item[2]
                self.age = item[3]
                self.avatar = item[4]
                self.intro = item[5]
                self.lineEditId.setText(str(self.id))
                self.lineEditCode.setText(self.code)
                self.lineEditName.setText(self.name)
                self.lineEditAge.setText(str(self.age))
                self.lineEditIntro.setText(self.intro)
                self.labelAvatar.setScaledContents(True)
                if self.avatar is not None and self.avatar != '':
                    imgdata = base64.b64decode(self.avatar)
                    pixmap = QPixmap()
                    pixmap.loadFromData(imgdata)
                    self.labelAvatar.setPixmap(pixmap)
                else:
                    pixmap = QPixmap(self.default_avatar)
                    self.labelAvatar.setPixmap(pixmap)
            else:
                print("Not Found")
            cursor.close()
        except:
            traceback.print_exc()

    def pickAvatar(self):
        filters = "Picture JPG (*.jpg);;All files(*)"
        filename, selected_filter = QFileDialog.getOpenFileName(
            self.MainWindow,
            filter=filters,
        )
        if filename == '':
            return
        pixmap = QPixmap(filename)
        self.labelAvatar.setPixmap(pixmap)
        self.labelAvatar.setScaledContents(True)

        with open(filename, "rb") as image_file:
            self.avatar = base64.b64encode(image_file.read()).decode('utf-8')
        print(self.avatar)

    def removeAvatar(self):
        self.avatar = None
        pixmap = QPixmap(self.default_avatar)
        self.labelAvatar.setPixmap(pixmap)
        self.labelAvatar.setScaledContents(True)

    def processInsert(self):
        try:
            self.code = self.lineEditCode.text().strip()
            self.name = self.lineEditName.text().strip()
            age_text = self.lineEditAge.text().strip()
            self.intro = self.lineEditIntro.text().strip()

            if not self.code or not self.name or not age_text:
                QMessageBox.warning(self.MainWindow, "Validation Error", "Please fill in Code, Name, and Age.")
                return

            if not age_text.isdigit():
                QMessageBox.warning(self.MainWindow, "Validation Error", "Age must be a valid number.")
                return

            self.age = int(age_text)

            cursor = self.conn.cursor()
            sql = "insert into student(Code,Name,Age,Avatar,Intro) values(%s,%s,%s,%s,%s)"
            val = (self.code, self.name, self.age, self.avatar, self.intro)

            cursor.execute(sql, val)
            self.conn.commit()

            print(cursor.rowcount, " record inserted")
            self.lineEditId.setText(str(cursor.lastrowid))

            cursor.close()
            self.selectAllStudent()
            self.clearData()
        except mysql.connector.Error as err:
            print(f"MySQL Error: {err}")
            QMessageBox.warning(self.MainWindow, "Database Error", f"Failed to insert student: {err}")
        except ValueError as ve:
            print(f"Value Error: {ve}")
            QMessageBox.warning(self.MainWindow, "Value Error", "Invalid input for Age.")
        except Exception as e:
            print(f"Unexpected error: {e}")
            traceback.print_exc()
            QMessageBox.warning(self.MainWindow, "Error", f"An error occurred: {e}")

    def processUpdate(self):
        if not self.id:
            QMessageBox.warning(self.MainWindow, "Warning", "Please select a student to update.")
            return

        try:
            self.code = self.lineEditCode.text().strip()
            self.name = self.lineEditName.text().strip()
            age_text = self.lineEditAge.text().strip()
            self.intro = self.lineEditIntro.text().strip()

            if not self.code or not self.name or not age_text:
                QMessageBox.warning(self.MainWindow, "Validation Error", "Please fill in Code, Name, and Age.")
                return

            if not age_text.isdigit():
                QMessageBox.warning(self.MainWindow, "Validation Error", "Age must be a valid number.")
                return

            self.age = int(age_text)
            self.id = int(self.lineEditId.text())

            cursor = self.conn.cursor()
            sql = "update student set Code=%s,Name=%s,Age=%s,Avatar=%s,Intro=%s where Id=%s"
            val = (self.code, self.name, self.age, self.avatar, self.intro, self.id)

            cursor.execute(sql, val)
            self.conn.commit()

            print(cursor.rowcount, " record updated")
            cursor.close()
            self.selectAllStudent()
        except mysql.connector.Error as err:
            print(f"MySQL Error: {err}")
            QMessageBox.warning(self.MainWindow, "Database Error", f"Failed to update student: {err}")
        except ValueError as ve:
            print(f"Value Error: {ve}")
            QMessageBox.warning(self.MainWindow, "Value Error", "Invalid input for Age or ID.")
        except Exception as e:
            print(f"Unexpected error: {e}")
            traceback.print_exc()
            QMessageBox.warning(self.MainWindow, "Error", f"An error occurred: {e}")

    def processRemove(self):
        if not self.id:
            QMessageBox.warning(self.MainWindow, "Warning", "Please select a student to remove.")
            return

        dlg = QMessageBox(self.MainWindow)
        dlg.setWindowTitle("Confirmation Deleting")
        dlg.setText("Are you sure you want to delete?")
        dlg.setIcon(QMessageBox.Icon.Question)
        buttons = QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        dlg.setStandardButtons(buttons)
        button = dlg.exec()
        if button == QMessageBox.StandardButton.No:
            return
        try:
            cursor = self.conn.cursor()
            sql = "delete from student where Id=%s"
            val = (self.id,)

            cursor.execute(sql, val)
            self.conn.commit()

            print(cursor.rowcount, " record removed")

            cursor.close()
            self.selectAllStudent()
            self.clearData()
        except mysql.connector.Error as err:
            print(f"MySQL Error: {err}")
            QMessageBox.warning(self.MainWindow, "Database Error", f"Failed to delete student: {err}")
        except Exception as e:
            print(f"Unexpected error: {e}")
            traceback.print_exc()
            QMessageBox.warning(self.MainWindow, "Error", f"An error occurred: {e}")

    def clearData(self):
        self.lineEditId.setText("")
        self.lineEditCode.setText("")
        self.lineEditName.setText("")
        self.lineEditAge.setText("")
        self.lineEditIntro.setText("")
        self.avatar = None
        pixmap = QPixmap(self.default_avatar)
        self.labelAvatar.setPixmap(pixmap)
        self.labelAvatar.setScaledContents(True)
        self.id = None
        self.code = None
        self.name = None
        self.age = None
        self.intro = None