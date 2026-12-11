import { Link } from 'react-router-dom';
import './Home.css';

export default function Home() {
  return (
    <div className="home">
      <section className="hero-section">
        <div className="container">
          <h1 className="hero-title">BACK TO TRADITIONAL</h1>
          <p className="hero-subtitle">Preserve Knowledge. Connect Generations.</p>
          <p className="hero-description">
            An AI-powered platform that preserves traditional craft knowledge
            and makes it accessible to the next generation.
          </p>
          <div className="hero-actions">
            <Link to="/crafts" className="btn-primary">
              Explore Crafts
            </Link>
            <a href="#how-it-works" className="btn-secondary">
              How It Works
            </a>
          </div>
        </div>
      </section>

      <section className="process-section">
        <div className="container">
          <div className="process-flow">
            <div className="process-step">
              <div className="process-icon">📝</div>
              <div className="process-label">CAPTURE</div>
            </div>
            <div className="process-arrow">→</div>
            <div className="process-step">
              <div className="process-icon">💾</div>
              <div className="process-label">PRESERVE</div>
            </div>
            <div className="process-arrow">→</div>
            <div className="process-step">
              <div className="process-icon">📚</div>
              <div className="process-label">LEARN</div>
            </div>
            <div className="process-arrow">→</div>
            <div className="process-step">
              <div className="process-icon">💬</div>
              <div className="process-label">ASK</div>
            </div>
            <div className="process-arrow">→</div>
            <div className="process-step">
              <div className="process-icon">🎨</div>
              <div className="process-label">PRACTICE</div>
            </div>
          </div>
        </div>
      </section>

      <section className="content-section">
        <div className="container">
          <div className="content-grid">
            <div className="content-card">
              <h2 className="content-title">The Problem</h2>
              <p className="content-text">
                Traditional craft knowledge is disappearing. As artisans age, their accumulated
                wisdom and techniques risk being lost forever. Younger generations often lack
                access to this knowledge in structured, accessible formats.
              </p>
            </div>

            <div className="content-card">
              <h2 className="content-title">Our Approach</h2>
              <p className="content-text">
                We preserve documented traditional craft knowledge in a digital format that
                makes it accessible to learners. Structured lessons combined with AI-powered
                assistance bridge the gap between generations.
              </p>
            </div>

            <div className="content-card" id="how-it-works">
              <h2 className="content-title">How AI Helps</h2>
              <p className="content-text">
                Our "Ask the Artisan" feature uses RAG (Retrieval Augmented Generation) to
                retrieve relevant documented knowledge and provide grounded answers with sources.
                AI doesn't replace the artisan—it makes their documented knowledge more accessible.
              </p>
            </div>

            <div className="content-card">
              <h2 className="content-title">Why Artisan Knowledge Matters</h2>
              <p className="content-text">
                Traditional crafts represent centuries of accumulated wisdom, cultural heritage,
                and sustainable practices. Preserving this knowledge ensures that future generations
                can learn from, build upon, and honor these time-tested traditions.
              </p>
            </div>
          </div>
        </div>
      </section>

      <section className="cta-section">
        <div className="container">
          <h2 className="cta-title">Start Your Learning Journey</h2>
          <p className="cta-text">
            Explore traditional crafts and learn from documented artisan knowledge
          </p>
          <Link to="/crafts" className="btn-primary">
            Explore Crafts
          </Link>
        </div>
      </section>
    </div>
  );
}
