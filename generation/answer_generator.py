import requests
import logging
import os

logger = logging.getLogger(__name__)

OLLAMA_URL = os.getenv("OLLAMA_URL", "http://localhost:11434/api/generate")
MODEL_NAME = os.getenv("OLLAMA_MODEL", "llama3")

def generate_answer(prompt: str) -> str:
    """
    Generate answer using Ollama LLM.
    Returns the generated answer or a fallback response on error.
    """
    payload = {
        "model": MODEL_NAME,
        "prompt": prompt,
        "stream": False,
        "options": {
            "temperature": 0.1,  # Lower temperature for more deterministic answers
            "top_p": 0.9,
            "num_predict": 500  # Limit response length
        }
    }

    try:
        logger.debug(f"Sending request to Ollama with model {MODEL_NAME}")
        response = requests.post(
            OLLAMA_URL,
            json=payload,
            timeout=180  # Increased timeout for large contexts
        )
        response.raise_for_status()
        
        result = response.json()
        answer = result.get("response", "").strip()
        
        if not answer:
            logger.warning("Empty response from Ollama")
            return "I don't know based on the provided documents."
        
        logger.debug(f"Generated answer (length: {len(answer)})")
        return answer
    
    except requests.exceptions.ConnectionError:
        logger.error("Cannot connect to Ollama. Is it running? Using fallback extraction.")
        # Fallback: extract answer directly from context
        return extract_answer_from_context(prompt)
    except requests.exceptions.Timeout:
        logger.error("Ollama request timed out. Using fallback extraction.")
        return extract_answer_from_context(prompt)
    except Exception as e:
        logger.error(f"Error generating answer: {e}. Using fallback extraction.")
        return extract_answer_from_context(prompt)

def extract_answer_from_context(prompt: str) -> str:
    """
    Fallback method to extract answer from context when LLM is not available.
    Uses simple keyword matching and context extraction.
    """
    # Extract question from prompt
    if "Question:" in prompt:
        question_part = prompt.split("Question:")[-1].split("Answer:")[0].strip()
    else:
        question_part = ""
    
    # Extract context
    if "Document Content:" in prompt:
        context = prompt.split("Document Content:")[-1].split("Question:")[0].strip()
    else:
        context = prompt
    
    # Simple extraction based on question keywords
    question_lower = question_part.lower()
    context_lower = context.lower()
    
    # Extract company name
    if "company" in question_lower or "working" in question_lower:
        import re
        # Look for company names - common patterns in resumes
        # Pattern 1: Look for complete company names on a single line
        # First, try to find lines that look like company names
        lines = context.split('\n')
        for line in lines:
            line = line.strip()
            words = line.split()
            # Check if line has 2-4 words, all starting with capital letters
            if 2 <= len(words) <= 4:
                if all(word and word[0].isupper() for word in words):
                    # Check if it contains common company indicators
                    line_lower = line.lower()
                    if any(indicator in line_lower for indicator in ['services', 'technologies', 'solutions', 'consultancy', 'corporation', 'consulting']):
                        # This looks like a company name
                        return line.strip()
        
        # Pattern 2: Full company names with suffixes using regex
        pattern1 = r'([A-Z][A-Za-z]+(?:\s+[A-Z][A-Za-z]+)*)\s+(?:Services|Technologies|Solutions|Consultancy|Corporation|Corp|Inc|LLC|Ltd|Company)'
        matches1 = re.findall(pattern1, context)
        if matches1:
            # Get the longest match (most complete)
            best_match = max(matches1, key=len)
            # Find the line and get full name including suffix
            for line in context.split('\n'):
                if best_match in line:
                    # Extract the full company name
                    words = line.split()
                    company_parts = []
                    for word in words:
                        company_parts.append(word)
                        # Stop when we hit a company suffix
                        if any(suffix in word for suffix in ['Services', 'Technologies', 'Solutions', 'Consultancy', 'Corporation']):
                            break
                    if len(company_parts) >= 2:
                        return ' '.join(company_parts).strip()
            # Fallback: return match with common suffix
            return best_match.strip()
        
        # Pattern 2: Look for "Tata Consultancy Services" type patterns
        pattern2 = r'([A-Z][a-z]+\s+[A-Z][a-z]+\s+[A-Z][a-z]+)'
        matches2 = re.findall(pattern2, context)
        if matches2:
            for match in matches2:
                if any(word in match for word in ['Consultancy', 'Services', 'Technologies']):
                    return match.strip()
        
        # Pattern 3: Look in experience section
        lines = context.split('\n')
        for i, line in enumerate(lines):
            line_stripped = line.strip()
            # Check if line looks like a company name (2-4 capitalized words)
            words = line_stripped.split()
            if 2 <= len(words) <= 4:
                if all(word[0].isupper() for word in words if word):
                    # Check if it's near experience keywords
                    nearby_text = ' '.join(lines[max(0, i-2):i+3]).lower()
                    if any(keyword in nearby_text for keyword in ['experience', 'present', '2020', 'working', 'company']):
                        return line_stripped
    
    # Extract name
    if "name" in question_lower:
        # Look for name patterns - usually at the start, all caps or title case
        lines = context.split('\n')
        for i, line in enumerate(lines[:15]):  # Check first 15 lines
            line = line.strip()
            words = line.split()
            # Name is usually 2-3 words, all starting with capital
            if 2 <= len(words) <= 3:
                if all(word and word[0].isupper() for word in words):
                    # Check if it's not a common header
                    if not any(header in line.upper() for header in ['DATA SCIENTIST', 'EXPERIENCE', 'EDUCATION', 'SKILLS', 'PROJECT']):
                        if len(line) > 5 and len(line) < 50:
                            return line
    
    # Extract email
    if "email" in question_lower:
        import re
        email_pattern = r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b'
        matches = re.findall(email_pattern, context)
        if matches:
            return matches[0]
    
    # Extract skills
    if "skill" in question_lower:
        # Look for skills section
        if "skill" in context_lower:
            skill_section = context_lower.split("skill")[-1][:500]
            # Extract capitalized words (likely skills)
            import re
            skills = re.findall(r'\b[A-Z][a-z]+(?:\s+[A-Z][a-z]+)*\b', skill_section)
            if skills:
                return ", ".join(skills[:5])
    
    # STRICT: Only return answer if we can clearly extract it
    # Don't return random sentences - be conservative
    
    # Check if question keywords are actually in context
    question_keywords = [w.lower() for w in question_part.split() if len(w) > 3]
    if not question_keywords:
        return "I don't know based on the provided documents."
    
    # Check if any question keywords appear in context
    context_lower = context.lower()
    has_relevant_keywords = any(keyword in context_lower for keyword in question_keywords)
    
    if not has_relevant_keywords:
        return "I don't know based on the provided documents."
    
    # Try to find sentences that contain question keywords
    sentences = context.split('.')
    relevant_sentences = []
    
    for sentence in sentences:
        sentence_lower = sentence.lower()
        # Count keyword matches
        matches = sum(1 for keyword in question_keywords if keyword in sentence_lower)
        if matches > 0 and len(sentence.strip()) > 10:
            relevant_sentences.append((sentence.strip(), matches))
    
    # Sort by relevance (most keyword matches first)
    relevant_sentences.sort(key=lambda x: x[1], reverse=True)
    
    if relevant_sentences:
        # Return the most relevant sentence
        return relevant_sentences[0][0][:300]
    
    # If we can't find a clear answer, return "I don't know"
    return "I don't know based on the provided documents."
