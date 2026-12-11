import { Link } from 'react-router-dom';
import './Learning.css';

export default function Learning() {
  return (
    <div className="learning-page">
      <div className="container">
        <div className="learning-header">
          <h1 className="learning-title">Learning</h1>
          <p className="learning-subtitle">
            Your journey through traditional crafts
          </p>
        </div>

        <div className="learning-content">
          <div className="learning-card">
            <h2>Start Your Learning Journey</h2>
            <p>
              Explore traditional crafts and begin learning from documented
              artisan knowledge through structured lessons.
            </p>
            <Link to="/crafts" className="learning-button">
              Explore Crafts
            </Link>
          </div>

          <div className="learning-card">
            <h2>How to Learn Effectively</h2>
            <ul>
              <li>Follow the learning path sequentially</li>
              <li>Complete each lesson before moving forward</li>
              <li>Pay attention to common mistakes and expert tips</li>
              <li>Use "Ask the Artisan" when you have questions</li>
              <li>Practice the techniques as you learn</li>
            </ul>
          </div>

          <div className="learning-card">
            <h2>Learning Features</h2>
            <ul>
              <li><strong>Structured Lessons:</strong> Step-by-step learning paths</li>
              <li><strong>Progress Tracking:</strong> See what you've completed</li>
              <li><strong>Expert Tips:</strong> Learn from documented artisan wisdom</li>
              <li><strong>Common Mistakes:</strong> Avoid typical beginner errors</li>
              <li><strong>Ask the Artisan:</strong> Get answers to your questions</li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  );
}
