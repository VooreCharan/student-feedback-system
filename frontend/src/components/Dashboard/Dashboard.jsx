import React, { useState, useEffect } from 'react';
import axios from 'axios';
import './Dashboard.css';

const Dashboard = () => {
  const [stats, setStats] = useState(null);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    fetchStats();
  }, []);

  const fetchStats = async () => {
    try {
      setLoading(true);
      setError(null);
      const response = await axios.get('http://localhost:5000/api/analytics/dashboard-stats');
      setStats(response.data);
    } catch (error) {
      console.error('Error fetching stats:', error);
      setError(error.response?.data?.error || 'Failed to load dashboard data');
    } finally {
      setLoading(false);
    }
  };

  if (loading) {
    return (
      <div className="loading-container">
        <div className="spinner"></div>
        <p>Loading dashboard...</p>
      </div>
    );
  }

  if (error) {
    return (
      <div className="error-container">
        <div className="error-icon">⚠️</div>
        <h3>Failed to load dashboard</h3>
        <p>{error}</p>
        <button onClick={fetchStats} className="retry-button">
          🔄 Retry
        </button>
      </div>
    );
  }

  if (!stats) {
    return (
      <div className="error-container">
        <div className="error-icon">📊</div>
        <h3>No data available</h3>
        <p>Start collecting feedback to see statistics</p>
      </div>
    );
  }

  return (
    <div className="dashboard-container">
      <h2>📊 System Dashboard</h2>
      
      <div className="stats-grid">
        <div className="stat-card">
          <div className="stat-icon">👨‍🏫</div>
          <div className="stat-value">{stats.total_teachers}</div>
          <div className="stat-label">Total Teachers</div>
        </div>

        <div className="stat-card">
          <div className="stat-icon">👨‍🎓</div>
          <div className="stat-value">{stats.total_students}</div>
          <div className="stat-label">Registered Students</div>
        </div>

        <div className="stat-card">
          <div className="stat-icon">📝</div>
          <div className="stat-value">{stats.total_feedback}</div>
          <div className="stat-label">Total Feedback</div>
        </div>

        <div className="stat-card">
          <div className="stat-icon">
            {stats.average_sentiment >= 0.1 ? '😊' : stats.average_sentiment <= -0.1 ? '😟' : '😐'}
          </div>
          <div className="stat-value">{stats.average_sentiment.toFixed(2)}</div>
          <div className="stat-label">Avg Sentiment</div>
          <div className="stat-sublabel">(-1 to +1 scale)</div>
        </div>
      </div>

      <div className="feedback-breakdown">
        <h3>📈 Feedback Distribution</h3>
        <div className="breakdown-items">
          <div className="breakdown-item">
            <div className="breakdown-icon">📋</div>
            <div className="breakdown-info">
              <span className="breakdown-label">MCQ Feedback</span>
              <strong className="breakdown-value">{stats.feedback_by_type.mcq || 0}</strong>
            </div>
            <div className="breakdown-progress">
              <div 
                className="breakdown-bar mcq-bar" 
                style={{
                  width: `${((stats.feedback_by_type.mcq || 0) / stats.total_feedback * 100) || 0}%`
                }}
              ></div>
            </div>
          </div>

          <div className="breakdown-item">
            <div className="breakdown-icon">💬</div>
            <div className="breakdown-info">
              <span className="breakdown-label">Text Feedback</span>
              <strong className="breakdown-value">{stats.feedback_by_type.text || 0}</strong>
            </div>
            <div className="breakdown-progress">
              <div 
                className="breakdown-bar text-bar" 
                style={{
                  width: `${((stats.feedback_by_type.text || 0) / stats.total_feedback * 100) || 0}%`
                }}
              ></div>
            </div>
          </div>

          <div className="breakdown-item">
            <div className="breakdown-icon">🎤</div>
            <div className="breakdown-info">
              <span className="breakdown-label">Voice Feedback</span>
              <strong className="breakdown-value">{stats.feedback_by_type.voice || 0}</strong>
            </div>
            <div className="breakdown-progress">
              <div 
                className="breakdown-bar voice-bar" 
                style={{
                  width: `${((stats.feedback_by_type.voice || 0) / stats.total_feedback * 100) || 0}%`
                }}
              ></div>
            </div>
          </div>
        </div>
      </div>

      {stats.total_feedback === 0 && (
        <div className="no-feedback-message">
          <div className="message-icon">📢</div>
          <h3>No feedback collected yet</h3>
          <p>Start by selecting a teacher and providing anonymous feedback!</p>
        </div>
      )}
    </div>
  );
};

export default Dashboard;
