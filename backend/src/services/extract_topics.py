# backend/src/services/extract_topics.py
import json
from .llm_loader import llm
from ..utils import clean_json_response

# =====================================================================================
# DYNAMIC TOPIC GENERATION
# =====================================================================================

TOPIC_GENERATION_PROMPT = """
**Your Task:** You are an expert analyst. Your task is to identify the 3-5 most important, high-level topics from the provided podcast transcript.

**Instructions:**
1.  Read the transcript carefully.
2.  Identify abstract and concise topics (2-4 words each). Examples: "Dependency Management", "Python Best Practices".
3.  Return your response as a valid JSON array of strings.
4.  **IMPORTANT:** The output must be ONLY the JSON array, with no other text, explanations, or markdown.

**Transcript:**
'''{transcript}'''

**Your JSON Response:**
"""

def extract_topics(transcript: str, max_topics: int = 5) -> list[str]:
    """Generates a list of relevant topics from a transcript using the local LLM."""
    prompt = TOPIC_GENERATION_PROMPT.format(transcript=transcript)

    # A lower temperature is used for more deterministic and structured output.
    response = llm(prompt, temperature=0.1, max_new_tokens=100)

    topics = clean_json_response(response)
    return topics[:max_topics]
