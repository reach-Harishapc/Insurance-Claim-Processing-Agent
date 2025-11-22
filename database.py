import sqlite3
from datetime import datetime
from typing import Dict, List, Optional
import json

class InsuranceClaimsDatabase:
    def __init__(self, db_path: str = "insurance_claims.db"):
        self.db_path = db_path
        self.init_database()
    
    def init_database(self):
        """Initialize the database with required tables."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Create patients table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS patients (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                date_of_birth TEXT,
                insurance_plan TEXT,
                policy_number TEXT,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        ''')
        
        # Create claims table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS claims (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                claim_id TEXT UNIQUE,
                patient_id INTEGER,
                patient_name TEXT,
                service_description TEXT,
                diagnosis_code TEXT,
                procedure_code TEXT,
                billed_amount REAL,
                approved_amount REAL,
                patient_responsibility REAL,
                status TEXT,
                submission_date TEXT,
                process_date TEXT,
                denial_reason TEXT,
                FOREIGN KEY (patient_id) REFERENCES patients(id)
            )
        ''')
        
        conn.commit()
        conn.close()
    
    def save_claim(self, claim: Dict) -> int:
        """Save a claim to database."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        cursor.execute('''
            INSERT INTO claims (claim_id, patient_name, service_description, 
                              diagnosis_code, procedure_code, billed_amount, 
                              status, submission_date)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?)
        ''', (
            claim['claim_id'],
            claim['patient_name'],
            claim.get('service_description', ''),
            claim.get('diagnosis_code', ''),
            claim.get('procedure_code', ''),
            claim.get('billed_amount', 0),
            claim.get('status', 'Draft'),
            claim.get('submission_date', datetime.now().isoformat())
        ))
        
        claim_db_id = cursor.lastrowid
        conn.commit()
        conn.close()
        return claim_db_id
    
    def update_claim_status(self, claim_id: str, status: str, **kwargs):
        """Update claim status and related fields."""
        conn = sqlite3.connect(self.db_path)
        cursor = conn.cursor()
        
        # Build update query dynamically
        fields = ['status = ?']
        params = [status]
        
        if 'approved_amount' in kwargs:
            fields.append('approved_amount = ?')
            params.append(kwargs['approved_amount'])
        
        if 'patient_responsibility' in kwargs:
            fields.append('patient_responsibility = ?')
            params.append(kwargs['patient_responsibility'])
        
        if 'denial_reason' in kwargs:
            fields.append('denial_reason = ?')
            params.append(kwargs['denial_reason'])
        
        if 'process_date' in kwargs:
            fields.append('process_date = ?')
            params.append(kwargs['process_date'])
        
        params.append(claim_id)
        
        query = f"UPDATE claims SET {', '.join(fields)} WHERE claim_id = ?"
        cursor.execute(query, params)
        
        conn.commit()
        conn.close()
    
    def get_claims(self, patient_name: str = None, status: str = None) -> List[Dict]:
        """Get claims, optionally filtered."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        query = 'SELECT * FROM claims WHERE 1=1'
        params = []
        
        if patient_name:
            query += ' AND patient_name = ?'
            params.append(patient_name)
        
        if status:
            query += ' AND status = ?'
            params.append(status)
        
        query += ' ORDER BY submission_date DESC'
        
        cursor.execute(query, params)
        rows = cursor.fetchall()
        conn.close()
        
        return [dict(row) for row in rows]
    
    def get_claim(self, claim_id: str) -> Optional[Dict]:
        """Get a specific claim."""
        conn = sqlite3.connect(self.db_path)
        conn.row_factory = sqlite3.Row
        cursor = conn.cursor()
        
        cursor.execute('SELECT * FROM claims WHERE claim_id = ?', (claim_id,))
        row = cursor.fetchone()
        conn.close()
        
        return dict(row) if row else None

# Global database instance
claims_db = InsuranceClaimsDatabase()
