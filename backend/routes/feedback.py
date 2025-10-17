from flask import Blueprint, request, jsonify, session
from models import Feedback, Teacher, Database
from services.ai_service import AIService
from services.sentiment_service import SentimentService
from services.voice_service import VoiceService
from utils.anonymizer import Anonymizer
import os
from datetime import datetime

feedback_bp = Blueprint('feedback', __name__)

ai_service = AIService()
sentiment_service = SentimentService()
voice_service = VoiceService()

@feedback_bp.route('/generate-questions', methods=['POST'])
def generate_questions():
    """Generate AI-powered MCQ questions for a teacher"""
    try:
        data = request.json
        teacher_id = data.get('teacher_id')
        
        if not teacher_id:
            return jsonify({'error': 'Teacher ID required'}), 400
        
        # Get teacher details
        teacher = Teacher.get_by_id(teacher_id)
        
        if not teacher:
            return jsonify({'error': 'Teacher not found'}), 404
        
        # Generate questions
        subject = teacher['subjects'][0] if teacher['subjects'] else 'General'
        questions = ai_service.generate_feedback_questions(
            teacher['name'],
            subject,
            teacher['department']
        )
        
        return jsonify(questions), 200
        
    except Exception as e:
        print(f"Error generating questions: {e}")
        return jsonify({'error': 'Failed to generate questions'}), 500

@feedback_bp.route('/submit-mcq', methods=['POST'])
def submit_mcq_feedback():
    """Submit MCQ feedback anonymously"""
    try:
        data = request.json
        teacher_id = data.get('teacher_id')
        answers = data.get('answers')
        
        session_token = session.get('session_token')
        
        if not session_token:
            return jsonify({'error': 'Not authenticated'}), 401
        
        if not teacher_id or not answers:
            return jsonify({'error': 'Missing required data'}), 400
        
        # Verify teacher exists
        teacher = Teacher.get_by_id(teacher_id)
        if not teacher:
            return jsonify({'error': 'Teacher not found'}), 404
        
        # Create anonymous hash
        anonymous_hash = Anonymizer.create_anonymous_hash(session_token, teacher_id)
        
        # Calculate average score
        avg_score = sum(answers) / len(answers) if answers else 0
        
        # Store feedback
        feedback_content = {
            'answers': answers,
            'avg_score': avg_score,
            'total_questions': len(answers)
        }
        
        feedback = Feedback.create(
            teacher_id=teacher_id,
            anonymous_hash=anonymous_hash,
            feedback_type='mcq',
            content=feedback_content
        )
        
        return jsonify({
            'message': 'Feedback submitted successfully',
            'feedback_id': str(feedback['feedback_id'])
        }), 201
        
    except Exception as e:
        print(f"Error submitting MCQ feedback: {e}")
        return jsonify({'error': 'Failed to submit feedback'}), 500

@feedback_bp.route('/submit-text', methods=['POST'])
def submit_text_feedback():
    """Submit text feedback anonymously with sentiment analysis"""
    try:
        data = request.json
        teacher_id = data.get('teacher_id')
        text = data.get('text')
        
        session_token = session.get('session_token')
        
        if not session_token:
            return jsonify({'error': 'Not authenticated'}), 401
        
        if not teacher_id or not text:
            return jsonify({'error': 'Missing required data'}), 400
        
        # Verify teacher exists
        teacher = Teacher.get_by_id(teacher_id)
        if not teacher:
            return jsonify({'error': 'Teacher not found'}), 404
        
        # Analyze sentiment
        sentiment = sentiment_service.analyze_sentiment(text)
        
        # Create anonymous hash
        anonymous_hash = Anonymizer.create_anonymous_hash(session_token, teacher_id)
        
        # Store feedback
        feedback_content = {
            'text': text,
            'sentiment_analysis': sentiment
        }
        
        feedback = Feedback.create(
            teacher_id=teacher_id,
            anonymous_hash=anonymous_hash,
            feedback_type='text',
            content=feedback_content,
            sentiment_score=sentiment['combined_score'],
            sentiment_label=sentiment['sentiment_label']
        )
        
        return jsonify({
            'message': 'Feedback submitted successfully',
            'feedback_id': str(feedback['feedback_id']),
            'sentiment': sentiment['sentiment_label']
        }), 201
        
    except Exception as e:
        print(f"Error submitting text feedback: {e}")
        return jsonify({'error': 'Failed to submit feedback'}), 500

@feedback_bp.route('/submit-voice', methods=['POST'])
def submit_voice_feedback():
    """Submit voice feedback anonymously"""
    try:
        teacher_id = request.form.get('teacher_id')
        audio_file = request.files.get('audio')
        
        session_token = session.get('session_token')
        
        if not session_token:
            return jsonify({'error': 'Not authenticated'}), 401
        
        if not teacher_id or not audio_file:
            return jsonify({'error': 'Missing teacher_id or audio file'}), 400
        
        # Verify teacher exists
        teacher = Teacher.get_by_id(teacher_id)
        if not teacher:
            return jsonify({'error': 'Teacher not found'}), 404
        
        print(f"Processing voice feedback for teacher: {teacher['name']}")
        
        # Process audio file
        voice_result = voice_service.process_audio_blob(audio_file)
        
        if not voice_result['success']:
            print(f"Voice processing failed: {voice_result['error']}")
            return jsonify({'error': voice_result['error']}), 400
        
        text = voice_result['text']
        print(f"Transcription: {text}")
        
        # Analyze sentiment
        sentiment = sentiment_service.analyze_sentiment(text)
        print(f"Sentiment: {sentiment}")
        
        # Create anonymous hash
        anonymous_hash = Anonymizer.create_anonymous_hash(session_token, teacher_id)
        
        # Store feedback
        feedback_content = {
            'text': text,
            'original_format': 'voice',
            'sentiment_analysis': sentiment
        }
        
        feedback = Feedback.create(
            teacher_id=teacher_id,
            anonymous_hash=anonymous_hash,
            feedback_type='voice',
            content=feedback_content,
            sentiment_score=sentiment['combined_score'],
            sentiment_label=sentiment['sentiment_label']
        )
        
        print(f"Voice feedback saved with ID: {feedback['feedback_id']}")
        
        return jsonify({
            'message': 'Voice feedback submitted successfully',
            'feedback_id': str(feedback['feedback_id']),
            'transcription': text,
            'sentiment': sentiment['sentiment_label']
        }), 201
        
    except Exception as e:
        print(f"Error submitting voice feedback: {e}")
        import traceback
        traceback.print_exc()
        return jsonify({'error': f'Failed to submit voice feedback: {str(e)}'}), 500

