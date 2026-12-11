// AI Service - Connected to FastAPI Backend
// Day 2: Integrated with backend API and knowledge retrieval
// Day 3+: Will use AWS Bedrock for RAG

const API_BASE_URL = import.meta.env.VITE_API_URL || 'http://localhost:8000';

export async function askArtisan(question, context = {}) {
  try {
    const response = await fetch(`${API_BASE_URL}/api/ask`, {
      method: 'POST',
      headers: { 
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ 
        question,
        craft_id: context.craftId || null,
        lesson_id: context.lessonId ? String(context.lessonId) : null
      }),
      signal: AbortSignal.timeout(210000)
    });

    if (!response.ok) {
      throw new Error(`API error: ${response.status}`);
    }

    const data = await response.json();
    
    // Transform backend response to match frontend format
    return {
      answer: data.answer,
      sources: data.sources.map(source => ({
        title: source.title,
        type: source.source_type,
        source_name: source.source_name,
        reference: source.reference || source.source_name,
        url: source.source_url
      })),
      grounded: data.grounded,
      method: data.method,
      retrievalMethod: data.retrieval_method
    };
  } catch (error) {
    console.error('Error calling Ask API:', error);
    
    // Return error response
    return {
      answer: 'Unable to connect to the knowledge service. Please try again later.',
      sources: [],
      grounded: false,
      error: true
    };
  }
}
