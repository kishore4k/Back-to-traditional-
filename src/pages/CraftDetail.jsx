import { useState, useEffect } from 'react';
import { useParams, Link } from 'react-router-dom';
import { getCraftById, getCraftLessons } from '../services/craftService';
import { getProgressPercentage } from '../services/progressService';
import LearningPath from '../components/LearningPath';
import './CraftDetail.css';

export default function CraftDetail() {
  const { craftId } = useParams();
  const [craft, setCraft] = useState(null);
  const [loading, setLoading] = useState(true);
  const [lessons, setLessons] = useState([]);
  const [error, setError] = useState(null);
  const progress = getProgressPercentage(craftId, lessons.length);

  useEffect(() => {
    let active = true;
    async function loadCraft() {
      try {
        setLoading(true);
        setError(null);
        const [data, path] = await Promise.all([getCraftById(craftId), getCraftLessons(craftId)]);
        if (active) { setCraft(data); setLessons(path); }
      } catch (err) {
        if (active) setError(err.message);
      } finally {
        if (active) setLoading(false);
      }
    }
    
    loadCraft();
    return () => { active = false; };
  }, [craftId]);

  if (loading) {
    return (
      <div className="container" style={{ padding: '3rem 1.5rem', textAlign: 'center' }}>
        <div className="loading-state">Loading craft details...</div>
      </div>
    );
  }

  if (error || !craft) {
    return (
      <div className="container" style={{ padding: '3rem 1.5rem', textAlign: 'center' }}>
        <h1>{error ? "Unable to load craft" : "Craft Not Found"}</h1>
        <p>{error || "The craft you are looking for does not exist."}</p>
        <Link to="/crafts">Return to Crafts</Link>
      </div>
    );
  }

  return (
    <div className="craft-detail">
      <div className="craft-hero">
        <img className="craft-hero-image" src={craft.image} alt={craft.imageAlt} />
        <span className="craft-hero-credit">Craft illustration</span>
        <div className="craft-hero-overlay">
          <div className="container">
            <h1 className="craft-hero-title">{craft.name}</h1>
            <p className="craft-hero-region">{craft.region}</p>
          </div>
        </div>
      </div>

      <div className="container">
        <div className="craft-content">
          <div className="craft-info">
            <section className="craft-section">
              <h2>About</h2>
              <p>{craft.description || craft.history || `Learn about ${craft.craft_name || craft.name}`}</p>
              
              {craft.aliases && craft.aliases.length > 0 && (
                <div className="craft-metadata">
                  <strong>Also known as:</strong> {craft.aliases.join(', ')}
                </div>
              )}
              
              {craft.category && (
                <div className="craft-metadata">
                  <strong>Category:</strong> {craft.category}
                </div>
              )}
            </section>

            {craft.location && (
              <section className="craft-section">
                <h2>Origin</h2>
                <div className="location-info">
                  {craft.location.state && <p><strong>State:</strong> {craft.location.state}</p>}
                  {craft.location.district && <p><strong>District:</strong> {craft.location.district}</p>}
                  {craft.location.traditional_center && <p><strong>Traditional Center:</strong> {craft.location.traditional_center}</p>}
                </div>
              </section>
            )}

            {craft.gi && (
              <section className="craft-section">
                <h2>GI (Geographical Indication) Status</h2>
                <div className="gi-info">
                  <p><strong>Status:</strong> <span className="gi-badge">{craft.gi.status}</span></p>
                  {craft.gi.certificate_number && <p><strong>Certificate No:</strong> {craft.gi.certificate_number}</p>}
                  {craft.gi.certificate_date && <p><strong>Certificate Date:</strong> {craft.gi.certificate_date}</p>}
                  {craft.gi.applicant && <p><strong>Applicant:</strong> {craft.gi.applicant}</p>}
                  {craft.gi.geographical_area && <p><strong>Geographical Area:</strong> {craft.gi.geographical_area}</p>}
                </div>
              </section>
            )}

            {craft.materials && craft.materials.length > 0 && (
              <section className="craft-section">
                <h2>Materials</h2>
                <div className="materials-list">
                  {craft.materials.slice(0, 5).map((material, index) => (
                    <div key={index} className="material-item">
                      <strong>{Array.isArray(material) ? material[0] : typeof material === "object" ? material.name || JSON.stringify(material) : material}</strong>
                      {Array.isArray(material) && material[1] && (
                        <p className="material-desc">{material[1]}</p>
                      )}
                    </div>
                  ))}
                  {craft.materials.length > 5 && (
                    <p className="more-info">...and {craft.materials.length - 5} more materials</p>
                  )}
                </div>
              </section>
            )}

            {craft.techniques && craft.techniques.length > 0 && (
              <section className="craft-section">
                <h2>Key Techniques</h2>
                <div className="techniques-list">
                  {craft.techniques.map((tech, index) => (
                    <div key={index} className="technique-item">
                      <strong>{tech.name || (typeof tech === "string" ? tech : tech.technique || JSON.stringify(tech))}</strong>
                      {tech.description && <p>{tech.description}</p>}
                    </div>
                  ))}
                </div>
              </section>
            )}

            {craft.cultural_significance && (
              <section className="craft-section">
                <h2>Cultural Significance</h2>
                <p>{craft.cultural_significance}</p>
              </section>
            )}

            <section className="craft-section">
              <h2>Learn More</h2>
              <p>
                Ask questions about {craft.craft_name || craft.name} using the "Ask the Artisan" feature to explore
                documented knowledge about this traditional craft.
              </p>
              <Link 
                to={`/ask?craft=${craft.craft_id}`}
                className="ask-link-button"
              >
                Ask the Artisan about {craft.craft_name || craft.name}
              </Link>
            </section>

            {progress > 0 && (
              <div className="progress-indicator">
                <div className="progress-header">
                  <span className="progress-label">Your Progress</span>
                  <span className="progress-percentage">{progress}%</span>
                </div>
                <div className="progress-bar">
                  <div className="progress-fill" style={{ width: `${progress}%` }}></div>
                </div>
              </div>
            )}
          </div>

          <div className="craft-learning">
            {lessons.length ? <LearningPath craftId={craftId} lessons={lessons} /> : <p>Detailed lessons are not yet available for this craft.</p>}
            {craft.references?.length > 0 && <section className="craft-section references-section"><h2>Research references</h2>{craft.references.filter(r => r && typeof r === "object" && /^https?:\/\//i.test(r.url || "")).map((r,i) => <p key={i}><a href={r.url} target="_blank" rel="noopener noreferrer">{r.title || r.name || r.url}</a></p>)}</section>}
            
            {craft.media && ((craft.media.images?.length || 0) + (craft.media.videos?.length || 0)) > 0 && (
              <section className="craft-section references-section">
                <h2>References & Resources</h2>
                <div className="references-list">
                  {(craft.media.images || []).filter(img => /^https?:\/\//i.test(img.url || "")).map((img, index) => (
                    <div key={index} className="reference-item">
                      <a href={img.url} target="_blank" rel="noopener noreferrer">
                        <strong>{img.source}</strong>
                      </a>
                      <p>{img.description}</p>
                    </div>
                  ))}
                  {craft.media.videos && craft.media.videos.filter(video => /^https?:\/\//i.test(video.url || "")).map((video, index) => (
                    <div key={`video-${index}`} className="reference-item">
                      <a href={video.url} target="_blank" rel="noopener noreferrer">
                        <strong>{video.source}</strong>
                      </a>
                      <p>{video.description}</p>
                    </div>
                  ))}
                </div>
              </section>
            )}
          </div>
        </div>
      </div>
    </div>
  );
}
