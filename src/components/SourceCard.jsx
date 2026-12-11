import './SourceCard.css';

export default function SourceCard({ source }) {
  return (
    <div className="source-card">
      <div className="source-header">
        <div className="source-type">{source.type}</div>
      </div>
      <h4 className="source-title">{source.title}</h4>
      <p className="source-reference">{source.source_name}</p>
      <p className="source-reference">{source.reference}</p>
      {/^https?:\/\//i.test(source.url || "") && <a href={source.url} target="_blank" rel="noopener noreferrer">Open source</a>}
    </div>
  );
}
