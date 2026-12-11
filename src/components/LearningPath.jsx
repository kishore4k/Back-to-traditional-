import { Link } from 'react-router-dom';
import { isLessonComplete } from '../services/progressService';
import './LearningPath.css';

export default function LearningPath({ craftId, lessons }) {
  return (
    <div className="learning-path">
      <h2 className="learning-path-title">Learning Path</h2>
      <div className="learning-path-steps">
        {lessons.map((lesson) => {
          const completed = isLessonComplete(craftId, lesson.id);
          return (
            <Link
              key={lesson.id}
              to={`/learn/${craftId}/${lesson.id}`}
              className={`learning-step ${completed ? 'completed' : ''}`}
            >
              <div className="learning-step-number">{lesson.number}</div>
              <div className="learning-step-content">
                <h3 className="learning-step-title">{lesson.title}</h3>
                <p className="learning-step-description">{lesson.description}</p>
              </div>
              <div className="learning-step-icon">
                {completed ? '✓' : '○'}
              </div>
            </Link>
          );
        })}
      </div>
    </div>
  );
}
