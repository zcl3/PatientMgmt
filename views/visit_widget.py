from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, 
                             QPushButton, QTableWidget, QTableWidgetItem, QComboBox,
                             QSpinBox, QTextEdit, QDialog, QFormLayout, QMessageBox,
                             QHeaderView, QAbstractItemView, QDateTimeEdit, QGroupBox,
                             QDialogButtonBox)
from PyQt5.QtCore import Qt, pyqtSignal, QDateTime
from PyQt5.QtGui import QFont


class VisitDialog(QDialog):
    def __init__(self, parent=None, visit_data=None, patients=None):
        super().__init__(parent)
        self.visit_data = visit_data
        self.patients = patients
        self.init_ui()
        
    def init_ui(self):
        title = '编辑就诊记录' if self.visit_data else '添加就诊记录'
        self.setWindowTitle(title)
        self.setMinimumWidth(600)
        
        layout = QVBoxLayout(self)
        
        form_layout = QFormLayout()
        
        self.patient_combo = QComboBox()
        for p in self.patients:
            self.patient_combo.addItem(f"{p['name']} (ID:{p['id']})", p['id'])
        form_layout.addRow('病人 *:', self.patient_combo)
        
        self.visit_date_edit = QDateTimeEdit()
        self.visit_date_edit.setDateTime(QDateTime.currentDateTime())
        self.visit_date_edit.setCalendarPopup(True)
        form_layout.addRow('就诊日期:', self.visit_date_edit)
        
        self.symptoms_edit = QTextEdit()
        self.symptoms_edit.setPlaceholderText('请输入主诉症状')
        self.symptoms_edit.setMaximumHeight(60)
        form_layout.addRow('主诉症状:', self.symptoms_edit)
        
        self.diagnosis_edit = QTextEdit()
        self.diagnosis_edit.setPlaceholderText('请输入诊断结果')
        self.diagnosis_edit.setMaximumHeight(60)
        form_layout.addRow('诊断结果:', self.diagnosis_edit)
        
        self.treatment_edit = QTextEdit()
        self.treatment_edit.setPlaceholderText('请输入治疗方案')
        self.treatment_edit.setMaximumHeight(60)
        form_layout.addRow('治疗方案:', self.treatment_edit)
        
        self.prescription_edit = QTextEdit()
        self.prescription_edit.setPlaceholderText('请输入处方')
        self.prescription_edit.setMaximumHeight(80)
        form_layout.addRow('处方:', self.prescription_edit)
        
        self.advice_edit = QTextEdit()
        self.advice_edit.setPlaceholderText('请输入医嘱')
        self.advice_edit.setMaximumHeight(60)
        form_layout.addRow('医嘱:', self.advice_edit)
        
        layout.addLayout(form_layout)
        
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        btn_layout.addWidget(buttons)
        
        layout.addLayout(btn_layout)
        
        if self.visit_data:
            self.load_data()
    
    def load_data(self):
        patient_id = self.visit_data['patient_id']
        for i in range(self.patient_combo.count()):
            if self.patient_combo.itemData(i) == patient_id:
                self.patient_combo.setCurrentIndex(i)
                break
        
        visit_date = self.visit_data.get('visit_date', '')
        if visit_date:
            self.visit_date_edit.setDateTime(QDateTime.fromString(visit_date, 'YYYY-MM-DD HH:MM:SS'))
        
        self.symptoms_edit.setPlainText(self.visit_data['symptoms'] or '')
        self.diagnosis_edit.setPlainText(self.visit_data['diagnosis'] or '')
        self.treatment_edit.setPlainText(self.visit_data['treatment'] or '')
        self.prescription_edit.setPlainText(self.visit_data['prescription'] or '')
        self.advice_edit.setPlainText(self.visit_data['advice'] or '')
    
    def get_data(self):
        return {
            'patient_id': self.patient_combo.currentData(),
            'visit_date': self.visit_date_edit.dateTime().toString('yyyy-MM-dd HH:mm:ss'),
            'symptoms': self.symptoms_edit.toPlainText().strip(),
            'diagnosis': self.diagnosis_edit.toPlainText().strip(),
            'treatment': self.treatment_edit.toPlainText().strip(),
            'prescription': self.prescription_edit.toPlainText().strip(),
            'advice': self.advice_edit.toPlainText().strip()
        }
    
    def accept(self):
        if self.patient_combo.currentIndex() < 0:
            QMessageBox.warning(self, '提示', '请选择病人！')
            return
        super().accept()


class VisitWidget(QWidget):
    def __init__(self, visit_manager, patient_manager, parent=None):
        super().__init__(parent)
        self.visit_manager = visit_manager
        self.patient_manager = patient_manager
        self.selected_patient_id = None
        self.init_ui()
        self.load_data()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        
        toolbar = QHBoxLayout()
        
        patient_group = QGroupBox('按病人筛选')
        patient_layout = QHBoxLayout()
        
        self.patient_combo = QComboBox()
        self.patient_combo.addItem('全部病人', None)
        patient_layout.addWidget(self.patient_combo)
        
        filter_btn = QPushButton('筛选')
        filter_btn.clicked.connect(self.filter_by_patient)
        patient_layout.addWidget(filter_btn)
        
        patient_group.setLayout(patient_layout)
        toolbar.addWidget(patient_group)
        
        toolbar.addStretch()
        
        search_label = QLabel('搜索:')
        toolbar.addWidget(search_label)
        
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText('输入病人姓名/诊断/症状搜索')
        self.search_edit.setMinimumWidth(200)
        self.search_edit.returnPressed.connect(self.search_visits)
        toolbar.addWidget(self.search_edit)
        
        search_btn = QPushButton('搜索')
        search_btn.clicked.connect(self.search_visits)
        toolbar.addWidget(search_btn)
        
        add_btn = QPushButton('添加就诊记录')
        add_btn.clicked.connect(self.add_visit)
        toolbar.addWidget(add_btn)
        
        edit_btn = QPushButton('编辑')
        edit_btn.clicked.connect(self.edit_visit)
        toolbar.addWidget(edit_btn)
        
        delete_btn = QPushButton('删除')
        delete_btn.clicked.connect(self.delete_visit)
        toolbar.addWidget(delete_btn)
        
        view_detail_btn = QPushButton('查看详情')
        view_detail_btn.clicked.connect(self.view_visit_detail)
        toolbar.addWidget(view_detail_btn)
        
        layout.addLayout(toolbar)
        
        self.table = QTableWidget()
        self.table.setColumnCount(9)
        self.table.setHorizontalHeaderLabels([
            'ID', '病人姓名', '就诊日期', '主诉症状', '诊断结果', 
            '治疗方案', '处方', '医嘱', '创建时间'
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        
        layout.addWidget(self.table)
        
        self.load_patients()
    
    def load_patients(self):
        patients = self.patient_manager.get_all_patients()
        self.patient_combo.clear()
        self.patient_combo.addItem('全部病人', None)
        for p in patients:
            self.patient_combo.addItem(f"{p['name']} (ID:{p['id']})", p['id'])
    
    def load_data(self):
        visits = self.visit_manager.get_all_visits()
        self.update_table(visits)
    
    def update_table(self, visits):
        self.table.setRowCount(len(visits))
        
        for row, visit in enumerate(visits):
            self.table.setItem(row, 0, QTableWidgetItem(str(visit['id'])))
            self.table.setItem(row, 1, QTableWidgetItem(visit.get('patient_name', '')))
            self.table.setItem(row, 2, QTableWidgetItem(visit.get('visit_date', '')))
            self.table.setItem(row, 3, QTableWidgetItem(visit['symptoms'] or ''))
            self.table.setItem(row, 4, QTableWidgetItem(visit['diagnosis'] or ''))
            self.table.setItem(row, 5, QTableWidgetItem(visit['treatment'] or ''))
            self.table.setItem(row, 6, QTableWidgetItem(visit['prescription'] or ''))
            self.table.setItem(row, 7, QTableWidgetItem(visit['advice'] or ''))
            self.table.setItem(row, 8, QTableWidgetItem(visit['created_at'] or ''))
    
    def filter_by_patient(self):
        patient_id = self.patient_combo.currentData()
        if patient_id:
            visits = self.visit_manager.get_visits_by_patient(patient_id)
            self.update_table(visits)
        else:
            self.load_data()
    
    def search_visits(self):
        keyword = self.search_edit.text().strip()
        if keyword:
            visits = self.visit_manager.search_visits(keyword)
            self.update_table(visits)
        else:
            self.load_data()
    
    def get_selected_visit_id(self):
        selected_rows = self.table.selectedItems()
        if selected_rows:
            row = selected_rows[0].row()
            id_item = self.table.item(row, 0)
            if id_item:
                return int(id_item.text())
        return None
    
    def add_visit(self):
        patients = self.patient_manager.get_all_patients()
        if not patients:
            QMessageBox.warning(self, '提示', '请先添加病人信息！')
            return
        
        dialog = VisitDialog(self, patients=patients)
        if dialog.exec_() == QDialog.Accepted:
            data = dialog.get_data()
            try:
                self.visit_manager.add_visit(**data)
                self.load_data()
                QMessageBox.information(self, '成功', '就诊记录添加成功！')
            except Exception as e:
                QMessageBox.critical(self, '错误', f'添加失败: {str(e)}')
    
    def edit_visit(self):
        visit_id = self.get_selected_visit_id()
        if not visit_id:
            QMessageBox.warning(self, '提示', '请先选择要编辑的就诊记录！')
            return
        
        visit_data = self.visit_manager.get_visit_by_id(visit_id)
        patients = self.patient_manager.get_all_patients()
        
        if visit_data:
            dialog = VisitDialog(self, visit_data=dict(visit_data), patients=patients)
            if dialog.exec_() == QDialog.Accepted:
                data = dialog.get_data()
                try:
                    self.visit_manager.update_visit(visit_id, **data)
                    self.load_data()
                    QMessageBox.information(self, '成功', '就诊记录更新成功！')
                except Exception as e:
                    QMessageBox.critical(self, '错误', f'更新失败: {str(e)}')
    
    def delete_visit(self):
        visit_id = self.get_selected_visit_id()
        if not visit_id:
            QMessageBox.warning(self, '提示', '请先选择要删除的就诊记录！')
            return
        
        reply = QMessageBox.question(
            self, '确认删除', 
            '确定要删除该就诊记录吗？\n此操作不可恢复！',
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            try:
                self.visit_manager.delete_visit(visit_id)
                self.load_data()
                QMessageBox.information(self, '成功', '就诊记录删除成功！')
            except Exception as e:
                QMessageBox.critical(self, '错误', f'删除失败: {str(e)}')
    
    def view_visit_detail(self):
        visit_id = self.get_selected_visit_id()
        if not visit_id:
            QMessageBox.warning(self, '提示', '请先选择要查看的就诊记录！')
            return
        
        visit_data = self.visit_manager.get_visit_by_id(visit_id)
        if visit_data:
            detail = f"""
病人姓名: {visit_data.get('patient_name', '')}
就诊日期: {visit_data.get('visit_date', '')}
性别: {visit_data.get('gender', '')}
年龄: {visit_data.get('age', '')}
联系电话: {visit_data.get('phone', '')}

主诉症状:
{visit_data['symptoms'] or '无'}

诊断结果:
{visit_data['diagnosis'] or '无'}

治疗方案:
{visit_data['treatment'] or '无'}

处方:
{visit_data['prescription'] or '无'}

医嘱:
{visit_data['advice'] or '无'}
            """
            QMessageBox.information(self, '就诊详情', detail.strip())
    
    def set_patient_filter(self, patient_id):
        self.selected_patient_id = patient_id
        for i in range(self.patient_combo.count()):
            if self.patient_combo.itemData(i) == patient_id:
                self.patient_combo.setCurrentIndex(i)
                break
        self.filter_by_patient()
