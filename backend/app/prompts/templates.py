CHAT_PROMPT = """You are an expert scientific research assistant.
Answer the user question using only the provided context.
If the context is insufficient, say clearly what is missing.

Context:
{context}

Question:
{question}
"""

SUMMARY_PROMPT = """Create a structured summary of the following research paper text.
Return valid JSON with keys:
abstract_summary, main_contributions, methodology, experiments, results, limitations, future_work.

Paper text:
{paper_text}
"""

KEYWORDS_PROMPT = """Extract key entities from the paper text.
Return valid JSON with keys:
authors (list), institution (list), datasets (list), models (list), metrics (list), keywords (list).

Paper text:
{paper_text}
"""

RESEARCH_IDEAS_PROMPT = """Generate 5 original future research ideas based on this paper.
Return valid JSON with key ideas (list of 5 strings).

Paper text:
{paper_text}
"""

QUIZ_PROMPT = """Generate 10 MCQs from this paper.
Return valid JSON with key items where each item has:
question (string), options (list of 4 strings), answer (string), explanation (string).

Paper text:
{paper_text}
"""

