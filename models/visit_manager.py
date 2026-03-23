from datetime import datetime


class VisitManager:
    def __init__(self, db_manager):
        self.db = db_manager
    
    def add_visit(self, patient_id, symptoms=None, diagnosis=None, treatment=None, 
                  prescription=None, advice=None):
        query = '''
            INSERT INTO visits (patient_id, symptoms, diagnosis, treatment, prescription, advice)
            VALUES (?, ?, ?, ?, ?, ?)
        '''
        params = (patient_id, symptoms, diagnosis, treatment, prescription, advice)
        return self.db.execute_query(query, params)
    
    def update_visit(self, visit_id, symptoms=None, diagnosis=None, treatment=None, 
                     prescription=None, advice=None):
        query = '''
            UPDATE visits SET symptoms=?, diagnosis=?, treatment=?, prescription=?, advice=?
            WHERE id=?
        '''
        params = (symptoms, diagnosis, treatment, prescription, advice, visit_id)
        return self.db.execute_query(query, params)
    
    def delete_visit(self, visit_id):
        query = 'DELETE FROM visits WHERE id=?'
        return self.db.execute_query(query, (visit_id,))
    
    def get_visit_by_id(self, visit_id):
        query = '''
            SELECT v.*, p.name as patient_name, p.gender, p.age, p.phone
            FROM visits v
            LEFT JOIN patients p ON v.patient_id = p.id
            WHERE v.id=?
        '''
        return self.db.fetch_one(query, (visit_id,))
    
    def get_visits_by_patient(self, patient_id):
        query = '''
            SELECT v.*, p.name as patient_name
            FROM visits v
            LEFT JOIN patients p ON v.patient_id = p.id
            WHERE v.patient_id=?
            ORDER BY v.visit_date DESC
        '''
        return self.db.fetch_all(query, (patient_id,))
    
    def get_all_visits(self):
        query = '''
            SELECT v.*, p.name as patient_name, p.gender, p.age
            FROM visits v
            LEFT JOIN patients p ON v.patient_id = p.id
            ORDER BY v.visit_date DESC
        '''
        return self.db.fetch_all(query)
    
    def search_visits(self, keyword):
        query = '''
            SELECT v.*, p.name as patient_name
            FROM visits v
            LEFT JOIN patients p ON v.patient_id = p.id
            WHERE p.name LIKE ? OR v.diagnosis LIKE ? OR v.symptoms LIKE ?
            ORDER BY v.visit_date DESC
        '''
        search_term = f'%{keyword}%'
        return self.db.fetch_all(query, (search_term, search_term, search_term))
    
    def get_visits_by_date_range(self, start_date, end_date):
        query = '''
            SELECT v.*, p.name as patient_name
            FROM visits v
            LEFT JOIN patients p ON v.patient_id = p.id
            WHERE DATE(v.visit_date) BETWEEN ? AND ?
            ORDER BY v.visit_date DESC
        '''
        return self.db.fetch_all(query, (start_date, end_date))
