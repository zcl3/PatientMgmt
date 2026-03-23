import shutil
import os
from datetime import datetime


class SettingsManager:
    def __init__(self, db_manager):
        self.db = db_manager
    
    def get_settings(self):
        query = 'SELECT * FROM settings WHERE id=1'
        return self.db.fetch_one(query)
    
    def update_settings(self, doctor_name=None, clinic_name=None, 
                        contact_phone=None, backup_path=None, data_path=None):
        query = '''
            UPDATE settings SET doctor_name=?, clinic_name=?, contact_phone=?, backup_path=?, data_path=?
            WHERE id=1
        '''
        params = (doctor_name, clinic_name, contact_phone, backup_path, data_path)
        return self.db.execute_query(query, params)
    
    def backup_database(self, backup_path=None):
        if backup_path is None:
            settings = self.get_settings()
            backup_path = settings['backup_path'] if settings else None
        
        if not backup_path:
            backup_path = os.path.join(os.path.expanduser('~'), 'PatientMgmt', 'backups')
        
        if not os.path.exists(backup_path):
            os.makedirs(backup_path)
        
        timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
        backup_file = os.path.join(backup_path, f'patient_mgmt_backup_{timestamp}.db')
        
        db_path = self.db.db_path
        if os.path.exists(db_path):
            shutil.copy2(db_path, backup_file)
            return backup_file
        return None
    
    def restore_database(self, backup_file):
        if not os.path.exists(backup_file):
            return False
        
        db_path = self.db.db_path
        self.db.close()
        
        if os.path.exists(db_path):
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            old_backup = f'{db_path}.old_{timestamp}'
            shutil.move(db_path, old_backup)
        
        shutil.copy2(backup_file, db_path)
        return True
    
    def get_backup_files(self, backup_path=None):
        if backup_path is None:
            settings = self.get_settings()
            backup_path = settings['backup_path'] if settings else None
        
        if not backup_path:
            backup_path = os.path.join(os.path.expanduser('~'), 'PatientMgmt', 'backups')
        
        if not os.path.exists(backup_path):
            return []
        
        files = []
        for f in os.listdir(backup_path):
            if f.startswith('patient_mgmt_backup_') and f.endswith('.db'):
                full_path = os.path.join(backup_path, f)
                files.append({
                    'path': full_path,
                    'name': f,
                    'date': datetime.fromtimestamp(os.path.getmtime(full_path))
                })
        
        files.sort(key=lambda x: x['date'], reverse=True)
        return files
