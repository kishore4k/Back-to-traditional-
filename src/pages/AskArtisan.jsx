import { useState, useEffect } from 'react';
import { useSearchParams } from 'react-router-dom';
import { askArtisan } from '../services/aiService';
import { getAllCrafts } from '../services/craftService';
import SourceCard from '../components/SourceCard';
import './AskArtisan.css';

const EXAMPLE_QUESTIONS = [
  'Why is this step performed first?',
  'What materials are required?',
  'What mistake should a beginner avoid?',
  'Why is this technique important?',
];

export default function AskArtisan() {
  const [searchParams, setSearchParams] = useSearchParams();
  const [crafts, setCrafts] = useState([]);
  useEffect(() => { getAllCrafts().then(setCrafts).catch(() => {}); }, []);
  const craftId = searchParams.get('craft');
  
  const [question, setQuestion] = useState('');
  const [loading, setLoading] = useState(false);
  const [response, setResponse] = useState(null);
  const [error, setError] = useState(null);

  const handleAsk = async (e) => {
    e.preventDefault();
    
    if (!question.trim()) {
      return;
    }

    setLoading(true);
    setError(null);
    setResponse(null);

    try {
      const result = await askArtisan(question, { craftId });
      if (result.error) setError(result.answer);
      else setResponse(result);
    } catch {
      setError('Failed to get response. Please try again.');
    } finally {
      setLoading(false);
    }
  };

  const handleExampleClick = (exampleQuestion) => {
    setQuestion(exampleQuestion);
  };

  return (
    <div className="ask-artisan-page">
      <div className="container">
        <div className="ask-artisan-header">
          <h1 className="ask-artisan-title">Ask the Artisan</h1>
          <p className="ask-artisan-subtitle">
            Ask questions about the craft and learn from documented artisan knowledge
          </p>
        </div>

        <div className="ask-artisan-content">
          <form onSubmit={handleAsk} className="ask-form">
            <label htmlFor="craft-select">Choose a craft (optional)</label>
            <select id="craft-select" value={craftId || ""} onChange={e => { setResponse(null); setSearchParams(e.target.value ? {craft:e.target.value} : {}); }} disabled={loading}>
              <option value="">All crafts</option>{crafts.map(c => <option key={c.id} value={c.id}>{c.name}</option>)}
            </select>
            <div className="ask-input-container">
              <textarea
                value={question}
                onChange={(e) => setQuestion(e.target.value)}
                placeholder="Ask a question about the craft..."
                className="ask-input"
                rows="4"
                maxLength={1000}
                aria-label="Question"
              />
            </div>
            <button
              type="submit"
              disabled={loading || !question.trim()}
              className="ask-button"
            >
              {loading ? 'Thinking...' : 'Ask Question'}
            </button>
          </form>

          {!response && !loading && (
            <div className="example-questions">
              <p className="example-label">Example questions:</p>
              <div className="example-buttons">
                {EXAMPLE_QUESTIONS.map((example, index) => (
                  <button
                    key={index}
                    onClick={() => handleExampleClick(example)}
                    className="example-button"
                  >
                    {example}
                  </button>
                ))}
              </div>
            </div>
          )}

          {loading && (
            <div className="loading-state">
              <div className="loading-spinner"></div>
              <p>Retrieving knowledge from artisan documentation...</p>
            </div>
          )}

          {error && (
            <div className="error-state">
              <p>{error}</p>
            </div>
          )}

          {response && (
            <div className="response-container">
              <div className="answer-section">
                <h2 className="answer-title">Answer</h2>
                <p className="answer-text">{response.answer}</p>
                <p className="info-note">{({ollama_faiss: "LangChain / FAISS + Ollama (local AI)", bedrock_rag: "Amazon Bedrock Knowledge Base", bedrock_faiss: "LangChain / FAISS + Amazon Bedrock", faiss_local: "LangChain / FAISS (local evidence)", error: "Service error"})[response.method] || "Local documented knowledge (extractive retrieval)"}</p>
              </div>

              {response.sources && response.sources.length > 0 && (
                <div className="sources-section">
                  <h2 className="sources-title">Sources</h2>
                  <p className="sources-subtitle">
                    This answer is based on documented artisan knowledge:
                  </p>
                  <div className="sources-grid">
                    {response.sources.map((source, index) => (
                      <SourceCard key={index} source={source} />
                    ))}
                  </div>
                </div>
              )}

              {(!response.sources || response.sources.length === 0) && !response.grounded && (
                <div className="no-sources-note">
                  <p>This question is outside the available craft knowledge base.</p>
                </div>
              )}

              <div className="ask-another">
                <button
                  onClick={() => {
                    setQuestion('');
                    setResponse(null);
                    setError(null);
                  }}
                  className="ask-another-button"
                >
                  Ask Another Question
                </button>
              </div>
            </div>
          )}

          {!response && !loading && !error && (
            <div className="info-box">
              <h3>How It Works</h3>
              <p>
                The "Ask the Artisan" feature uses RAG (Retrieval Augmented Generation)
                to retrieve relevant documented artisan knowledge and provide grounded
                answers with clear sources.
              </p>
              <p className="info-note">
                <strong>Note:</strong> AI does not replace the artisan. It helps make
                documented artisan knowledge more accessible to learners.
              </p>
            </div>
          )}
        </div>
      </div>
    </div>
  );
}
