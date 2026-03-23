from PyQt5.QtWidgets import (QMainWindow, QTabWidget, QWidget, QVBoxLayout, 
                             QMessageBox, QStatusBar)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont, QIcon
import os

from database import DatabaseManager
from models import PatientManager, VisitManager, MedicineManager, SettingsManager
from views import PatientWidget, VisitWidget, MedicineWidget, SettingsWidget


class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.init_db_path()
        self.db_manager = DatabaseManager(self.db_path)
        self.init_managers()
        self.init_ui()
    
    def init_db_path(self):
        # 先使用默认路径创建临时连接，读取设置
        default_path = os.path.join(os.path.expanduser('~'), 'PatientMgmt')
        if not os.path.exists(default_path):
            os.makedirs(default_path)
        temp_db_path = os.path.join(default_path, 'patient_mgmt.db')
        
        # 尝试读取自定义数据路径
        self.db_path = temp_db_path
        try:
            if os.path.exists(temp_db_path):
                import sqlite3
                conn = sqlite3.connect(temp_db_path)
                conn.row_factory = sqlite3.Row
                cursor = conn.cursor()
                cursor.execute('SELECT data_path FROM settings WHERE id=1')
                result = cursor.fetchone()
                if result and result['data_path']:
                    custom_path = result['data_path']
                    custom_db = os.path.join(custom_path, 'patient_mgmt.db')
                    # 如果自定义路径已存在数据库，或者目录可写，则使用自定义路径
                    if os.path.exists(custom_db) or os.path.exists(custom_path):
                        self.db_path = custom_db
                conn.close()
        except Exception:
            pass
    
    def init_managers(self):
        self.patient_manager = PatientManager(self.db_manager)
        self.visit_manager = VisitManager(self.db_manager)
        self.medicine_manager = MedicineManager(self.db_manager)
        self.settings_manager = SettingsManager(self.db_manager)
    
    def init_ui(self):
        self.setWindowTitle('病人信息管理系统')
        self.setMinimumSize(1200, 800)
        
        central_widget = QWidget()
        self.setCentralWidget(central_widget)
        
        layout = QVBoxLayout(central_widget)
        layout.setContentsMargins(10, 10, 10, 10)
        
        self.tab_widget = QTabWidget()
        self.tab_widget.setFont(QFont('Microsoft YaHei', 10))
        
        self.patient_widget = PatientWidget(self.patient_manager)
        self.tab_widget.addTab(self.patient_widget, '病人管理')
        
        self.visit_widget = VisitWidget(self.visit_manager, self.patient_manager)
        self.tab_widget.addTab(self.visit_widget, '就诊记录')
        
        self.medicine_widget = MedicineWidget(self.medicine_manager)
        self.tab_widget.addTab(self.medicine_widget, '药品管理')
        
        self.settings_widget = SettingsWidget(self.settings_manager)
        self.tab_widget.addTab(self.settings_widget, '系统设置')
        
        layout.addWidget(self.tab_widget)
        
        self.patient_widget.patient_selected.connect(self.on_patient_selected)
        
        self.statusBar = QStatusBar()
        self.setStatusBar(self.statusBar)
        self.statusBar.showMessage('就绪')
        
        self.check_alerts()
    
    def on_patient_selected(self, patient_id):
        self.tab_widget.setCurrentIndex(1)
        self.visit_widget.set_patient_filter(patient_id)
    
    def check_alerts(self):
        low_stock = self.medicine_manager.get_low_stock_medicines()
        expired = self.medicine_manager.get_expired_medicines()
        
        alerts = []
        if low_stock:
            alerts.append(f'低库存药品: {len(low_stock)}种')
        if expired:
            alerts.append(f'已过期药品: {len(expired)}种')
        
        if alerts:
            self.statusBar.showMessage(' | '.join(alerts))
    
    def closeEvent(self, event):
        reply = QMessageBox.question(
            self, '确认退出',
            '确定要退出程序吗？',
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            self.db_manager.close()
            event.accept()
        else:
            event.ignore()
