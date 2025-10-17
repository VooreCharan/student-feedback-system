-- Create extensions
CREATE EXTENSION IF NOT EXISTS "uuid-ossp";
CREATE EXTENSION IF NOT EXISTS "pgcrypto";

-- Teachers table
CREATE TABLE teachers (
    teacher_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    name VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    department VARCHAR(100),
    subjects TEXT[],
    employee_id VARCHAR(50) UNIQUE,
    created_at TIMESTAMP DEFAULT NOW(),
    updated_at TIMESTAMP DEFAULT NOW()
);

-- Students table (for authentication only)
CREATE TABLE students (
    student_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    username VARCHAR(100) UNIQUE NOT NULL,
    password_hash VARCHAR(255) NOT NULL,
    email VARCHAR(255) UNIQUE NOT NULL,
    roll_number VARCHAR(50) UNIQUE,
    department VARCHAR(100),
    created_at TIMESTAMP DEFAULT NOW()
);

-- Anonymous feedback table
CREATE TABLE feedback (
    feedback_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    teacher_id UUID REFERENCES teachers(teacher_id) ON DELETE CASCADE,
    anonymous_hash VARCHAR(64) NOT NULL,
    feedback_type VARCHAR(20) CHECK (feedback_type IN ('mcq', 'text', 'voice')),
    content JSONB NOT NULL,
    sentiment_score FLOAT,
    sentiment_label VARCHAR(20),
    submitted_at TIMESTAMP DEFAULT NOW(),
    processed BOOLEAN DEFAULT FALSE
);

-- Feedback sessions (tracking without identifying students)
CREATE TABLE feedback_sessions (
    session_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    session_token VARCHAR(64) UNIQUE NOT NULL,
    created_at TIMESTAMP DEFAULT NOW(),
    expires_at TIMESTAMP NOT NULL,
    is_active BOOLEAN DEFAULT TRUE
);

-- Performance reports
CREATE TABLE performance_reports (
    report_id UUID PRIMARY KEY DEFAULT uuid_generate_v4(),
    teacher_id UUID REFERENCES teachers(teacher_id) ON DELETE CASCADE,
    report_data JSONB NOT NULL,
    performance_percentage FLOAT,
    generated_at TIMESTAMP DEFAULT NOW(),
    sent_at TIMESTAMP
);

-- Indexes for performance
CREATE INDEX idx_feedback_teacher ON feedback(teacher_id);
CREATE INDEX idx_feedback_submitted ON feedback(submitted_at);
CREATE INDEX idx_feedback_type ON feedback(feedback_type);
CREATE INDEX idx_sessions_token ON feedback_sessions(session_token);
