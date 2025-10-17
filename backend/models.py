import psycopg2
from psycopg2.extras import RealDictCursor
import json
from datetime import datetime
from config import Config

class Database:
    def __init__(self):
        self.conn = psycopg2.connect(Config.DATABASE_URL)
        
    def get_cursor(self):
        return self.conn.cursor(cursor_factory=RealDictCursor)
    
    def commit(self):
        self.conn.commit()
    
    def close(self):
        self.conn.close()

class Teacher:
    @staticmethod
    def create(name, email, department, subjects, employee_id):
        db = Database()
        cursor = db.get_cursor()
        
        cursor.execute("""
            INSERT INTO teachers (name, email, department, subjects, employee_id)
            VALUES (%s, %s, %s, %s, %s)
            RETURNING teacher_id, name, email, department, subjects, employee_id
        """, (name, email, department, subjects, employee_id))
        
        teacher = cursor.fetchone()
        db.commit()
        db.close()
        
        return teacher
    
    @staticmethod
    def get_all():
        db = Database()
        cursor = db.get_cursor()
        
        cursor.execute("""
            SELECT teacher_id, name, email, department, subjects, employee_id
            FROM teachers
            ORDER BY name
        """)
        
        teachers = cursor.fetchall()
        db.close()
        
        return teachers
    
    @staticmethod
    def get_by_id(teacher_id):
        db = Database()
        cursor = db.get_cursor()
        
        cursor.execute("""
            SELECT teacher_id, name, email, department, subjects, employee_id
            FROM teachers
            WHERE teacher_id = %s
        """, (teacher_id,))
        
        teacher = cursor.fetchone()
        db.close()
        
        return teacher

class Student:
    @staticmethod
    def create(username, password_hash, email, roll_number, department):
        db = Database()
        cursor = db.get_cursor()
        
        cursor.execute("""
            INSERT INTO students (username, password_hash, email, roll_number, department)
            VALUES (%s, %s, %s, %s, %s)
            RETURNING student_id, username, email
        """, (username, password_hash, email, roll_number, department))
        
        student = cursor.fetchone()
        db.commit()
        db.close()
        
        return student
    
    @staticmethod
    def get_by_username(username):
        db = Database()
        cursor = db.get_cursor()
        
        cursor.execute("""
            SELECT student_id, username, password_hash, email, roll_number, department
            FROM students
            WHERE username = %s
        """, (username,))
        
        student = cursor.fetchone()
        db.close()
        
        return student

class Feedback:
    @staticmethod
    def create(teacher_id, anonymous_hash, feedback_type, content, sentiment_score=None, sentiment_label=None):
        db = Database()
        cursor = db.get_cursor()
        
        cursor.execute("""
            INSERT INTO feedback (teacher_id, anonymous_hash, feedback_type, content, sentiment_score, sentiment_label)
            VALUES (%s, %s, %s, %s, %s, %s)
            RETURNING feedback_id, submitted_at
        """, (teacher_id, anonymous_hash, feedback_type, json.dumps(content), sentiment_score, sentiment_label))
        
        feedback = cursor.fetchone()
        db.commit()
        db.close()
        
        return feedback
    
    @staticmethod
    def get_by_teacher(teacher_id):
        db = Database()
        cursor = db.get_cursor()
        
        cursor.execute("""
            SELECT feedback_id, teacher_id, feedback_type, content, 
                   sentiment_score, sentiment_label, submitted_at
            FROM feedback
            WHERE teacher_id = %s
            ORDER BY submitted_at DESC
        """, (teacher_id,))
        
        feedbacks = cursor.fetchall()
        db.close()
        
        return feedbacks
