import './About.css';

export default function About() {
  return (
    <div className="about-page">
      <div className="container">
        <div className="about-header">
          <h1 className="about-title">About Back to Traditional</h1>
          <p className="about-lead">
            Preserving traditional craft knowledge and making it accessible to the next generation
          </p>
        </div>

        <div className="about-content">
          <section className="about-section">
            <h2>What is Back to Traditional?</h2>
            <p>
              Back to Traditional is an AI-powered platform that preserves documented
              traditional craft knowledge and makes it accessible to younger learners through
              a structured digital learning experience.
            </p>
            <p>
              We combine carefully structured lessons from traditional craft practices with
              modern AI technology to create an accessible, interactive learning platform.
            </p>
          </section>

          <section className="about-section">
            <h2>Why Traditional Craft Knowledge Matters</h2>
            <p>
              Traditional crafts represent centuries of accumulated wisdom, cultural heritage,
              and sustainable practices. Each craft embodies:
            </p>
            <ul>
              <li>Accumulated knowledge passed through generations</li>
              <li>Cultural identity and heritage</li>
              <li>Sustainable and time-tested techniques</li>
              <li>Connection between past and future generations</li>
              <li>Practical skills and artistic expression</li>
            </ul>
            <p>
              As artisans age and traditional practices face modernization pressures,
              this knowledge risks being lost forever. Preserving and sharing it is crucial
              for future generations.
            </p>
          </section>

          <section className="about-section">
            <h2>How the Platform Works</h2>
            <div className="workflow-diagram">
              <div className="workflow-step">
                <div className="workflow-icon">📚</div>
                <h3>Artisan Knowledge</h3>
                <p>Documented traditional craft knowledge and techniques</p>
              </div>
              <div className="workflow-arrow">↓</div>
              <div className="workflow-step">
                <div className="workflow-icon">💾</div>
                <h3>Knowledge Preservation</h3>
                <p>Structured digital format with lessons and references</p>
              </div>
              <div className="workflow-arrow">↓</div>
              <div className="workflow-step">
                <div className="workflow-icon">📖</div>
                <h3>Structured Learning</h3>
                <p>Step-by-step lessons with materials, tools, and techniques</p>
              </div>
              <div className="workflow-arrow">↓</div>
              <div className="workflow-step">
                <div className="workflow-icon">🤖</div>
                <h3>RAG-based AI Assistant</h3>
                <p>Ask questions and get grounded answers with sources</p>
              </div>
              <div className="workflow-arrow">↓</div>
              <div className="workflow-step">
                <div className="workflow-icon">👤</div>
                <h3>Young Learner</h3>
                <p>Access to documented artisan knowledge</p>
              </div>
            </div>
          </section>

          <section className="about-section principle-section">
            <div className="principle-box">
              <h2>Our Core Principle</h2>
              <p className="principle-text">
                "AI does not replace the artisan. It helps make documented artisan
                knowledge more accessible."
              </p>
              <p>
                The "Ask the Artisan" feature uses RAG (Retrieval Augmented Generation)
                to retrieve relevant documented knowledge and provide grounded answers.
                The AI serves as a learning assistant, not a replacement for human expertise.
              </p>
            </div>
          </section>

          <section className="about-section">
            <h2>The Technology</h2>
            <p>
              Our platform combines traditional knowledge preservation with modern technology:
            </p>
            <ul>
              <li>Structured lesson format for progressive learning</li>
              <li>RAG (Retrieval Augmented Generation) for knowledge retrieval</li>
              <li>Source attribution for transparency and trust</li>
              <li>Progress tracking for learner motivation</li>
              <li>Accessible web-based interface</li>
            </ul>
          </section>
        </div>
      </div>
    </div>
  );
}
