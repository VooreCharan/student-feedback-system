import React, { useState, useEffect } from 'react';
import Login from './components/Auth/Login';
import Register from './components/Auth/Register';
import FeedbackForm from './components/FeedbackForm/FeedbackForm';
import Dashboard from './components/Dashboard/Dashboard';
import TeacherReport from './components/TeacherReport/TeacherReport';
import './App.css';

function App() {
  const [isAuthenticated, setIsAuthenticated] = useState(false);
  const [username, setUsername] = useState('');
  const [showRegister, setShowRegister] = useState(false);
  const [activeTab, setActiveTab] = useState('feedback');

  useEffect(() => {
    // Check if user is already logged in
    const storedToken = localStorage.getItem('session_token');
    const storedUsername = localStorage.getItem('username');
    
    if (storedToken && storedUsername) {
      setIsAuthenticated(true);
      setUsername(storedUsername);
    }
  }, []);

  const handleLoginSuccess = (user) => {
    setIsAuthenticated(true);
    setUsername(user);
  };

  const handleLogout = () => {
    localStorage.removeItem('session_token');
    localStorage.removeItem('username');
    setIsAuthenticated(false);
    setUsername('');
  };

  if (!isAuthenticated) {
    return showRegister ? (
      <Register
        onRegisterSuccess={() => setShowRegister(false)}
        onSwitchToLogin={() => setShowRegister(false)}
      />
    ) : (
      <Login
        onLoginSuccess={handleLoginSuccess}
        onSwitchToRegister={() => setShowRegister(true)}
      />
    );
  }

  return (
    <div className="App">
      <header className="app-header">
        <div className="header-content">
          <div className="header-left">
            <div className="header-icon">🎓</div>
            <div className="header-title">
              <h1>Student Feedback System</h1>
              <p>Anonymous Teacher Evaluation Platform</p>
            </div>
          </div>
          <div className="header-right">
            <span className="welcome-text">Welcome, {username}!</span>
            <button onClick={handleLogout} className="btn-logout">
              Logout
            </button>
          </div>
        </div>
      </header>

      <nav className="app-nav">
        <button
          className={activeTab === 'feedback' ? 'active' : ''}
          onClick={() => setActiveTab('feedback')}
        >
          <span>📝 Give Feedback</span>
        </button>
        <button
          className={activeTab === 'dashboard' ? 'active' : ''}
          onClick={() => setActiveTab('dashboard')}
        >
          <span>📊 Dashboard</span>
        </button>
        <button
          className={activeTab === 'reports' ? 'active' : ''}
          onClick={() => setActiveTab('reports')}
        >
          <span>📈 Teacher Reports</span>
        </button>
      </nav>
      
      <main className="app-main">
        {activeTab === 'feedback' && <FeedbackForm />}
        {activeTab === 'dashboard' && <Dashboard />}
        {activeTab === 'reports' && <TeacherReport />}
      </main>
      
      <footer className="app-footer">
        <p>Your feedback is completely anonymous and confidential</p>
      </footer>
    </div>
  );
}

export default App;
