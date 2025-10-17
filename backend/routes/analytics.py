from flask import Blueprint, request, jsonify
from models import Feedback, Teacher, Database
from services.ai_service import AIService
from services.email_service import EmailService
import json
from datetime import datetime

analytics_bp = Blueprint('analytics', __name__)

ai_service = AIService()
email_service = EmailService()

@analytics_bp.route('/report/<teacher_id>', methods=['GET'])
def generate_teacher_report(teacher_id):
    """Generate performance report for a teacher"""
    try:
        # Get teacher
        teacher = Teacher.get_by_id(teacher_id)
        
        if not teacher:
            return jsonify({'error': 'Teacher not found'}), 404
        
        # Get all feedback for teacher
        feedbacks = Feedback.get_by_teacher(teacher_id)
        
        if not feedbacks:
            return jsonify({
                'message': 'No feedback available yet',
                'teacher_id': str(teacher_id),
                'teacher_name': teacher['name'],
                'total_feedbacks': 0
            }), 200
        
        # Calculate metrics
        mcq_scores = []
        sentiment_scores = []
        feedback_types = {'mcq': 0, 'text': 0, 'voice': 0}
        sentiment_distribution = {'Positive': 0, 'Neutral': 0, 'Negative': 0}
        
        for fb in feedbacks:
            content = fb['content'] if isinstance(fb['content'], dict) else json.loads(fb['content'])
            
            # Count feedback types
            feedback_types[fb['feedback_type']] += 1
            
            # MCQ scores
            if fb['feedback_type'] == 'mcq':
                mcq_scores.append(content.get('avg_score', 0))
            
            # Sentiment scores
            if fb['sentiment_score'] is not None:
                sentiment_scores.append(fb['sentiment_score'])
                
                if fb['sentiment_label']:
                    sentiment_distribution[fb['sentiment_label']] = \
                        sentiment_distribution.get(fb['sentiment_label'], 0) + 1
        
        # Calculate averages
        avg_mcq_score = sum(mcq_scores) / len(mcq_scores) if mcq_scores else 0
        avg_sentiment = sum(sentiment_scores) / len(sentiment_scores) if sentiment_scores else 0
        
        # Calculate performance percentage
        mcq_percentage = (avg_mcq_score / 5) * 100
        sentiment_percentage = ((avg_sentiment + 1) / 2) * 100
        overall_performance = (mcq_percentage * 0.7) + (sentiment_percentage * 0.3)
        
        # Generate AI insights
        insights = ai_service.generate_teaching_insights(feedbacks, overall_performance)
        
        report_data = {
            'teacher_id': str(teacher_id),
            'teacher_name': teacher['name'],
            'teacher_department': teacher['department'],
            'performance_percentage': round(overall_performance, 2),
            'total_feedbacks': len(feedbacks),
            'feedback_breakdown': feedback_types,
            'average_sentiment': round(avg_sentiment, 2),
            'average_mcq_score': round(avg_mcq_score, 2),
            'sentiment_distribution': sentiment_distribution,
            'insights': insights,
            'generated_at': datetime.now().isoformat()
        }
        
        return jsonify(report_data), 200
        
    except Exception as e:
        print(f"Error generating report: {e}")
        return jsonify({'error': 'Failed to generate report'}), 500

@analytics_bp.route('/email-report/<teacher_id>', methods=['POST'])
def email_teacher_report(teacher_id):
    """Generate and email performance report to teacher"""
    try:
        # Get teacher
        teacher = Teacher.get_by_id(teacher_id)
        
        if not teacher:
            return jsonify({'error': 'Teacher not found'}), 404
        
        # Generate report
        feedbacks = Feedback.get_by_teacher(teacher_id)
        
        if not feedbacks:
            return jsonify({'error': 'No feedback available to send'}), 404
        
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
        
        insights = ai_service.generate_teaching_insights(feedbacks, overall_performance)
        
        report_data = {
            'performance_percentage': round(overall_performance, 2),
            'total_feedbacks': len(feedbacks),
            'average_sentiment': round(avg_sentiment, 2),
            'insights': insights
        }
        
        # Send email
        result = email_service.send_performance_report(
            teacher['email'],
            teacher['name'],
            report_data
        )
        
        if result['success']:
            return jsonify({
                'message': 'Report sent successfully',
                'email': teacher['email']
            }), 200
        else:
            return jsonify({'error': result['error']}), 500
        
    except Exception as e:
        print(f"Error sending email report: {e}")
        return jsonify({'error': 'Failed to send report'}), 500

@analytics_bp.route('/dashboard-stats', methods=['GET'])
def get_dashboard_stats():
    """Get overall system statistics"""
    try:
        db = Database()
        cursor = db.get_cursor()
        
        # Total teachers
        cursor.execute("SELECT COUNT(*) as count FROM teachers")
        total_teachers = cursor.fetchone()['count']
        
        # Total students
        cursor.execute("SELECT COUNT(*) as count FROM students")
        total_students = cursor.fetchone()['count']
        
        # Total feedback
        cursor.execute("SELECT COUNT(*) as count FROM feedback")
        total_feedback = cursor.fetchone()['count']
        
        # Feedback by type
        cursor.execute("""
            SELECT feedback_type, COUNT(*) as count 
            FROM feedback 
            GROUP BY feedback_type
        """)
        feedback_by_type = {row['feedback_type']: row['count'] for row in cursor.fetchall()}
        
        # Average sentiment
        cursor.execute("""
            SELECT AVG(sentiment_score) as avg_sentiment 
            FROM feedback 
            WHERE sentiment_score IS NOT NULL
        """)
        avg_sentiment_result = cursor.fetchone()
        avg_sentiment = avg_sentiment_result['avg_sentiment'] if avg_sentiment_result['avg_sentiment'] else 0
        
        db.close()
        
        return jsonify({
            'total_teachers': total_teachers,
            'total_students': total_students,
            'total_feedback': total_feedback,
            'feedback_by_type': feedback_by_type,
            'average_sentiment': round(float(avg_sentiment), 2) if avg_sentiment else 0
        }), 200
        
    except Exception as e:
        print(f"Error fetching dashboard stats: {e}")
        return jsonify({'error': 'Failed to fetch statistics'}), 500
