from flask import Flask, request, jsonify, session
from flask_cors import CORS
from werkzeug.security import generate_password_hash, check_password_hash
from apscheduler.schedulers.background import BackgroundScheduler
from datetime import datetime, timedelta
import json
import os

from config import Config
from models import Teacher, Student, Feedback, Database

# Import route blueprints
from routes.auth import auth_bp
from routes.teachers import teachers_bp
from routes.feedback import feedback_bp
from routes.analytics import analytics_bp

# Import services
from services.email_service import EmailService

app = Flask(__name__)
app.config.from_object(Config)
app.secret_key = Config.SECRET_KEY
CORS(app, supports_credentials=True, origins=['http://localhost:3000', 'http://localhost:5173'])

# Register blueprints
app.register_blueprint(auth_bp, url_prefix='/api/auth')
app.register_blueprint(teachers_bp, url_prefix='/api/teachers')
app.register_blueprint(feedback_bp, url_prefix='/api/feedback')
app.register_blueprint(analytics_bp, url_prefix='/api/analytics')

# Initialize email service
email_service = EmailService()

# ============ SCHEDULED JOBS ============

def send_monthly_reports():
    """Send monthly reports to all teachers"""
    print(f"Sending monthly reports at {datetime.now()}")
    
    teachers = Teacher.get_all()
    
    for teacher in teachers:
        try:
            feedbacks = Feedback.get_by_teacher(teacher['teacher_id'])
            
            if not feedbacks:
                continue
            
            mcq_scores = []
            sentiment_scores = []
            
            for fb in feedbacks:
                content = fb['content'] if isinstance(fb['content'], dict) else json.loads(fb['content'])
                
                if fb['feedback_type'] == 'mcq':
                    mcq_scores.append(content.get('avg_score', 0))
                
                if fb['sentiment_score'] is not None:
                    sentiment_scores.append(fb['sentiment_score'])
            
            avg_mcq_score = sum(mcq_scores) / len(mcq_scores) if mcq_scores else 0
            avg_sentiment = sum(sentiment_scores) / len(sentiment_scores) if sentiment_scores else 0
            
            mcq_percentage = (avg_mcq_score / 5) * 100
            sentiment_percentage = ((avg_sentiment + 1) / 2) * 100
            overall_performance = (mcq_percentage * 0.7) + (sentiment_percentage * 0.3)
            
            from services.ai_service import AIService
            ai_service = AIService()
            insights = ai_service.generate_teaching_insights(feedbacks, overall_performance)
            
            report_data = {
                'performance_percentage': round(overall_performance, 2),
                'total_feedbacks': len(feedbacks),
                'average_sentiment': round(avg_sentiment, 2),
                'insights': insights
            }
            
            email_service.send_performance_report(
                teacher['email'],
                teacher['name'],
                report_data
            )
            
            print(f"Report sent to {teacher['name']}")
            
        except Exception as e:
            print(f"Error sending report to {teacher['name']}: {e}")

# Initialize scheduler
scheduler = BackgroundScheduler()
# Schedule monthly reports on the 1st of each month at 9 AM
scheduler.add_job(send_monthly_reports, 'cron', day=1, hour=9, minute=0)
scheduler.start()

# ============ HEALTH CHECK ============

@app.route('/', methods=['GET'])
def health_check():
    return jsonify({
        'status': 'running',
        'message': 'Student Feedback System API',
        'version': '1.0.0'
    }), 200

@app.route('/api/health', methods=['GET'])
def api_health():
    return jsonify({
        'status': 'healthy',
        'timestamp': datetime.now().isoformat()
    }), 200

# ============ ERROR HANDLERS ============

@app.errorhandler(404)
def not_found(error):
    return jsonify({'error': 'Resource not found'}), 404

@app.errorhandler(500)
def internal_error(error):
    return jsonify({'error': 'Internal server error'}), 500

if __name__ == '__main__':
    print("=" * 50)
    print("Student Feedback System - Backend Server")
    print("=" * 50)
    print("Server starting on http://127.0.0.1:5000")
    print("API Endpoints available at:")
    print("  - /api/auth/*")
    print("  - /api/teachers/*")
    print("  - /api/feedback/*")
    print("  - /api/analytics/*")
    print("=" * 50)
    
    app.run(debug=True, port=5000)
