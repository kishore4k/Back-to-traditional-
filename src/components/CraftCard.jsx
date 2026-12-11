import { Link } from 'react-router-dom';
import './CraftCard.css';

export default function CraftCard({ craft }) {
  return (
    <div className="craft-card">
      <div className="craft-card-image">
        <img src={craft.image} alt={craft.imageAlt} loading="lazy" decoding="async" />
        <span className="craft-image-credit">Craft illustration</span>
        <div className="craft-card-badge">{craft.status}</div>
      </div>
      <div className="craft-card-content">
        <h3 className="craft-card-title">{craft.name}</h3>
        <p className="craft-card-region">{craft.region}</p>
        <p className="craft-card-description">{craft.description}</p>
        <Link to={`/crafts/${craft.id}`} className="craft-card-button">
          Start Learning
        </Link>
      </div>
    </div>
  );
}
