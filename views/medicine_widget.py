from PyQt5.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel, QLineEdit, 
                             QPushButton, QTableWidget, QTableWidgetItem, QComboBox,
                             QSpinBox, QTextEdit, QDialog, QFormLayout, QMessageBox,
                             QHeaderView, QAbstractItemView, QDoubleSpinBox, QDateEdit,
                             QGroupBox, QDialogButtonBox)
from PyQt5.QtCore import Qt, pyqtSignal, QDate
from PyQt5.QtGui import QFont, QColor


class MedicineDialog(QDialog):
    def __init__(self, parent=None, medicine_data=None):
        super().__init__(parent)
        self.medicine_data = medicine_data
        self.init_ui()
        
    def init_ui(self):
        title = '编辑药品信息' if self.medicine_data else '添加药品信息'
        self.setWindowTitle(title)
        self.setMinimumWidth(500)
        
        layout = QVBoxLayout(self)
        
        form_layout = QFormLayout()
        
        self.name_edit = QLineEdit()
        self.name_edit.setPlaceholderText('请输入药品名称')
        form_layout.addRow('药品名称 *:', self.name_edit)
        
        self.specification_edit = QLineEdit()
        self.specification_edit.setPlaceholderText('如: 0.5g*12片')
        form_layout.addRow('规格:', self.specification_edit)
        
        self.unit_edit = QLineEdit()
        self.unit_edit.setPlaceholderText('如: 盒、瓶')
        form_layout.addRow('单位:', self.unit_edit)
        
        self.stock_spin = QSpinBox()
        self.stock_spin.setRange(0, 999999)
        self.stock_spin.setValue(0)
        form_layout.addRow('库存数量:', self.stock_spin)
        
        self.purchase_price_spin = QDoubleSpinBox()
        self.purchase_price_spin.setRange(0, 999999.99)
        self.purchase_price_spin.setDecimals(2)
        form_layout.addRow('进价:', self.purchase_price_spin)
        
        self.selling_price_spin = QDoubleSpinBox()
        self.selling_price_spin.setRange(0, 999999.99)
        self.selling_price_spin.setDecimals(2)
        form_layout.addRow('售价:', self.selling_price_spin)
        
        self.production_date_edit = QDateEdit()
        self.production_date_edit.setDate(QDate.currentDate())
        self.production_date_edit.setCalendarPopup(True)
        form_layout.addRow('生产日期:', self.production_date_edit)
        
        self.expiry_date_edit = QDateEdit()
        self.expiry_date_edit.setDate(QDate.currentDate().addYears(2))
        self.expiry_date_edit.setCalendarPopup(True)
        form_layout.addRow('有效期至:', self.expiry_date_edit)
        
        self.manufacturer_edit = QLineEdit()
        self.manufacturer_edit.setPlaceholderText('请输入生产厂家')
        form_layout.addRow('生产厂家:', self.manufacturer_edit)
        
        self.warning_threshold_spin = QSpinBox()
        self.warning_threshold_spin.setRange(0, 999999)
        self.warning_threshold_spin.setValue(10)
        form_layout.addRow('库存预警阈值:', self.warning_threshold_spin)
        
        layout.addLayout(form_layout)
        
        btn_layout = QHBoxLayout()
        btn_layout.addStretch()
        
        buttons = QDialogButtonBox(QDialogButtonBox.Ok | QDialogButtonBox.Cancel)
        buttons.accepted.connect(self.accept)
        buttons.rejected.connect(self.reject)
        btn_layout.addWidget(buttons)
        
        layout.addLayout(btn_layout)
        
        if self.medicine_data:
            self.load_data()
    
    def load_data(self):
        self.name_edit.setText(self.medicine_data['name'] or '')
        self.specification_edit.setText(self.medicine_data['specification'] or '')
        self.unit_edit.setText(self.medicine_data['unit'] or '')
        self.stock_spin.setValue(self.medicine_data['stock'] or 0)
        self.purchase_price_spin.setValue(self.medicine_data['purchase_price'] or 0)
        self.selling_price_spin.setValue(self.medicine_data['selling_price'] or 0)
        
        production_date = self.medicine_data.get('production_date', '')
        if production_date:
            self.production_date_edit.setDate(QDate.fromString(production_date, 'yyyy-MM-dd'))
        
        expiry_date = self.medicine_data.get('expiry_date', '')
        if expiry_date:
            self.expiry_date_edit.setDate(QDate.fromString(expiry_date, 'yyyy-MM-dd'))
        
        self.manufacturer_edit.setText(self.medicine_data['manufacturer'] or '')
        self.warning_threshold_spin.setValue(self.medicine_data['warning_threshold'] or 10)
    
    def get_data(self):
        return {
            'name': self.name_edit.text().strip(),
            'specification': self.specification_edit.text().strip(),
            'unit': self.unit_edit.text().strip(),
            'stock': self.stock_spin.value(),
            'purchase_price': self.purchase_price_spin.value(),
            'selling_price': self.selling_price_spin.value(),
            'production_date': self.production_date_edit.date().toString('yyyy-MM-dd'),
            'expiry_date': self.expiry_date_edit.date().toString('yyyy-MM-dd'),
            'manufacturer': self.manufacturer_edit.text().strip(),
            'warning_threshold': self.warning_threshold_spin.value()
        }
    
    def accept(self):
        if not self.name_edit.text().strip():
            QMessageBox.warning(self, '提示', '请输入药品名称！')
            return
        super().accept()


class MedicineWidget(QWidget):
    def __init__(self, medicine_manager, parent=None):
        super().__init__(parent)
        self.medicine_manager = medicine_manager
        self.init_ui()
        self.load_data()
    
    def init_ui(self):
        layout = QVBoxLayout(self)
        
        alert_group = QGroupBox('库存预警')
        alert_layout = QHBoxLayout()
        
        self.low_stock_label = QLabel('低库存药品: 0 种')
        alert_layout.addWidget(self.low_stock_label)
        
        self.expiring_label = QLabel('即将过期药品: 0 种')
        alert_layout.addWidget(self.expiring_label)
        
        self.expired_label = QLabel('已过期药品: 0 种')
        alert_layout.addWidget(self.expired_label)
        
        check_btn = QPushButton('检查库存')
        check_btn.clicked.connect(self.check_stock)
        alert_layout.addWidget(check_btn)
        
        alert_group.setLayout(alert_layout)
        layout.addWidget(alert_group)
        
        toolbar = QHBoxLayout()
        
        search_label = QLabel('搜索:')
        toolbar.addWidget(search_label)
        
        self.search_edit = QLineEdit()
        self.search_edit.setPlaceholderText('输入药品名称/厂家搜索')
        self.search_edit.setMinimumWidth(200)
        self.search_edit.returnPressed.connect(self.search_medicines)
        toolbar.addWidget(self.search_edit)
        
        search_btn = QPushButton('搜索')
        search_btn.clicked.connect(self.search_medicines)
        toolbar.addWidget(search_btn)
        
        toolbar.addStretch()
        
        add_btn = QPushButton('添加药品')
        add_btn.clicked.connect(self.add_medicine)
        toolbar.addWidget(add_btn)
        
        edit_btn = QPushButton('编辑')
        edit_btn.clicked.connect(self.edit_medicine)
        toolbar.addWidget(edit_btn)
        
        delete_btn = QPushButton('删除')
        delete_btn.clicked.connect(self.delete_medicine)
        toolbar.addWidget(delete_btn)
        
        stock_in_btn = QPushButton('入库')
        stock_in_btn.clicked.connect(self.stock_in)
        toolbar.addWidget(stock_in_btn)
        
        stock_out_btn = QPushButton('出库')
        stock_out_btn.clicked.connect(self.stock_out)
        toolbar.addWidget(stock_out_btn)
        
        layout.addLayout(toolbar)
        
        self.table = QTableWidget()
        self.table.setColumnCount(11)
        self.table.setHorizontalHeaderLabels([
            'ID', '药品名称', '规格', '单位', '库存', '进价', '售价',
            '生产日期', '有效期至', '生产厂家', '状态'
        ])
        self.table.horizontalHeader().setSectionResizeMode(QHeaderView.Stretch)
        self.table.setSelectionBehavior(QAbstractItemView.SelectRows)
        self.table.setSelectionMode(QAbstractItemView.SingleSelection)
        self.table.setEditTriggers(QAbstractItemView.NoEditTriggers)
        
        layout.addWidget(self.table)
        
        self.check_stock()
    
    def load_data(self):
        medicines = self.medicine_manager.get_all_medicines()
        self.update_table(medicines)
    
    def update_table(self, medicines):
        self.table.setRowCount(len(medicines))
        today = QDate.currentDate().toString('yyyy-MM-dd')
        
        for row, medicine in enumerate(medicines):
            self.table.setItem(row, 0, QTableWidgetItem(str(medicine['id'])))
            self.table.setItem(row, 1, QTableWidgetItem(medicine['name'] or ''))
            self.table.setItem(row, 2, QTableWidgetItem(medicine['specification'] or ''))
            self.table.setItem(row, 3, QTableWidgetItem(medicine['unit'] or ''))
            
            stock_item = QTableWidgetItem(str(medicine['stock'] or 0))
            if medicine['stock'] <= medicine['warning_threshold']:
                stock_item.setBackground(QColor(255, 200, 200))
            self.table.setItem(row, 4, stock_item)
            
            self.table.setItem(row, 5, QTableWidgetItem(f"{medicine['purchase_price'] or 0:.2f}"))
            self.table.setItem(row, 6, QTableWidgetItem(f"{medicine['selling_price'] or 0:.2f}"))
            self.table.setItem(row, 7, QTableWidgetItem(medicine['production_date'] or ''))
            
            expiry_item = QTableWidgetItem(medicine['expiry_date'] or '')
            if medicine['expiry_date'] and medicine['expiry_date'] < today:
                expiry_item.setBackground(QColor(255, 100, 100))
            self.table.setItem(row, 8, expiry_item)
            
            self.table.setItem(row, 9, QTableWidgetItem(medicine['manufacturer'] or ''))
            
            status = '正常'
            if medicine['stock'] <= medicine['warning_threshold']:
                status = '库存不足'
            if medicine['expiry_date'] and medicine['expiry_date'] < today:
                status = '已过期'
            self.table.setItem(row, 10, QTableWidgetItem(status))
    
    def search_medicines(self):
        keyword = self.search_edit.text().strip()
        if keyword:
            medicines = self.medicine_manager.search_medicines(keyword)
            self.update_table(medicines)
        else:
            self.load_data()
    
    def check_stock(self):
        low_stock = self.medicine_manager.get_low_stock_medicines()
        expiring = self.medicine_manager.get_expiring_medicines(30)
        expired = self.medicine_manager.get_expired_medicines()
        
        self.low_stock_label.setText(f'低库存药品: {len(low_stock)} 种')
        self.expiring_label.setText(f'即将过期药品: {len(expiring)} 种')
        self.expired_label.setText(f'已过期药品: {len(expired)} 种')
        
        if low_stock or expired:
            msg = []
            if low_stock:
                msg.append(f"低库存药品({len(low_stock)}种):\n" + 
                          '\n'.join([f"  - {m['name']}: 库存{m['stock']}" for m in low_stock[:5]]))
            if expired:
                msg.append(f"已过期药品({len(expired)}种):\n" + 
                          '\n'.join([f"  - {m['name']}: 过期日期{m['expiry_date']}" for m in expired[:5]]))
            QMessageBox.warning(self, '库存预警', '\n\n'.join(msg))
    
    def get_selected_medicine_id(self):
        selected_rows = self.table.selectedItems()
        if selected_rows:
            row = selected_rows[0].row()
            id_item = self.table.item(row, 0)
            if id_item:
                return int(id_item.text())
        return None
    
    def add_medicine(self):
        dialog = MedicineDialog(self)
        if dialog.exec_() == QDialog.Accepted:
            data = dialog.get_data()
            try:
                self.medicine_manager.add_medicine(**data)
                self.load_data()
                self.check_stock()
                QMessageBox.information(self, '成功', '药品信息添加成功！')
            except Exception as e:
                QMessageBox.critical(self, '错误', f'添加失败: {str(e)}')
    
    def edit_medicine(self):
        medicine_id = self.get_selected_medicine_id()
        if not medicine_id:
            QMessageBox.warning(self, '提示', '请先选择要编辑的药品！')
            return
        
        medicine_data = self.medicine_manager.get_medicine_by_id(medicine_id)
        if medicine_data:
            dialog = MedicineDialog(self, medicine_data=dict(medicine_data))
            if dialog.exec_() == QDialog.Accepted:
                data = dialog.get_data()
                try:
                    self.medicine_manager.update_medicine(medicine_id, **data)
                    self.load_data()
                    self.check_stock()
                    QMessageBox.information(self, '成功', '药品信息更新成功！')
                except Exception as e:
                    QMessageBox.critical(self, '错误', f'更新失败: {str(e)}')
    
    def delete_medicine(self):
        medicine_id = self.get_selected_medicine_id()
        if not medicine_id:
            QMessageBox.warning(self, '提示', '请先选择要删除的药品！')
            return
        
        reply = QMessageBox.question(
            self, '确认删除', 
            '确定要删除该药品信息吗？\n此操作不可恢复！',
            QMessageBox.Yes | QMessageBox.No, QMessageBox.No
        )
        
        if reply == QMessageBox.Yes:
            try:
                self.medicine_manager.delete_medicine(medicine_id)
                self.load_data()
                self.check_stock()
                QMessageBox.information(self, '成功', '药品信息删除成功！')
            except Exception as e:
                QMessageBox.critical(self, '错误', f'删除失败: {str(e)}')
    
    def stock_in(self):
        medicine_id = self.get_selected_medicine_id()
        if not medicine_id:
            QMessageBox.warning(self, '提示', '请先选择要入库的药品！')
            return
        
        quantity, ok = QSpinBox.getInt(self, '入库', '请输入入库数量:', 1, 1, 999999)
        if ok:
            try:
                self.medicine_manager.update_stock(medicine_id, quantity)
                self.load_data()
                self.check_stock()
                QMessageBox.information(self, '成功', f'入库成功！入库数量: {quantity}')
            except Exception as e:
                QMessageBox.critical(self, '错误', f'入库失败: {str(e)}')
    
    def stock_out(self):
        medicine_id = self.get_selected_medicine_id()
        if not medicine_id:
            QMessageBox.warning(self, '提示', '请先选择要出库的药品！')
            return
        
        medicine = self.medicine_manager.get_medicine_by_id(medicine_id)
        current_stock = medicine['stock'] if medicine else 0
        
        quantity, ok = QSpinBox.getInt(self, '出库', f'当前库存: {current_stock}\n请输入出库数量:', 
                                        1, 1, current_stock)
        if ok:
            try:
                self.medicine_manager.update_stock(medicine_id, -quantity)
                self.load_data()
                self.check_stock()
                QMessageBox.information(self, '成功', f'出库成功！出库数量: {quantity}')
            except Exception as e:
                QMessageBox.critical(self, '错误', f'出库失败: {str(e)}')
