from datetime import datetime


class PatientManager:
    def __init__(self, db_manager):
        self.db = db_manager
    
    def add_patient(self, name, gender=None, age=None, phone=None, address=None, 
                    id_card=None, allergy_history=None, medical_history=None):
        query = '''
            INSERT INTO patients (name, gender, age, phone, address, id_card, 
                                  allergy_history, medical_history)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        '''
        params = (name, gender, age, phone, address, id_card, allergy_history, medical_history)
        return self.db.execute_query(query, params)
    
    def update_patient(self, patient_id, name=None, gender=None, age=None, phone=None, 
                       address=None, id_card=None, allergy_history=None, medical_history=None):
        query = '''
            UPDATE patients SET name=?, gender=?, age=?, phone=?, address=?, 
                                 id_card=?, allergy_history=?, medical_history=?, updated_at=?
            WHERE id=?
        '''
        params = (name, gender, age, phone, address, id_card, allergy_history, 
                  medical_history, datetime.now().strftime('%Y-%m-%d %H:%M:%S'), patient_id)
        return self.db.execute_query(query, params)
    
    def delete_patient(self, patient_id):
        query = 'DELETE FROM patients WHERE id=?'
        return self.db.execute_query(query, (patient_id,))
    
    def get_patient_by_id(self, patient_id):
        query = 'SELECT * FROM patients WHERE id=?'
        return self.db.fetch_one(query, (patient_id,))
    
    def get_all_patients(self):
        query = 'SELECT * FROM patients ORDER BY created_at DESC'
        return self.db.fetch_all(query)
    
    def search_patients(self, keyword):
        query = '''
            SELECT * FROM patients 
            WHERE name LIKE ? OR phone LIKE ? OR id_card LIKE ?
            ORDER BY created_at DESC
        '''
        search_term = f'%{keyword}%'
        return self.db.fetch_all(query, (search_term, search_term, search_term))
    
    def get_patients_paginated(self, page=1, per_page=20):
        offset = (page - 1) * per_page
        query = 'SELECT * FROM patients ORDER BY created_at DESC LIMIT ? OFFSET ?'
        return self.db.fetch_all(query, (per_page, offset))
    
    def get_total_patients_count(self):
        query = 'SELECT COUNT(*) FROM patients'
        result = self.db.fetch_one(query)
        return result[0] if result else 0
