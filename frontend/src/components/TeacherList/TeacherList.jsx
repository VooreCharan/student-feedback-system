import React from 'react';
import './TeacherList.css';

const TeacherList = ({ teachers, onSelectTeacher, selectedTeacherId }) => {
  return (
    <div className="teacher-list-container">
      <h3>Select a Teacher</h3>
      <div className="teacher-grid">
        {teachers.map((teacher) => (
          <div
            key={teacher.teacher_id}
            className={`teacher-card ${
              selectedTeacherId === teacher.teacher_id ? 'selected' : ''
            }`}
            onClick={() => onSelectTeacher(teacher.teacher_id)}
          >
            <div className="teacher-avatar">
              {teacher.name.charAt(0).toUpperCase()}
            </div>
            <div className="teacher-info">
              <h4>{teacher.name}</h4>
              <p className="teacher-dept">{teacher.department}</p>
              <div className="teacher-subjects">
                {teacher.subjects && teacher.subjects.slice(0, 2).map((subject, index) => (
                  <span key={index} className="subject-tag">
                    {subject}
                  </span>
                ))}
              </div>
            </div>
          </div>
        ))}
      </div>
    </div>
  );
};

export default TeacherList;
