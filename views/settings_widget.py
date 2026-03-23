from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, 
                             QPushButton, QMessageBox, QFormLayout, QFileDialog,
                             QGroupBox, QTextEdit)
from PyQt5.QtCore import Qt
import os
import shutil


class SettingsWidget(QWidget):
    def __init__(self, settings_manager, parent=None):
        super().__init__(parent)
        self.settings_manager = settings_manager
        self.init_ui()
        self.load_settings()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        
        info_group = QGroupBox('医生信息设置')
        info_layout = QFormLayout()
        
        self.doctor_name_edit = QLineEdit()
        self.doctor_name_edit.setPlaceholderText('请输入医生姓名')
        info_layout.addRow('医生姓名:', self.doctor_name_edit)
        
        self.clinic_name_edit = QLineEdit()
        self.clinic_name_edit.setPlaceholderText('请输入诊所名称')
        info_layout.addRow('诊所名称:', self.clinic_name_edit)
        
        self.contact_phone_edit = QLineEdit()
        self.contact_phone_edit.setPlaceholderText('请输入联系电话')
        info_layout.addRow('联系电话:', self.contact_phone_edit)
        
        info_group.setLayout(info_layout)
        layout.addWidget(info_group)
        
        data_path_group = QGroupBox('数据存储路径设置')
        data_path_layout = QVBoxLayout()
        
        data_path_hint = QLabel('提示: 修改数据路径后需要重启程序才能生效')
        data_path_hint.setStyleSheet('color: gray;')
        data_path_layout.addWidget(data_path_hint)
        
        data_path_input_layout = QHBoxLayout()
        data_path_input_layout.addWidget(QLabel('数据路径:'))
        
        self.data_path_edit = QLineEdit()
        self.data_path_edit.setPlaceholderText('默认保存在用户目录下的PatientMgmt文件夹')
        self.data_path_edit.setReadOnly(True)
        data_path_input_layout.addWidget(self.data_path_edit)
        
        browse_data_btn = QPushButton('浏览...')
        browse_data_btn.clicked.connect(self.browse_data_path)
        data_path_input_layout.addWidget(browse_data_btn)
        
        reset_data_btn = QPushButton('恢复默认')
        reset_data_btn.clicked.connect(self.reset_data_path)
        data_path_input_layout.addWidget(reset_data_btn)
        
        data_path_layout.addLayout(data_path_input_layout)
        data_path_group.setLayout(data_path_layout)
        layout.addWidget(data_path_group)
        
        backup_group = QGroupBox('数据备份设置')
        backup_layout = QVBoxLayout()
        
        path_layout = QHBoxLayout()
        path_layout.addWidget(QLabel('备份路径:'))
        
        self.backup_path_edit = QLineEdit()
        self.backup_path_edit.setPlaceholderText('请选择备份路径')
        path_layout.addWidget(self.backup_path_edit)
        
        browse_btn = QPushButton('浏览...')
        browse_btn.clicked.connect(self.browse_backup_path)
        path_layout.addWidget(browse_btn)
        
        backup_layout.addLayout(path_layout)
        
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        backup_now_btn = QPushButton('立即备份')
        backup_now_btn.clicked.connect(self.backup_now)
        btn_layout.addWidget(backup_now_btn)
        
        restore_btn = QPushButton('恢复数据')
        restore_btn.clicked.connect(self.restore_data)
        btn_layout.addWidget(restore_btn)
        
        btn_layout.addStretch()
        backup_layout.addLayout(btn_layout)
        
        backup_group.setLayout(backup_layout)
        layout.addWidget(backup_group)
        
        backup_list_group = QGroupBox('备份文件列表')
        backup_list_layout = QVBoxLayout()
        
        self.backup_list = QTextEdit()
        self.backup_list.setReadOnly(True)
        self.backup_list.setMaximumHeight(200)
        backup_list_layout.addWidget(self.backup_list)
        
        refresh_btn = QPushButton('刷新列表')
        refresh_btn.clicked.connect(self.refresh_backup_list)
        backup_list_layout.addWidget(refresh_btn)
        
        backup_list_group.setLayout(backup_list_layout)
        layout.addWidget(backup_list_group)
        
        layout.addStretch()
        
        save_layout = QHBoxLayout()
        save_layout.addStretch()
        
        save_btn = QPushButton('保存设置')
        save_btn.setMinimumWidth(120)
        save_btn.clicked.connect(self.save_settings)
        save_layout.addWidget(save_btn)
        
        layout.addLayout(save_layout)
        
        self.refresh_backup_list()
    
    def load_settings(self):
        settings = self.settings_manager.get_settings()
        if settings:
            # 将sqlite3.Row转换为字典
            settings_dict = dict(settings)
            self.doctor_name_edit.setText(settings_dict.get('doctor_name') or '')
            self.clinic_name_edit.setText(settings_dict.get('clinic_name') or '')
            self.contact_phone_edit.setText(settings_dict.get('contact_phone') or '')
            self.backup_path_edit.setText(settings_dict.get('backup_path') or '')
            self.data_path_edit.setText(settings_dict.get('data_path') or '')
    
    def save_settings(self):
        try:
            self.settings_manager.update_settings(
                doctor_name=self.doctor_name_edit.text().strip(),
                clinic_name=self.clinic_name_edit.text().strip(),
                contact_phone=self.contact_phone_edit.text().strip(),
                backup_path=self.backup_path_edit.text().strip(),
                data_path=self.data_path_edit.text().strip()
            )
            QMessageBox.information(self, '成功', '设置保存成功！\n注意：如果修改了数据路径，请重启程序以应用更改。')
        except Exception as e:
            QMessageBox.critical(self, '错误', f'保存失败: {str(e)}')
    
    def browse_backup_path(self):
        path = QFileDialog.getExistingDirectory(self, '选择备份路径')
        if path:
            self.backup_path_edit.setText(path)
    
    def backup_now(self):
        backup_path = self.backup_path_edit.text().strip()
        try:
            backup_file = self.settings_manager.backup_database(backup_path)
            if backup_file:
                QMessageBox.information(self, '成功', f'备份成功！\n备份文件: {backup_file}')
                self.refresh_backup_list()
            else:
                QMessageBox.warning(self, '警告', '备份失败，请检查数据库文件是否存在')
        except Exception as e:
            QMessageBox.critical(self, '错误', f'备份失败: {str(e)}')
    
    def restore_data(self):
        backup_path = self.backup_path_edit.text().strip()
        if not backup_path:
            QMessageBox.warning(self, '提示', '请先设置备份路径')
            return
        
        backup_file, _ = QFileDialog.getOpenFileName(
            self, '选择备份文件', 
            backup_path, 
            '数据库文件 (*.db)'
        )
        
        if backup_file:
            reply = QMessageBox.question(
                self, '确认恢复', 
                '恢复数据将覆盖当前数据库！\n确定要继续吗？',
                QMessageBox.Yes | QMessageBox.No, QMessageBox.No
            )
            
            if reply == QMessageBox.Yes:
                try:
                    if self.settings_manager.restore_database(backup_file):
                        QMessageBox.information(self, '成功', '数据恢复成功！\n请重启程序以应用更改')
                    else:
                        QMessageBox.warning(self, '警告', '恢复失败，请检查备份文件')
                except Exception as e:
                    QMessageBox.critical(self, '错误', f'恢复失败: {str(e)}')
    
    def refresh_backup_list(self):
        backup_path = self.backup_path_edit.text().strip()
        if not backup_path:
            backup_path = None
        
        try:
            files = self.settings_manager.get_backup_files(backup_path)
            
            if files:
                text = ''
                for i, f in enumerate(files, 1):
                    text += f"{i}. {f['name']}\n"
                    text += f"   时间: {f['date'].strftime('%Y-%m-%d %H:%M:%S')}\n"
                    text += f"   路径: {f['path']}\n\n"
                self.backup_list.setText(text)
            else:
                self.backup_list.setText('暂无备份文件')
        except Exception as e:
            self.backup_list.setText(f'获取备份列表失败: {str(e)}')
    
    def browse_data_path(self):
        path = QFileDialog.getExistingDirectory(self, '选择数据存储路径')
        if path:
            db_file = os.path.join(path, 'patient_mgmt.db')
            if os.path.exists(db_file):
                reply = QMessageBox.question(
                    self, '确认', 
                    f'该路径已存在数据库文件，是否使用此路径？\n路径: {db_file}',
                    QMessageBox.Yes | QMessageBox.No, QMessageBox.No
                )
                if reply == QMessageBox.No:
                    return
            self.data_path_edit.setText(path)
    
    def reset_data_path(self):
        self.data_path_edit.clear()
        QMessageBox.information(self, '提示', '已恢复默认路径，保存后重启程序生效')
