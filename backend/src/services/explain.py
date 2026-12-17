import re
from functools import lru_cache
from pathlib import Path

from ..config import EXPLANATIONS_DIR
from ..utils import clean_json_response, sample_text
from .llm_loader import generate


@lru_cache(maxsize=1)
def load_embeddings():
    """Loads the semantic search model the first time it is needed."""
    from sentence_transformers import SentenceTransformer

    return SentenceTransformer("all-MiniLM-L6-v2")


REVIEW_PROMPT = """
**Your Task:** You are an expert editor. Your goal is to review and refine the following explanation for clarity, depth, and accuracy.

**Instructions:**
1.  Read the explanation carefully.
2.  Identify any areas that are unclear, lack detail, or could be more accurate.
3.  Rewrite the explanation to be more comprehensive, engaging, and easy to understand.
4.  **IMPORTANT:** The output must be ONLY the refined explanation, with no other text, explanations, or markdown.

--------------------
**Original Explanation:**
'''{explanation}'''

**Your Refined Explanation:**
"""

KEY_POINTS_PROMPT = """
**Your Task:** You are an expert analyst. Your goal is to extract the key points from the provided transcript snippet.

**Instructions:**
1.  Read the snippet carefully.
2.  Identify the most important points, arguments, and conclusions.
3.  Return your response as a valid JSON array of strings.
4.  **IMPORTANT:** The output must be ONLY the JSON array, with no other text, explanations, or markdown.

--------------------
**Transcript Snippet:**
'''{snippet}'''

**Your JSON Response:**
"""

EXPLANATION_PROMPT = """
**Your Task:** You are an expert educator and analyst. Your goal is to write a comprehensive, in-depth, and easy-to-understand explanation of the following topic. Use the provided podcast transcript snippet and key points as a starting point.

**Instructions:**
1.  **Core Definition:** Start with a clear, concise definition of the topic.
2.  **Contextual Analysis:** Analyze the provided transcript snippet. Explain what is being discussed and how it relates to the core definition. Quote specific parts of the snippet to ground your analysis in the source material.
3.  **In-Depth Explanation:** Go beyond the snippet. Provide a thorough explanation of the topic, covering its key aspects, nuances, and why it is important. Use the provided key points to structure your explanation.
4.  **Broader Implications & Best Practices:** Discuss the broader implications of the topic. What are the best practices? Are there any common misconceptions or debates related to it?
5.  **Structured Response:** Use clear headings, paragraphs, and bullet points to create a well-organized and readable response.

--------------------
**Topic:** {topic}

**Reference Transcript Snippet:**
'''{snippet}'''

**Key Points to Address:**
{key_points}

**Your Comprehensive Explanation:**
"""

def extract_semantic_snippet(transcript: str, topic: str, top_k: int = 10) -> str:
    """Finds sentences semantically related to a topic using embeddings."""
    from sentence_transformers import util

    embedding_model = load_embeddings()
    topic_embedding = embedding_model.encode(topic, convert_to_tensor=True)
    sents = re.split(r'(?<=[.!?]) +', transcript)
    sent_embeddings = embedding_model.encode(sents, convert_to_tensor=True)

    cosine_scores = util.cos_sim(topic_embedding, sent_embeddings)[0]
    top_results = cosine_scores.topk(k=min(top_k, len(sents)))

    relevant_sents = [sents[i] for i in top_results.indices]
    return sample_text(" ".join(relevant_sents), max_chars=4000, parts=2)

def extract_key_points(snippet: str) -> list[str]:
    """Extracts key points from a snippet using the local LLM."""
    prompt = KEY_POINTS_PROMPT.format(snippet=snippet)
    response = generate(prompt, temperature=0.1, max_new_tokens=200)
    points = clean_json_response(response)
    return points

def explain_topic_with_local_llm(snippet: str, topic: str, key_points: list[str]) -> str:
    """Generates a detailed explanation using the local LLM."""
    prompt = EXPLANATION_PROMPT.format(topic=topic, snippet=snippet, key_points="\n".join(f"- {point}" for point in key_points))
    response = generate(prompt, temperature=0.7, top_p=0.9, max_new_tokens=700)
    return response.strip()

def review_explanation(explanation: str) -> str:
    """Reviews and refines an explanation using the local LLM."""
    prompt = REVIEW_PROMPT.format(explanation=explanation)
    response = generate(prompt, temperature=0.5, top_p=0.9, max_new_tokens=1000)
    return response.strip()

def explain_summary(task_id: str, clean_path: Path, topics: list[str]) -> Path:
    """Generates the full explanation by calling the local LLM for each topic."""
    out_path = EXPLANATIONS_DIR / f"{task_id}.txt"
    transcript = clean_path.read_text(encoding="utf-8")
    full_explanation = []
    for topic in topics:
        snippet = extract_semantic_snippet(transcript, topic)
        key_points = extract_key_points(snippet)
        initial_explanation = explain_topic_with_local_llm(snippet, topic, key_points)
        refined_explanation = review_explanation(initial_explanation)
        full_explanation.append(f"{topic}\n\n{refined_explanation}")
    out_path.write_text("\n\n\n".join(full_explanation), encoding="utf-8")
    return out_path
