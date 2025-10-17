import google.generativeai as genai
import json
from config import Config

genai.configure(api_key=Config.GEMINI_API_KEY)

class AIService:
    def __init__(self):
        self.model = genai.GenerativeModel('gemini-pro')
    
    def generate_feedback_questions(self, teacher_name, subject, department):
        """Generate AI-powered MCQ feedback questions"""
        
        prompt = f"""
        Generate 10 multiple-choice feedback questions for evaluating a teacher with the following details:
        - Name: {teacher_name}
        - Subject: {subject}
        - Department: {department}
        
        Focus on:
        1. Teaching methodology and clarity
        2. Subject knowledge and expertise
        3. Student engagement and interaction
        4. Communication skills
        5. Assignment and evaluation fairness
        
        Return ONLY a valid JSON object in this exact format (no markdown, no extra text):
        {{
            "questions": [
                {{
                    "id": 1,
                    "question": "How would you rate the teacher's explanation clarity?",
                    "options": [
                        {{"text": "Excellent", "value": 5}},
                        {{"text": "Very Good", "value": 4}},
                        {{"text": "Good", "value": 3}},
                        {{"text": "Needs Improvement", "value": 2}},
                        {{"text": "Poor", "value": 1}}
                    ]
                }}
            ]
        }}
        """
        
        try:
            response = self.model.generate_content(prompt)
            response_text = response.text.strip()
            
            # Remove markdown code blocks if present
            if response_text.startswith("```"):
                # Split by triple backticks and get the middle part
                parts = response_text.split("```")
                if len(parts) >= 3:
                    response_text = parts[1]
                else:
                    # fallback: remove backticks if they wrap the whole response
                    response_text = response_text.strip("`")
                # Remove optional 'json' language identifier (e.g., "json\n{...}")
                if response_text.lstrip().startswith("json"):
                    response_text = response_text.lstrip()[4:].lstrip("\n")
                response_text = response_text.strip()
            
            questions = json.loads(response_text)
            return questions
            
        except json.JSONDecodeError as e:
            print(f"JSON parsing error: {e}")
            print(f"Response text: {response_text}")
            # Fallback to default questions
            return self.get_default_questions()
        except Exception as e:
            print(f"Error generating questions: {e}")
            # Fallback to default questions
            return self.get_default_questions()
    
    def get_default_questions(self):
        """Fallback questions if AI fails"""
        return {
            "questions": [
                {
                    "id": 1,
                    "question": "How would you rate the teacher's explanation clarity?",
                    "options": [
                        {"text": "Excellent", "value": 5},
                        {"text": "Very Good", "value": 4},
                        {"text": "Good", "value": 3},
                        {"text": "Needs Improvement", "value": 2},
                        {"text": "Poor", "value": 1}
                    ]
                },
                {
                    "id": 2,
                    "question": "How engaging are the lectures?",
                    "options": [
                        {"text": "Highly Engaging", "value": 5},
                        {"text": "Engaging", "value": 4},
                        {"text": "Moderately Engaging", "value": 3},
                        {"text": "Somewhat Boring", "value": 2},
                        {"text": "Very Boring", "value": 1}
                    ]
                },
                {
                    "id": 3,
                    "question": "How would you rate the teacher's subject knowledge?",
                    "options": [
                        {"text": "Exceptional", "value": 5},
                        {"text": "Very Good", "value": 4},
                        {"text": "Good", "value": 3},
                        {"text": "Average", "value": 2},
                        {"text": "Below Average", "value": 1}
                    ]
                },
                {
                    "id": 4,
                    "question": "How responsive is the teacher to student questions?",
                    "options": [
                        {"text": "Very Responsive", "value": 5},
                        {"text": "Responsive", "value": 4},
                        {"text": "Moderately Responsive", "value": 3},
                        {"text": "Rarely Responsive", "value": 2},
                        {"text": "Not Responsive", "value": 1}
                    ]
                },
                {
                    "id": 5,
                    "question": "How well does the teacher explain difficult concepts?",
                    "options": [
                        {"text": "Excellent", "value": 5},
                        {"text": "Very Good", "value": 4},
                        {"text": "Good", "value": 3},
                        {"text": "Needs Improvement", "value": 2},
                        {"text": "Poor", "value": 1}
                    ]
                },
                {
                    "id": 6,
                    "question": "How fair is the teacher's grading and evaluation?",
                    "options": [
                        {"text": "Very Fair", "value": 5},
                        {"text": "Fair", "value": 4},
                        {"text": "Mostly Fair", "value": 3},
                        {"text": "Sometimes Unfair", "value": 2},
                        {"text": "Unfair", "value": 1}
                    ]
                },
                {
                    "id": 7,
                    "question": "How would you rate the teacher's punctuality?",
                    "options": [
                        {"text": "Always On Time", "value": 5},
                        {"text": "Usually On Time", "value": 4},
                        {"text": "Sometimes Late", "value": 3},
                        {"text": "Often Late", "value": 2},
                        {"text": "Always Late", "value": 1}
                    ]
                },
                {
                    "id": 8,
                    "question": "How approachable is the teacher outside of class?",
                    "options": [
                        {"text": "Very Approachable", "value": 5},
                        {"text": "Approachable", "value": 4},
                        {"text": "Moderately Approachable", "value": 3},
                        {"text": "Not Very Approachable", "value": 2},
                        {"text": "Not Approachable", "value": 1}
                    ]
                },
                {
                    "id": 9,
                    "question": "How well does the teacher use teaching aids and technology?",
                    "options": [
                        {"text": "Excellent", "value": 5},
                        {"text": "Very Good", "value": 4},
                        {"text": "Good", "value": 3},
                        {"text": "Needs Improvement", "value": 2},
                        {"text": "Poor", "value": 1}
                    ]
                },
                {
                    "id": 10,
                    "question": "Would you recommend this teacher to other students?",
                    "options": [
                        {"text": "Definitely Yes", "value": 5},
                        {"text": "Probably Yes", "value": 4},
                        {"text": "Maybe", "value": 3},
                        {"text": "Probably Not", "value": 2},
                        {"text": "Definitely Not", "value": 1}
                    ]
                }
            ]
        }
    
    def generate_teaching_insights(self, feedbacks, performance_score):
        """Generate AI-powered insights from feedback"""
        
        # Aggregate text feedback
        text_feedbacks = []
        for fb in feedbacks:
            if fb['feedback_type'] in ['text', 'voice']:
                content = fb['content'] if isinstance(fb['content'], dict) else json.loads(fb['content'])
                text_feedbacks.append(content.get('text', ''))
        
        all_text = ' '.join(text_feedbacks[:50])  # Limit to first 50 feedbacks
        
        # Truncate if too long (Gemini has input limits)
        if len(all_text) > 3000:
            all_text = all_text[:3000] + "..."
        
        prompt = f"""
        Analyze the following student feedback and performance score ({performance_score:.1f}%) for a teacher.
        
        Provide a professional analysis with:
        1. Key Strengths (2-3 bullet points)
        2. Areas for Improvement (2-3 bullet points)
        3. Specific Actionable Recommendations (2-3 points)
        
        Student Feedback Summary: {all_text if all_text else "No detailed text feedback available."}
        
        Format the response as a structured professional report (200-250 words).
        Be specific, constructive, and actionable.
        """
        
        try:
            response = self.model.generate_content(prompt)
            return response.text
        except Exception as e:
            print(f"Error generating insights: {e}")
            return self._get_default_insights(performance_score)
    
    def _get_default_insights(self, performance_score):
        """Generate default insights based on performance score"""
        if performance_score >= 80:
            return """
            PERFORMANCE ANALYSIS:
            
            Key Strengths:
            • Consistently high performance across all evaluation metrics
            • Strong student engagement and positive feedback
            • Effective teaching methodology and communication
            
            Areas for Improvement:
            • Continue maintaining current standards
            • Explore innovative teaching methods
            • Consider mentoring junior faculty
            
            Recommendations:
            • Share best practices with department colleagues
            • Participate in advanced pedagogical workshops
            • Develop case studies or teaching materials for wider use
            """
        elif performance_score >= 60:
            return """
            PERFORMANCE ANALYSIS:
            
            Key Strengths:
            • Good overall teaching performance
            • Adequate subject knowledge and delivery
            • Positive student interactions
            
            Areas for Improvement:
            • Enhance student engagement techniques
            • Improve clarity in complex topic explanations
            • Increase responsiveness to student queries
            
            Recommendations:
            • Attend teaching methodology workshops
            • Incorporate more interactive learning activities
            • Seek feedback more frequently and implement suggestions
            """
        else:
            return """
            PERFORMANCE ANALYSIS:
            
            Key Strengths:
            • Dedicated to teaching responsibilities
            • Shows commitment to student learning
            • Willing to improve
            
            Areas for Improvement:
            • Significantly improve teaching clarity and methodology
            • Enhance student engagement and interaction
            • Better time management and course organization
            
            Recommendations:
            • Participate in comprehensive teaching skills training
            • Collaborate with high-performing colleagues for mentorship
            • Implement structured lesson planning and organization
            """
