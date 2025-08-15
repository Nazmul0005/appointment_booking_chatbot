# database_manager.py - Handles all database operations
import sqlite3
from datetime import datetime

class DatabaseManager:
    """Manages all database operations for the medical chatbot"""
    
    def __init__(self, db_name="medical_chatbot.db"):
        self.db_name = db_name
        self.init_database()
    
    def init_database(self):
        """Initialize SQLite database with sample data"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        # Create doctors table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS doctors (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL,
                specialty TEXT NOT NULL,
                experience_years INTEGER,
                phone TEXT,
                email TEXT,
                available_days TEXT,
                available_hours TEXT
            )
        ''')
        
        # Create appointments table
        cursor.execute('''
            CREATE TABLE IF NOT EXISTS appointments (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                patient_name TEXT NOT NULL,
                patient_phone TEXT NOT NULL,
                doctor_id INTEGER,
                appointment_date TEXT NOT NULL,
                appointment_time TEXT NOT NULL,
                status TEXT DEFAULT 'scheduled',
                created_at TEXT DEFAULT CURRENT_TIMESTAMP,
                FOREIGN KEY (doctor_id) REFERENCES doctors (id)
            )
        ''')
        
        # Insert sample doctors if table is empty
        cursor.execute("SELECT COUNT(*) FROM doctors")
        if cursor.fetchone()[0] == 0:
            self._insert_sample_doctors(cursor)
        
        conn.commit()
        conn.close()
        print("✅ Database initialized successfully!")
    
    def _insert_sample_doctors(self, cursor):
        """Insert sample doctor data"""
        sample_doctors = [
            ("Dr. Sarah Johnson", "General Medicine", 8, "555-0101", "sarah@hospital.com", "Mon,Tue,Wed,Thu,Fri", "9:00-17:00"),
            ("Dr. Michael Chen", "Cardiology", 12, "555-0102", "michael@hospital.com", "Mon,Wed,Fri", "10:00-16:00"),
            ("Dr. Emily Davis", "Dermatology", 6, "555-0103", "emily@hospital.com", "Tue,Thu,Sat", "8:00-14:00"),
            ("Dr. James Wilson", "Pediatrics", 10, "555-0104", "james@hospital.com", "Mon,Tue,Wed,Thu,Fri", "9:00-17:00"),
            ("Dr. Lisa Brown", "Orthopedics", 15, "555-0105", "lisa@hospital.com", "Mon,Wed,Thu,Fri", "11:00-18:00")
        ]
        
        cursor.executemany('''
            INSERT INTO doctors (name, specialty, experience_years, phone, email, available_days, available_hours)
            VALUES (?, ?, ?, ?, ?, ?, ?)
        ''', sample_doctors)
    
    def get_doctors_list(self, specialty=None):
        """Get list of doctors, optionally filtered by specialty"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        try:
            if specialty:
                cursor.execute("SELECT * FROM doctors WHERE specialty LIKE ?", (f"%{specialty}%",))
            else:
                cursor.execute("SELECT * FROM doctors")
            
            doctors = cursor.fetchall()
            return doctors
        except Exception as e:
            print(f"Error fetching doctors: {e}")
            return []
        finally:
            conn.close()
    
    def get_doctor_by_id(self, doctor_id):
        """Get specific doctor information"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        try:
            cursor.execute("SELECT * FROM doctors WHERE id = ?", (doctor_id,))
            doctor = cursor.fetchone()
            return doctor
        except Exception as e:
            print(f"Error fetching doctor: {e}")
            return None
        finally:
            conn.close()
    
    def book_appointment(self, patient_name, patient_phone, doctor_id, appointment_date, appointment_time):
        """Book an appointment"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        try:
            # Check if slot is already booked
            cursor.execute('''
                SELECT id FROM appointments 
                WHERE doctor_id = ? AND appointment_date = ? AND appointment_time = ? AND status = 'scheduled'
            ''', (doctor_id, appointment_date, appointment_time))
            
            if cursor.fetchone():
                return False, "This time slot is already booked."
            
            # Book the appointment
            cursor.execute('''
                INSERT INTO appointments (patient_name, patient_phone, doctor_id, appointment_date, appointment_time)
                VALUES (?, ?, ?, ?, ?)
            ''', (patient_name, patient_phone, doctor_id, appointment_date, appointment_time))
            
            appointment_id = cursor.lastrowid
            conn.commit()
            return True, f"Appointment booked successfully! Appointment ID: {appointment_id}"
            
        except Exception as e:
            return False, f"Error booking appointment: {e}"
        finally:
            conn.close()
    
    def get_patient_appointments(self, patient_phone):
        """Get appointments for a patient"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                SELECT a.*, d.name, d.specialty 
                FROM appointments a 
                JOIN doctors d ON a.doctor_id = d.id 
                WHERE a.patient_phone = ? AND a.status = 'scheduled'
                ORDER BY a.appointment_date, a.appointment_time
            ''', (patient_phone,))
            appointments = cursor.fetchall()
            return appointments
        except Exception as e:
            print(f"Error fetching appointments: {e}")
            return []
        finally:
            conn.close()
    
    def cancel_appointment(self, appointment_id, patient_phone):
        """Cancel an appointment"""
        conn = sqlite3.connect(self.db_name)
        cursor = conn.cursor()
        
        try:
            cursor.execute('''
                UPDATE appointments 
                SET status = 'cancelled' 
                WHERE id = ? AND patient_phone = ? AND status = 'scheduled'
            ''', (appointment_id, patient_phone))
            
            if cursor.rowcount > 0:
                conn.commit()
                return True, "Appointment cancelled successfully!"
            else:
                return False, "Appointment not found or already cancelled."
                
        except Exception as e:
            return False, f"Error cancelling appointment: {e}"
        finally:
            conn.close()