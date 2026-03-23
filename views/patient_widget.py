from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, 
                             QPushButton, QTableWidget, QTableWidgetItem, QComboBox,
                             QSpinBox, QTextEdit, QDialog, QFormLayout, QMessageBox,
                             QHeaderView, QAbstractItemView, QGroupBox, QSplitter)
from PyQt5.QtCore import Qt, pyqtSignal
from PyQt5.QtGui import QFont


class PatientDialog(QDialog):
    def __init__(self, parent=None, patient_data=None):
        super().__init__(parent)
        self.patient_data = patient_data
        self.init_ui()
        
    def init_ui(self):
        title = '编辑病人信息' if self.patient_data else '添加病人信息'
        self.setWindowTitle(title)
        self.setMinimumWidth(500)
        
        layout = QVBoxLayout(self)
        
        form_layout = QFormLayout()
        
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText('请输入病人姓名')
        form_layout.addRow('姓名 *:', self.name_edit)
        
        self.gender_combo = QComboBox()
        self.gender_combo.addItems(['男', '女'])
        form_layout.addRow('性别:', self.gender_combo)
        
        self.age_spin = QSpinBox()
        self.age_spin.setRange(0, 150)
        self.age_spin.setValue(0)
        form_layout.addRow('年龄:', self.age_spin)
        
        self.phone_edit = QLineEdit()
        self.phone_edit.setPlaceholderText('请输入联系电话')
        form_layout.addRow('联系电话:', self.phone_edit)
        
        self.address_edit = QLineEdit()
        self.address_edit.setPlaceholderText('请输入家庭住址')
        form_layout.addRow('家庭住址:', self.address_edit)
        
        self.id_card_edit = QLineEdit()
        self.id_card_edit.setPlaceholderText('请输入身份证号')
        form_layout.addRow('身份证号:', self.id_card_edit)
        
        self.allergy_edit = QTextEdit()
        self.allergy_edit.setPlaceholderText('请输入过敏史')
        self.allergy_edit.setMaximumHeight(60)
        form_layout.addRow('过敏史:', self.allergy_edit)
        
        self.medical_history_edit = QTextEdit()
        self.medical_history_edit.setPlaceholderText('请输入既往病史')
        self.medical_history_edit.setMaximumHeight(60)
        form_layout.addRow('既往病史:', self.medical_history_edit)
        
        layout.addLayout(form_layout)
        
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        save_btn = QPushButton('保存')
        save_btn.setMinimumWidth(80)
        save_btn.clicked.connect(self.accept)
        
        cancel_btn = QPushButton('取消')
        cancel_btn.setMinimumWidth(80)
        cancel_btn.clicked.connect(self.reject)
        
        btn_layout.addWidget(save_btn)
        btn_layout.addWidget(cancel_btn)
        layout.addLayout(btn_layout)
        
        if self.patient_data:
            self.load_data()
    
    def load_data(self):
        self.name_edit.setText(self.patient_data['name'] or '')
        gender = self.patient_data['gender'] or '男'
        self.gender_combo.setCurrentText(gender)
        self.age_spin.setValue(self.patient_data['age'] or 0)
        self.phone_edit.setText(self.patient_data['phone'] or '')
        self.address_edit.setText(self.patient_data['address'] or '')
        self.id_card_edit.setText(self.patient_data['id_card'] or '')
        self.allergy_edit.setPlainText(self.patient_data['allergy_history'] or '')
        self.medical_history_edit.setPlainText(self.patient_data['medical_history'] or '')
    
    def get_data(self):
        return {
            'name': self.name_edit.text().strip(),
            'gender': self.gender_combo.currentText(),
            'age': self.age_spin.value(),
            'phone': self.phone_edit.text().strip(),
            'address': self.address_edit.text().strip(),
            'id_card': self.id_card_edit.text().strip(),
            'allergy_history': self.allergy_edit.toPlainText().strip(),
            'medical_history': self.medical_history_edit.toPlainText().strip()
        }
    
    def accept(self):
        if not self.name_edit.text().strip():
            QMessageBox.warning(self, '提示', '请输入病人姓名！')
            return
        super().accept()


class PatientWidget(QWidget):
    patient_selected = pyqtSignal(int)
    
    def __init__(self, patient_manager, parent=None):
        super().__init__(parent)
        self.patient_manager = patient_manager
        self.current_page = 1
        self.per_page = 20
        self.init_ui()
        self.load_data()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        
        toolbar = QHBoxLayout()
        
        search_label = QLabel('搜索:')
        toolbar.addWidget(search_label)
        
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText('输入姓名/电话/身份证号搜索')
        self.search_edit.setMinimumWidth(250)
        self.search_edit.returnPressed.connect(self.search_patients)
        toolbar.addWidget(self.search_edit)
        
        search_btn = QPushButton('搜索')
        search_btn.clicked.connect(self.search_patients)
        toolbar.addWidget(search_btn)
        
        reset_btn = QPushButton('重置')
        reset_btn.clicked.connect(self.reset_search)
        toolbar.addWidget(reset_btn)
        
        toolbar.addStretch()
        
        add_btn = QPushButton('添加病人')
        add_btn.clicked.connect(self.add_patient)
        toolbar.addWidget(add_btn)
        
        edit_btn = QPushButton('编辑')
        edit_btn.clicked.connect(self.edit_patient)
        toolbar.addWidget(edit_btn)
        
        delete_btn = QPushButton('删除')
        delete_btn.clicked.connect(self.delete_patient)
        toolbar.addWidget(delete_btn)
        
        view_visits_btn = QPushButton('查看就诊记录')
        view_visits_btn.clicked.connect(self.view_visits)
        toolbar.addWidget(view_visits_btn)
        
        layout.addLayout(toolbar)
        
        self.table = QTableWidget()
        self.table.setColumnCount(10)
        self.table.setHorizontalHeaderLabels([
            'ID', '姓名', '性别', '年龄', '联系电话', '家庭住址', 
            '身份证号', '过敏史', '既往病史', '创建时间'
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        self.table.doubleClicked.connect(self.on_table_double_click)
        
        layout.addWidget(self.table)
        
        page_layout = QHBoxLayout()
        page_layout.addStretch()
        
        self.prev_btn = QPushButton('上一页')
        self.prev_btn.clicked.connect(self.prev_page)
        page_layout.addWidget(self.prev_btn)
        
        self.page_label = QLabel('第 1 页')
        page_layout.addWidget(self.page_label)
        
        self.next_btn = QPushButton('下一页')
        self.next_btn.clicked.connect(self.next_page)
        page_layout.addWidget(self.next_btn)
        
        page_layout.addStretch()
        layout.addLayout(page_layout)
    
    def load_data(self):
        patients = self.patient_manager.get_patients_paginated(self.current_page, self.per_page)
        total = self.patient_manager.get_total_patients_count()
        
        self.table.setRowCount(len(patients))
        
        for row, patient in enumerate(patients):
            self.table.setItem(row, 0, QTableWidgetItem(str(patient['id'])))
            self.table.setItem(row, 1, QTableWidgetItem(patient['name'] or ''))
            self.table.setItem(row, 2, QTableWidgetItem(patient['gender'] or ''))
            self.table.setItem(row, 3, QTableWidgetItem(str(patient['age'] or '')))
            self.table.setItem(row, 4, QTableWidgetItem(patient['phone'] or ''))
            self.table.setItem(row, 5, QTableWidgetItem(patient['address'] or ''))
            self.table.setItem(row, 6, QTableWidgetItem(patient['id_card'] or ''))
            self.table.setItem(row, 7, QTableWidgetItem(patient['allergy_history'] or ''))
            self.table.setItem(row, 8, QTableWidgetItem(patient['medical_history'] or ''))
            self.table.setItem(row, 9, QTableWidgetItem(patient['created_at'] or ''))
        
        total_pages = (total + self.per_page - 1) // self.per_page
        self.page_label.setText(f'第 {self.current_page} / {total_pages} 页')
        self.prev_btn.setEnabled(self.current_page > 1)
        self.next_btn.setEnabled(self.current_page < total_pages)
    
    def search_patients(self):
        keyword = self.search_edit.text().strip()
        if keyword:
            patients = self.patient_manager.search_patients(keyword)
            self.table.setRowCount(len(patients))
            
            for row, patient in enumerate(patients):
                self.table.setItem(row, 0, QTableWidgetItem(str(patient['id'])))
                self.table.setItem(row, 1, QTableWidgetItem(patient['name'] or ''))
                self.table.setItem(row, 2, QTableWidgetItem(patient['gender'] or ''))
                self.table.setItem(row, 3, QTableWidgetItem(str(patient['age'] or '')))
                self.table.setItem(row, 4, QTableWidgetItem(patient['phone'] or ''))
                self.table.setItem(row, 5, QTableWidgetItem(patient['address'] or ''))
                self.table.setItem(row, 6, QTableWidgetItem(patient['id_card'] or ''))
                self.table.setItem(row, 7, QTableWidgetItem(patient['allergy_history'] or ''))
                self.table.setItem(row, 8, QTableWidgetItem(patient['medical_history'] or ''))
                self.table.setItem(row, 9, QTableWidgetItem(patient['created_at'] or ''))
            
            self.page_label.setText(f'搜索结果: {len(patients)} 条')
            self.prev_btn.setEnabled(False)
            self.next_btn.setEnabled(False)
        else:
            self.load_data()
    
    def reset_search(self):
        self.search_edit.clear()
        self.current_page = 1
        self.load_data()
    
    def prev_page(self):
        if self.current_page > 1:
            self.current_page -= 1
            self.load_data()
    
    def next_page(self):
        self.current_page += 1
        self.load_data()
    
    def get_selected_patient_id(self):
        selected_rows = self.table.selectedItems()
        if selected_rows:
            row = selected_rows[0].row()
            id_item = self.table.item(row, 0)
            if id_item:
                return int(id_item.text())
        return None
    
    def add_patient(self):
        dialog = PatientDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            data = dialog.get_data()
            try:
                self.patient_manager.add_patient(**data)
                self.load_data()
                QMessageBox.information(self, '成功', '病人信息添加成功！')
            except Exception as e:
                QMessageBox.critical(self, '错误', f'添加失败: {str(e)}')
    
    def edit_patient(self):
        patient_id = self.get_selected_patient_id()
        if not patient_id:
            QMessageBox.warning(self, '提示', '请先选择要编辑的病人！')
            return
        
        patient_data = self.patient_manager.get_patient_by_id(patient_id)
        if patient_data:
            dialog = PatientDialog(self, dict(patient_data))
            if dialog.exec_() == QDialog.Accepted:
                data = dialog.get_data()
                try:
                    self.patient_manager.update_patient(patient_id, **data)
                    self.load_data()
                    QMessageBox.information(self, '成功', '病人信息更新成功！')
                except Exception as e:
                    QMessageBox.critical(self, '错误', f'更新失败: {str(e)}')
    
    def delete_patient(self):
        patient_id = self.get_selected_patient_id()
        if not patient_id:
            QMessageBox.warning(self, '提示', '请先选择要删除的病人！')
            return
        
        reply = QMessageBox.question(
            self, '确认删除', 
            '确定要删除该病人信息吗？\n此操作不可恢复！',
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            try:
                self.patient_manager.delete_patient(patient_id)
                self.load_data()
                QMessageBox.information(self, '成功', '病人信息删除成功！')
            except Exception as e:
                QMessageBox.critical(self, '错误', f'删除失败: {str(e)}')
    
    def view_visits(self):
        patient_id = self.get_selected_patient_id()
        if patient_id:
            self.patient_selected.emit(patient_id)
        else:
            QMessageBox.warning(self, '提示', '请先选择一个病人！')
    
    def on_table_double_click(self):
        self.edit_patient()
