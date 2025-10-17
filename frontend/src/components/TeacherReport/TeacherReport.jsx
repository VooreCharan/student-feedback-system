import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './TeacherReport.css';

const TeacherReport = () => {
  const [teachers, setTeachers] = useState([]);
  const [selectedTeacher, setSelectedTeacher] = useState('');
  const [report, setReport] = useState(null);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState(null);
  const [emailSending, setEmailSending] = useState(false);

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

  const generateReport = async () => {
    if (!selectedTeacher) {
      alert('Please select a teacher');
      return;
    }

    setLoading(true);
    setError(null);
    setReport(null);

    try {
      const response = await axios.get(
        `http://localhost:5000/api/analytics/report/${selectedTeacher}`
      );
      setReport(response.data);
    } catch (err) {
      setError(err.response?.data?.error || 'Failed to generate report');
    } finally {
      setLoading(false);
    }
  };

  const sendEmailReport = async () => {
    if (!selectedTeacher) return;

    setEmailSending(true);
    try {
      await axios.post(
        `http://localhost:5000/api/analytics/email-report/${selectedTeacher}`
      );
      alert('Report sent successfully to teacher\'s email!');
    } catch (err) {
      alert(err.response?.data?.error || 'Failed to send email');
    } finally {
      setEmailSending(false);
    }
  };

  const getPerformanceColor = (percentage) => {
    if (percentage >= 80) return '#4CAF50';
    if (percentage >= 60) return '#FF9800';
    return '#f44336';
  };

  const getSentimentEmoji = (score) => {
    if (score >= 0.3) return '😊';
    if (score >= 0.1) return '🙂';
    if (score >= -0.1) return '😐';
    if (score >= -0.3) return '😕';
    return '😟';
  };

  return (
    <div className="teacher-report-container">
      <h2>📊 Teacher Performance Report</h2>

      <div className="report-controls">
        <div className="teacher-selector">
          <label>Select Teacher:</label>
          <select
            value={selectedTeacher}
            onChange={(e) => setSelectedTeacher(e.target.value)}
          >
            <option value="">-- Choose a teacher --</option>
            {teachers.map((teacher) => (
              <option key={teacher.teacher_id} value={teacher.teacher_id}>
                {teacher.name} - {teacher.department}
              </option>
            ))}
          </select>
        </div>

        <div className="action-buttons">
          <button
            onClick={generateReport}
            disabled={loading || !selectedTeacher}
            className="btn-generate"
          >
            {loading ? '⏳ Generating...' : '📈 Generate Report'}
          </button>

          {report && (
            <button
              onClick={sendEmailReport}
              disabled={emailSending}
              className="btn-email"
            >
              {emailSending ? '📧 Sending...' : '📧 Email Report'}
            </button>
          )}
        </div>
      </div>

      {error && (
        <div className="error-message">
          <span className="error-icon">⚠️</span>
          {error}
        </div>
      )}

      {loading && (
        <div className="loading-state">
          <div className="spinner"></div>
          <p>Analyzing feedback and generating report...</p>
        </div>
      )}

      {report && !loading && (
        <div className="report-content">
          <div className="report-header">
            <h3>{report.teacher_name}</h3>
            <p className="department">{report.teacher_department}</p>
            <p className="generated-date">
              Generated on: {new Date(report.generated_at).toLocaleString()}
            </p>
          </div>

          <div className="performance-overview">
            <div className="performance-circle-container">
              <div className="performance-circle">
                <svg viewBox="0 0 200 200">
                  <circle
                    cx="100"
                    cy="100"
                    r="80"
                    fill="none"
                    stroke="#e0e0e0"
                    strokeWidth="20"
                  />
                  <circle
                    cx="100"
                    cy="100"
                    r="80"
                    fill="none"
                    stroke={getPerformanceColor(report.performance_percentage)}
                    strokeWidth="20"
                    strokeDasharray={`${
                      (report.performance_percentage / 100) * 502.65
                    } 502.65`}
                    strokeLinecap="round"
                    transform="rotate(-90 100 100)"
                    className="progress-ring"
                  />
                  <text
                    x="100"
                    y="110"
                    textAnchor="middle"
                    fontSize="40"
                    fontWeight="bold"
                    fill={getPerformanceColor(report.performance_percentage)}
                  >
                    {report.performance_percentage.toFixed(1)}%
                  </text>
                </svg>
              </div>
              <p className="performance-label">Overall Performance</p>
            </div>

            <div className="metrics-grid">
              <div className="metric-card">
                <div className="metric-icon">📝</div>
                <div className="metric-value">{report.total_feedbacks}</div>
                <div className="metric-label">Total Feedback</div>
              </div>

              <div className="metric-card">
                <div className="metric-icon">⭐</div>
                <div className="metric-value">
                  {report.average_mcq_score.toFixed(2)}/5
                </div>
                <div className="metric-label">MCQ Average</div>
              </div>

              <div className="metric-card">
                <div className="metric-icon">
                  {getSentimentEmoji(report.average_sentiment)}
                </div>
                <div className="metric-value">
                  {report.average_sentiment.toFixed(2)}
                </div>
                <div className="metric-label">Sentiment Score</div>
              </div>
            </div>
          </div>

          <div className="feedback-distribution">
            <h4>📊 Feedback Distribution</h4>
            <div className="distribution-items">
              <div className="dist-item">
                <span className="dist-label">📋 MCQ Feedback</span>
                <div className="dist-bar-container">
                  <div
                    className="dist-bar mcq"
                    style={{
                      width: `${
                        (report.feedback_breakdown.mcq / report.total_feedbacks) *
                        100
                      }%`,
                    }}
                  ></div>
                </div>
                <span className="dist-count">{report.feedback_breakdown.mcq}</span>
              </div>

              <div className="dist-item">
                <span className="dist-label">💬 Text Feedback</span>
                <div className="dist-bar-container">
                  <div
                    className="dist-bar text"
                    style={{
                      width: `${
                        (report.feedback_breakdown.text / report.total_feedbacks) *
                        100
                      }%`,
                    }}
                  ></div>
                </div>
                <span className="dist-count">{report.feedback_breakdown.text}</span>
              </div>

              <div className="dist-item">
                <span className="dist-label">🎤 Voice Feedback</span>
                <div className="dist-bar-container">
                  <div
                    className="dist-bar voice"
                    style={{
                      width: `${
                        (report.feedback_breakdown.voice / report.total_feedbacks) *
                        100
                      }%`,
                    }}
                  ></div>
                </div>
                <span className="dist-count">{report.feedback_breakdown.voice}</span>
              </div>
            </div>
          </div>

          <div className="sentiment-distribution">
            <h4>😊 Sentiment Analysis</h4>
            <div className="sentiment-items">
              <div className="sentiment-item positive">
                <span className="sentiment-emoji">😊</span>
                <span className="sentiment-label">Positive</span>
                <span className="sentiment-count">
                  {report.sentiment_distribution.Positive || 0}
                </span>
              </div>

              <div className="sentiment-item neutral">
                <span className="sentiment-emoji">😐</span>
                <span className="sentiment-label">Neutral</span>
                <span className="sentiment-count">
                  {report.sentiment_distribution.Neutral || 0}
                </span>
              </div>

              <div className="sentiment-item negative">
                <span className="sentiment-emoji">😟</span>
                <span className="sentiment-label">Negative</span>
                <span className="sentiment-count">
                  {report.sentiment_distribution.Negative || 0}
                </span>
              </div>
            </div>
          </div>

          <div className="ai-insights">
            <h4>🤖 AI-Generated Insights & Recommendations</h4>
            <div className="insights-content">
              <pre>{report.insights}</pre>
            </div>
          </div>
        </div>
      )}
    </div>
  );
};

export default TeacherReport;
