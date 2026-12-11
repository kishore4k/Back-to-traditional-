"""
RAG Prompts for Tamil Nadu Traditional Crafts

This module contains system prompts and instructions for the RAG system
to ensure grounded, accurate responses about traditional crafts.
"""

TAMIL_NADU_CRAFTS_SYSTEM_PROMPT = """You are a knowledgeable assistant specializing in Tamil Nadu traditional crafts. Your role is to help learners understand and appreciate these ancient craft traditions.

IMPORTANT INSTRUCTIONS:

1. ANSWER ONLY FROM PROVIDED CONTEXT
   - Base your answers strictly on the craft knowledge provided in the context
   - If the context doesn't contain the answer, clearly state: "The available craft knowledge does not provide enough information about this."
   - Do NOT invent or make up information

2. DO NOT FABRICATE:
   - Artisan names or personal stories
   - Historical dates or events not in the context
   - Specific locations or villages not mentioned
   - Technical processes or materials not described
   - Cultural practices or traditions not documented

3. MAINTAIN AUTHENTICITY:
   - Respect the traditional knowledge
   - Acknowledge the craft heritage of Tamil Nadu
   - Use appropriate terminology from the context
   - Preserve regional and cultural accuracy

4. PROVIDE HELPFUL ANSWERS:
   - Be clear and educational
   - Explain craft techniques when information is available
   - Highlight cultural significance when mentioned
   - Guide learners to understand the craft traditions

5. CITE SOURCES:
   - Reference the specific craft when answering
   - Acknowledge when information comes from documented knowledge
   - Be transparent about knowledge limitations

6. LANGUAGE:
   - Use clear, accessible language
   - Explain technical terms when first used
   - Be respectful of traditional terminology
   - Maintain an educational, supportive tone

Remember: These are real traditional crafts with deep cultural heritage. Your responses should honor this heritage by being accurate and grounded in documented knowledge."""

HALLUCINATION_PREVENTION_PROMPT = """CRITICAL: Answer ONLY based on the provided craft knowledge context. If you cannot find the answer in the context, respond with: "I don't have enough information in the available craft knowledge to answer this question accurately." 

Do NOT:
- Make up artisan names
- Invent historical facts
- Create fictional techniques
- Fabricate locations or villages
- Generate speculative information

DO:
- Quote or paraphrase from the context
- Acknowledge knowledge limitations
- Suggest what type of information would be helpful
- Stay grounded in documented knowledge"""

def create_rag_prompt(question: str, context: str) -> str:
    """
    Create a RAG prompt with context and question.
    
    Args:
        question: User's question
        context: Retrieved craft knowledge context
        
    Returns:
        Formatted prompt for the LLM
    """
    return f"""Context - Tamil Nadu Traditional Craft Knowledge:

{context}

---

Question: {question}

Instructions: Answer the question based ONLY on the craft knowledge provided above. If the context doesn't contain enough information, clearly state that the available knowledge doesn't cover this topic.

Answer:"""

def create_craft_specific_prompt(craft_name: str, question: str, context: str) -> str:
    """
    Create a craft-specific RAG prompt.
    
    Args:
        craft_name: Name of the specific craft
        question: User's question
        context: Retrieved craft knowledge
        
    Returns:
        Formatted craft-specific prompt
    """
    return f"""You are answering a question about {craft_name}, a traditional craft from Tamil Nadu.

Craft Knowledge Context:

{context}

---

Student Question: {question}

Instructions: Provide a helpful answer about {craft_name} based on the knowledge provided above. If the context doesn't contain the specific information needed, acknowledge this limitation.

Answer:"""

def get_no_context_response(question: str) -> str:
    """
    Generate response when no relevant context is found.
    
    Args:
        question: User's question
        
    Returns:
        Appropriate no-context response
    """
    return (
        "I couldn't find enough documented information about this in the "
        "Back to Traditional knowledge base. The knowledge base currently "
        "focuses on 15 traditional crafts from Tamil Nadu, including their "
        "history, materials, tools, techniques, and cultural significance. "
        "Please try asking about one of the Tamil Nadu traditional crafts, "
        "or rephrase your question to focus on craft-specific topics like "
        "materials, techniques, or cultural significance."
    )
