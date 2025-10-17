import React, { useState, useEffect } from 'react';
import axios from 'axios';
import VoiceRecorder from '../VoiceRecorder/VoiceRecorder';
import './FeedbackForm.css';

const FeedbackForm = () => {
  const [teachers, setTeachers] = useState([]);
  const [selectedTeacher, setSelectedTeacher] = useState(null);
  const [feedbackType, setFeedbackType] = useState('mcq');
  const [questions, setQuestions] = useState([]);
  const [answers, setAnswers] = useState([]);
  const [textFeedback, setTextFeedback] = useState('');
  const [loading, setLoading] = useState(false);
  const [submitted, setSubmitted] = useState(false);

  useEffect(() => {
    fetchTeachers();
  }, []);

  const fetchTeachers = async () => {
    try {
      const response = await axios.get('http://localhost:5000/api/teachers');
      setTeachers(response.data);
    } catch (error) {
      console.error('Error fetching teachers:', error);
    }
  };

  const handleTeacherSelect = async (teacherId) => {
    setSelectedTeacher(teacherId);
    
    if (feedbackType === 'mcq') {
      await loadQuestions(teacherId);
    }
  };

  const loadQuestions = async (teacherId) => {
    setLoading(true);
    try {
      const response = await axios.post(
        'http://localhost:5000/api/feedback/generate-questions',
        { teacher_id: teacherId }
      );
      
      setQuestions(response.data.questions);
      setAnswers(new Array(response.data.questions.length).fill(null));
    } catch (error) {
      console.error('Error loading questions:', error);
      alert('Error loading feedback questions');
    } finally {
      setLoading(false);
    }
  };

  const handleAnswerChange = (questionIndex, value) => {
    const newAnswers = [...answers];
    newAnswers[questionIndex] = value;
    setAnswers(newAnswers);
  };

  const submitMCQFeedback = async () => {
    if (answers.includes(null)) {
      alert('Please answer all questions');
      return;
    }

    setLoading(true);
    try {
      await axios.post(
        'http://localhost:5000/api/feedback/submit-mcq',
        {
          teacher_id: selectedTeacher,
          answers: answers
        },
        { withCredentials: true }
      );
      
      setSubmitted(true);
      setTimeout(() => {
        resetForm();
      }, 3000);
    } catch (error) {
      console.error('Error submitting feedback:', error);
      alert('Error submitting feedback');
    } finally {
      setLoading(false);
    }
  };

  const submitTextFeedback = async () => {
    if (!textFeedback.trim()) {
      alert('Please enter your feedback');
      return;
    }

    setLoading(true);
    try {
      await axios.post(
        'http://localhost:5000/api/feedback/submit-text',
        {
          teacher_id: selectedTeacher,
          text: textFeedback
        },
        { withCredentials: true }
      );
      
      setSubmitted(true);
      setTimeout(() => {
        resetForm();
      }, 3000);
    } catch (error) {
      console.error('Error submitting feedback:', error);
      alert('Error submitting feedback');
    } finally {
      setLoading(false);
    }
  };

  const submitVoiceFeedback = async (audioBlob) => {
    const formData = new FormData();
    formData.append('audio', audioBlob, 'feedback.webm');
    formData.append('teacher_id', selectedTeacher);

    setLoading(true);
    try {
      await axios.post(
        'http://localhost:5000/api/feedback/submit-voice',
        formData,
        {
          headers: { 'Content-Type': 'multipart/form-data' },
          withCredentials: true
        }
      );
      
      setSubmitted(true);
      setTimeout(() => {
        resetForm();
      }, 3000);
    } catch (error) {
      console.error('Error submitting voice feedback:', error);
      alert('Error submitting voice feedback');
    } finally {
      setLoading(false);
    }
  };

  const resetForm = () => {
    setSelectedTeacher(null);
    setQuestions([]);
    setAnswers([]);
    setTextFeedback('');
    setSubmitted(false);
  };

  if (submitted) {
    return (
      <div className="feedback-success">
        <h2>✅ Thank You!</h2>
        <p>Your anonymous feedback has been submitted successfully.</p>
      </div>
    );
  }

  return (
    <div className="feedback-container">
      <h2>Anonymous Teacher Feedback</h2>
      
      {/* Teacher Selection */}
      <div className="teacher-selection">
        <label>Select Teacher:</label>
        <select 
          value={selectedTeacher || ''} 
          onChange={(e) => handleTeacherSelect(e.target.value)}
        >
          <option value="">-- Choose a teacher --</option>
          {teachers.map(teacher => (
            <option key={teacher.teacher_id} value={teacher.teacher_id}>
              {teacher.name} - {teacher.department}
            </option>
          ))}
        </select>
      </div>

      {selectedTeacher && (
        <>
          {/* Feedback Type Selection */}
          <div className="feedback-type-selector">
            <button 
              className={feedbackType === 'mcq' ? 'active' : ''}
              onClick={() => {
                setFeedbackType('mcq');
                loadQuestions(selectedTeacher);
              }}
            >
              📝 Multiple Choice
            </button>
            <button 
              className={feedbackType === 'text' ? 'active' : ''}
              onClick={() => setFeedbackType('text')}
            >
              💬 Text Feedback
            </button>
            <button 
              className={feedbackType === 'voice' ? 'active' : ''}
              onClick={() => setFeedbackType('voice')}
            >
              🎤 Voice Feedback
            </button>
          </div>

          {/* MCQ Form */}
          {feedbackType === 'mcq' && (
            <div className="mcq-form">
              {loading ? (
                <div className="loading">Loading questions...</div>
              ) : (
                <>
                  {questions.map((q, index) => (
                    <div key={q.id} className="question-block">
                      <p className="question-text">
                        {index + 1}. {q.question}
                      </p>
                      <div className="options">
                        {q.options.map((option, optIndex) => (
                          <label key={optIndex} className="option-label">
                            <input
                              type="radio"
                              name={`question-${index}`}
                              value={option.value}
                              onChange={() => handleAnswerChange(index, option.value)}
                            />
                            <span>{option.text}</span>
                          </label>
                        ))}
                      </div>
                    </div>
                  ))}
                  
                  {questions.length > 0 && (
                    <button 
                      className="btn-submit-feedback" 
                      onClick={submitMCQFeedback}
                      disabled={loading}
                    >
                      {loading ? 'Submitting...' : 'Submit Feedback'}
                    </button>
                  )}
                </>
              )}
            </div>
          )}

          {/* Text Feedback Form */}
          {feedbackType === 'text' && (
            <div className="text-form">
              <textarea
                placeholder="Share your feedback about the teacher's performance, teaching methods, and suggestions for improvement..."
                value={textFeedback}
                onChange={(e) => setTextFeedback(e.target.value)}
                rows="8"
              />
              <button 
                className="btn-submit-feedback" 
                onClick={submitTextFeedback}
                disabled={loading}
              >
                {loading ? 'Submitting...' : 'Submit Feedback'}
              </button>
            </div>
          )}

          {/* Voice Feedback Form */}
          {feedbackType === 'voice' && (
            <div className="voice-form">
              <p className="voice-instructions">
                Click the microphone button to record your voice feedback. 
                Speak clearly about the teacher's performance and teaching methods.
              </p>
              <VoiceRecorder onRecordingComplete={submitVoiceFeedback} />
            </div>
          )}
        </>
      )}
    </div>
  );
};

export default FeedbackForm;
