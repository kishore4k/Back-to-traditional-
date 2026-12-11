import { useState, useEffect } from 'react';
import { getAllCrafts } from '../services/craftService';
import CraftCard from '../components/CraftCard';
import './Crafts.css';

export default function Crafts() {
  const [crafts, setCrafts] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState(null);

  useEffect(() => {
    async function loadCrafts() {
      try {
        setLoading(true);
        const data = await getAllCrafts();
        setCrafts(data);
      } catch (err) {
        setError('Failed to load crafts');
        console.error(err);
      } finally {
        setLoading(false);
      }
    }
    
    loadCrafts();
  }, []);

  if (loading) {
    return (
      <div className="crafts-page">
        <div className="container">
          <div className="crafts-header">
            <h1 className="crafts-title">Explore Traditional Crafts</h1>
          </div>
          <div className="loading-state">Loading crafts...</div>
        </div>
      </div>
    );
  }

  if (error) {
    return (
      <div className="crafts-page">
        <div className="container">
          <div className="crafts-header">
            <h1 className="crafts-title">Explore Traditional Crafts</h1>
          </div>
          <div className="error-state">{error}</div>
        </div>
      </div>
    );
  }

  return (
    <div className="crafts-page">
      <div className="container">
        <div className="crafts-header">
          <h1 className="crafts-title">Explore Traditional Crafts</h1>
          <p className="crafts-subtitle">
            Discover knowledge, techniques and stories preserved from traditional craft practices
          </p>
        </div>

        <div className="crafts-grid">
          {crafts.map((craft) => (
            <CraftCard key={craft.id} craft={craft} />
          ))}
        </div>
      </div>
    </div>
  );
}
