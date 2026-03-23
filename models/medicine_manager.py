from datetime import datetime, timedelta


class MedicineManager:
    def __init__(self, db_manager):
        self.db = db_manager
    
    def add_medicine(self, name, specification=None, unit=None, stock=0, 
                     purchase_price=None, selling_price=None, production_date=None, 
                     expiry_date=None, manufacturer=None, warning_threshold=10):
        query = '''
            INSERT INTO medicines (name, specification, unit, stock, purchase_price, 
                                   selling_price, production_date, expiry_date, 
                                   manufacturer, warning_threshold)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
        '''
        params = (name, specification, unit, stock, purchase_price, selling_price, 
                  production_date, expiry_date, manufacturer, warning_threshold)
        return self.db.execute_query(query, params)
    
    def update_medicine(self, medicine_id, name=None, specification=None, unit=None, 
                        stock=None, purchase_price=None, selling_price=None, 
                        production_date=None, expiry_date=None, manufacturer=None, 
                        warning_threshold=None):
        query = '''
            UPDATE medicines SET name=?, specification=?, unit=?, stock=?, 
                                 purchase_price=?, selling_price=?, production_date=?, 
                                 expiry_date=?, manufacturer=?, warning_threshold=?, updated_at=?
            WHERE id=?
        '''
        params = (name, specification, unit, stock, purchase_price, selling_price, 
                  production_date, expiry_date, manufacturer, warning_threshold, 
                  datetime.now().strftime('%Y-%m-%d %H:%M:%S'), medicine_id)
        return self.db.execute_query(query, params)
    
    def delete_medicine(self, medicine_id):
        query = 'DELETE FROM medicines WHERE id=?'
        return self.db.execute_query(query, (medicine_id,))
    
    def get_medicine_by_id(self, medicine_id):
        query = 'SELECT * FROM medicines WHERE id=?'
        return self.db.fetch_one(query, (medicine_id,))
    
    def get_all_medicines(self):
        query = 'SELECT * FROM medicines ORDER BY name'
        return self.db.fetch_all(query)
    
    def search_medicines(self, keyword):
        query = '''
            SELECT * FROM medicines 
            WHERE name LIKE ? OR manufacturer LIKE ?
            ORDER BY name
        '''
        search_term = f'%{keyword}%'
        return self.db.fetch_all(query, (search_term, search_term))
    
    def update_stock(self, medicine_id, quantity_change):
        query = '''
            UPDATE medicines SET stock = stock + ?, updated_at=?
            WHERE id=?
        '''
        params = (quantity_change, datetime.now().strftime('%Y-%m-%d %H:%M:%S'), medicine_id)
        return self.db.execute_query(query, params)
    
    def get_low_stock_medicines(self):
        query = '''
            SELECT * FROM medicines 
            WHERE stock <= warning_threshold
            ORDER BY stock
        '''
        return self.db.fetch_all(query)
    
    def get_expiring_medicines(self, days=30):
        expiry_limit = (datetime.now() + timedelta(days=days)).strftime('%Y-%m-%d')
        query = '''
            SELECT * FROM medicines 
            WHERE expiry_date IS NOT NULL AND expiry_date <= ?
            ORDER BY expiry_date
        '''
        return self.db.fetch_all(query, (expiry_limit,))
    
    def get_expired_medicines(self):
        today = datetime.now().strftime('%Y-%m-%d')
        query = '''
            SELECT * FROM medicines 
            WHERE expiry_date IS NOT NULL AND expiry_date < ?
            ORDER BY expiry_date
        '''
        return self.db.fetch_all(query, (today,))
    
    def add_medicine_usage(self, visit_id, medicine_id, quantity):
        query = '''
            INSERT INTO medicine_usage (visit_id, medicine_id, quantity)
            VALUES (?, ?, ?)
        '''
        self.db.execute_query(query, (visit_id, medicine_id, quantity))
        self.update_stock(medicine_id, -quantity)
    
    def get_medicine_usage_by_visit(self, visit_id):
        query = '''
            SELECT mu.*, m.name as medicine_name, m.unit, m.specification
            FROM medicine_usage mu
            LEFT JOIN medicines m ON mu.medicine_id = m.id
            WHERE mu.visit_id=?
        '''
        return self.db.fetch_all(query, (visit_id,))
