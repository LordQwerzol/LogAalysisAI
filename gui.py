import csv
import time
from PyQt5.QtWidgets import QMainWindow
from PyQt5 import QtWidgets
from PyQt5.QtWidgets import QTableWidgetItem
from PyQt5.QtGui import QColor
from PyQt5.uic import loadUi
from dialog import CustomMessageBox
from colors import *
from clientAI import *

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        loadUi('ui_files/main.ui', self)
        self.setup_connections()
        
    def setup_connections(self):
        """Подключение всех обработчиков событий"""
        self.analyzer = OptimizedLogAnalyzer()
        self.CheckConnect()
        self.cmdFindPathLog.clicked.connect(self.FindPathLog)
        self.cmdClear.clicked.connect(self.ClearData)
        self.cmdLoadLogs.clicked.connect(self.LoadLogs)
        self.cmdAnalysis.clicked.connect(self.AnalysisAI)
        self.cmdIsConnectAI.clicked.connect(self.CheckConnect)
        self.cmdSortLogs.clicked.connect(self.SortLogs)
        self.cmdBackSort.clicked.connect(self.BackSort)
        self.cmdExportCsv.clicked.connect(self.ExportCsv)

    # Обработчики событий  
    def FindPathLog(self):
        """Выбор файла логов"""
        filePath, _ = QtWidgets.QFileDialog.getOpenFileName(self, 'Выбор файла логов', 'C:/', "Log files (*.log);;CSV files (*.csv)")
        if filePath:
            self.txtPathFileLog.setText(filePath)
    
    def ClearData(self):
        """Очистка всех полей"""
        self.txtPathFileLog.clear()
        self.tableLogs.setRowCount(0)
        self.tableLogs.setColumnCount(1)

    def LoadLogs(self):
        """Заполнение таблицы логами из файла из self.txtPathFileLog"""
        if self.txtPathFileLog.text() == "":
            CustomMessageBox().show_warning_box("Ошибка!", "Укажите файл!")
            return
        if self.tableLogs.rowCount() != 0:
            self.tableLogs.setRowCount(0)
        pathLog = self.txtPathFileLog.text()
        if pathLog.find(".csv") != -1:
            self.ImportCsv(pathLog)
            return
        try:
            with open(pathLog, 'r') as logs:
                for log_line in logs:
                    item = QTableWidgetItem(log_line.rstrip('\n'))
                    row_position = self.tableLogs.rowCount()
                    self.tableLogs.insertRow(row_position)
                    self.tableLogs.setItem(row_position, 0, item)
        except FileNotFoundError:
            CustomMessageBox().show_warning_box("Ошибка!", f"Файл не был найден: {pathLog}")
        except Exception as e:
             CustomMessageBox().show_warning_box("Ошибка!", f"Ошибка с прочтением файла: {e}")

    def AnalysisAI(self):
        """Вызов AI ассистента для анализа логов"""
        if self.tableLogs.rowCount() == 0:
            CustomMessageBox().show_warning_box("Ошибка!", "Загрузите логи для анализа!")
            return
        if self.LbIsConnectAI.text() == "Не подключено":
            CustomMessageBox().show_warning_box("Ошибка!", "Подключите AI ассистента для анализа!")
            return
        if self.txtPathFileLog.text() == "":
            CustomMessageBox().show_warning_box("Ошибка!", "Укажите файл для анализа")
            return
        pathLog = self.txtPathFileLog.text()
        try:
            data = self.analyze_logs_in_batches(pathLog, 10)
            print(json.dumps(data, indent=2, ensure_ascii=False))
            self.tableLogs.setColumnCount(4)
            self.tableLogs.setHorizontalHeaderLabels(["LogData", "Category", "Severity", "Recommendation"])
            # Получаем список критических событий
            critical_events = data.get("critical_events", [])
            for event in critical_events:
                line_number = event.get("line_number", 0)
                category = event.get("category", "")
                severity = event.get("severity", "")
                recommendation = event.get("recommendation", "")
                try:
                    color_hex = colors[(category, severity)]
                except KeyError:
                    color_hex = "#FFFFFF"
                self.tableLogs.setItem(line_number - 1, 1, QTableWidgetItem(category))
                self.tableLogs.setItem(line_number - 1, 2, QTableWidgetItem(severity))
                self.tableLogs.setItem(line_number - 1, 3, QTableWidgetItem(recommendation))
                self.set_row_color(line_number - 1, QColor(color_hex))
        except AttributeError:
            CustomMessageBox().show_information_box("Информация!", "AI не обнаружил критичных записей")

    def SortLogs(self):
        """Сортировка логов по выбранным критериям"""
        if self.tableLogs.columnCount() == 1:
            CustomMessageBox().show_warning_box("Ошибка!", "Проанализируйте с помощью AI логи для сортировки")
            return
        self.BackSort()
        for row in range(self.tableLogs.rowCount()):
            itemCategory = self.tableLogs.item(row, 1)
            itemSeverity = self.tableLogs.item(row, 2)
            if itemCategory == None or itemSeverity == None:
                self.tableLogs.setRowHidden(row, True)
                continue
            if not (itemCategory.text() == self.cmbCategory.currentText() and \
                itemSeverity.text() == self.cmbSeverity.currentText()):
                self.tableLogs.setRowHidden(row, True)
 
    def BackSort(self):
        """ Возвращяет видимость всем ячейкам"""
        for row in range(self.tableLogs.rowCount()):
            self.tableLogs.setRowHidden(row, False)

    def CheckConnect(self):
        """ Проверка подключения к AI с сообщением для пользователя"""
        if self.analyzer.check_connection():
            self.LbIsConnectAI.setText("Подключено")
        else:
            self.LbIsConnectAI.setText("Не подключено")
    
    def ExportCsv(self):
        """ Сохранение табл. после анализа в .csv """
        if self.tableLogs.rowCount() == 0 or self.tableLogs.columnCount() == 1:
            CustomMessageBox().show_warning_box("Ошибка!", "Проанализируйте с помощью AI логи для сортировки")
            return
        
        # Открываем диалог сохранения файла
        filename, _ = QtWidgets.QFileDialog.getSaveFileName(None, "Сохранить CSV файл", "", "CSV Files (*.csv);;All Files (*)")
        
        if not filename:
            return 

        # Добавляем расширение .csv если его нет
        if not filename.endswith('.csv'):
            filename += '.csv'
        
        try:
            with open(filename, 'w', newline='', encoding='utf-8') as file:
                writer = csv.writer(file, delimiter='|', quotechar='"', quoting=csv.QUOTE_MINIMAL)
                
                # Получаем данные из таблицы
                row_count = self.tableLogs.rowCount()
                col_count = self.tableLogs.columnCount()
                
                # Записываем данные
                for row in range(row_count):
                    row_data = []
                    for col in range(col_count):
                        item = self.tableLogs.item(row, col)
                        row_data.append(item.text() if item else "")
                    writer.writerow(row_data)
            CustomMessageBox().show_information_box("Информация!", f"Таблица сохранена в {filename}")
            return

        except Exception as e:
            CustomMessageBox().show_information_box("Информация!", f"Ошибка при сохранении: {e}")
            return 

    # Утилиты
    def analyze_logs_in_batches(self, pathLog, batch_size=20):
        """Анализирует логи порциями по batch_size строк"""
        all_critical_events = []
        with open(pathLog, "r") as f:
            lines = f.readlines()   
        total_lines = len(lines)
        for i in range(0, total_lines, batch_size):
            batch = lines[i:i + batch_size]
            batch_text = ''.join(batch)
            print(f"Обработка пакета {i//batch_size + 1}/{(total_lines + batch_size - 1)//batch_size}")
            try:
                result = self.analyzer.analyze_logs_optimized(batch_text)
                if result and isinstance(result, dict) and "critical_events" in result:
                    for event in result["critical_events"]:
                        adjusted_event = event.copy()
                        adjusted_event["line_number"] = i + event["line_number"]
                        all_critical_events.append(adjusted_event)
                time.sleep(0.5)
            except Exception as e:
                print(f"Ошибка при обработке пакета {i//batch_size + 1}: {e}")
        return {"critical_events": all_critical_events}
    
    def set_row_color(self, row, color):
        """Устанавливает цвет фона для всей строки"""
        for col in range(self.tableLogs.columnCount()):
            item = self.tableLogs.item(row, col)
            item.setBackground(color)
    
    def ImportCsv(self, pathFile):
        """ Загрузка в таблтцу данными """        
        try:
            with open(pathFile, 'r', newline='', encoding='utf-8') as file:
                reader = csv.reader(file, delimiter='|', quotechar='"', quoting=csv.QUOTE_MINIMAL)
                data = list(reader)
                row_count = len(data)
                self.tableLogs.setColumnCount(4)
                self.tableLogs.setHorizontalHeaderLabels(["LogData", "Category", "Severity", "Recommendation"])
                self.tableLogs.setRowCount(row_count)
                for row_idx, row_data in enumerate(data):
                    self.tableLogs.setItem(row_idx, 0, QTableWidgetItem(row_data[0]))
                    self.tableLogs.setItem(row_idx, 1, QTableWidgetItem(row_data[1]))
                    self.tableLogs.setItem(row_idx, 2, QTableWidgetItem(row_data[2]))
                    self.tableLogs.setItem(row_idx, 3, QTableWidgetItem(row_data[3]))
                    try: color_hex = colors[(row_data[1], row_data[2])]
                    except KeyError: color_hex = "#FFFFFF"
                    self.set_row_color(row_idx, QColor(color_hex))
        except Exception as e:
            CustomMessageBox().show_warning_box("Ошибка!", f"Ошибка при загрузке файла: {e}")