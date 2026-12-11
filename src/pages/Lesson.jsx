import { useParams, Link, useNavigate } from 'react-router-dom';
import { useEffect, useState } from 'react';
import { getCraftById, getCraftLessons } from '../services/craftService';
import { markLessonComplete, isLessonComplete } from '../services/progressService';
import './Lesson.css';

export default function Lesson() {
  const { craftId, lessonId } = useParams();
  const navigate = useNavigate();
  const [data, setData] = useState(null);
  const [error, setError] = useState(null);
  const [completed, setCompleted] = useState(null);
  useEffect(() => {
    let active = true;
    Promise.all([getCraftById(craftId), getCraftLessons(craftId)])
      .then(([craft, lessons]) => { if (active) { setData({craft, lessons}); setError(null); } })
      .catch(err => { if (active) setError(err.message); });
    return () => { active = false; };
  }, [craftId]);
  const craft = data?.craft;
  const lessons = data?.lessons || [];
  const index = lessons.findIndex(l => l.id === Number(lessonId));
  const lesson = lessons[index];
  const nextLesson = index >= 0 ? lessons[index + 1] : null;
  const previousLesson = index > 0 ? lessons[index - 1] : null;
  if (!data && !error) return <p className="container">Loading lesson...</p>;

  if (!lesson || !craft) {
    return (
      <div className="container" style={{ padding: '3rem 1.5rem', textAlign: 'center' }}>
        <h1>{error ? "Unable to load lesson" : "Lesson Not Found"}</h1>
        <p>The lesson you're looking for doesn't exist.</p>
        <Link to={`/crafts/${craftId}`}>Return to Craft</Link>
      </div>
    );
  }

  return (
    <div className="lesson-page">
      <div className="lesson-header">
        <div className="container">
          <Link to={`/crafts/${craftId}`} className="lesson-breadcrumb">
            ← Back to {craft.name}
          </Link>
          <div className="lesson-header-content">
            <div className="lesson-number">Lesson {lesson.number}</div>
            <h1 className="lesson-title">{lesson.title}</h1>
            <p className="lesson-description">{lesson.description}</p>
          </div>
        </div>
      </div>

      <div className="container">
        <div className="lesson-content">
          <div className="lesson-media">
            <img src={lesson.image} alt={lesson.imageAlt} decoding="async" />
            <span className="lesson-image-credit">Craft illustration</span>
          </div>

          <div className="lesson-section">
            <h2>Overview</h2>
            <p>{lesson.content}</p>
          </div>

          <div className="lesson-section">
            <h2>Key Points</h2>
            <ul className="lesson-keypoints">
              {lesson.keyPoints.map((point, index) => (
                <li key={index}>{point}</li>
              ))}
            </ul>
          </div>

          {lesson.materials && (
            <div className="lesson-section">
              <h2>Materials</h2>
              <ul>
                {lesson.materials.map((material, index) => (
                  <li key={index}>{material}</li>
                ))}
              </ul>
            </div>
          )}

          {lesson.tools && (
            <div className="lesson-section">
              <h2>Tools</h2>
              <ul>
                {lesson.tools.map((tool, index) => (
                  <li key={index}>{tool}</li>
                ))}
              </ul>
            </div>
          )}

          {(lesson.commonMistake || lesson.expertTip) && <div className="lesson-tips">
            <div className="lesson-tip mistake">
              <div className="tip-icon">⚠️</div>
              <div className="tip-content">
                <h3>Common Mistake</h3>
                <p>{lesson.commonMistake}</p>
              </div>
            </div>

            <div className="lesson-tip expert">
              <div className="tip-icon">💡</div>
              <div className="tip-content">
                <h3>Expert Tip</h3>
                <p>{lesson.expertTip}</p>
              </div>
            </div>
          </div>}

          <div className="lesson-actions">
            <button className="btn-ask-artisan" disabled={(completed === `${craftId}:${lesson.id}` || isLessonComplete(craftId, lesson.id))} onClick={() => { markLessonComplete(craftId, lesson.id); setCompleted(`${craftId}:${lesson.id}`); }}>{(completed === `${craftId}:${lesson.id}` || isLessonComplete(craftId, lesson.id)) ? "Completed ✓" : "Mark lesson complete"}</button>
            <div className="lesson-nav">
              {previousLesson ? (
                <Link
                  to={`/learn/${craftId}/${previousLesson.id}`}
                  className="btn-nav"
                >
                  ← Previous Lesson
                </Link>
              ) : (
                <div></div>
              )}

              {nextLesson && (
                <Link
                  to={`/learn/${craftId}/${nextLesson.id}`}
                  className="btn-nav btn-nav-next"
                >
                  Next Lesson →
                </Link>
              )}
            </div>

            <button
              onClick={() => navigate(`/ask?craft=${craftId}`)}
              className="btn-ask-artisan"
            >
              💬 Ask the Artisan
            </button>
          </div>
        </div>
      </div>
    </div>
  );
}
