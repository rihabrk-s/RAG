"""
generation.py — Génération de réponses LLM enrichies par RAG
Supporte : Groq (gratuit), OpenAI, Anthropic, mode démo sans clé API.
"""
import os

OPENAI_API_KEY    = os.getenv("OPENAI_API_KEY", "")
GROQ_API_KEY      = os.getenv("GROQ_API_KEY", "")
ANTHROPIC_API_KEY = os.getenv("ANTHROPIC_API_KEY", "")
LLM_MODEL         = os.getenv("LLM_MODEL", "gpt-3.5-turbo")
LLM_MAX_TOKENS    = int(os.getenv("LLM_MAX_TOKENS", "512"))
LLM_TEMPERATURE   = float(os.getenv("LLM_TEMPERATURE", "0.2"))

SYSTEM_PROMPT = (
    "Tu es un assistant pédagogique expert en stages et déclarations de stage. "
    "Réponds uniquement en te basant sur le contexte documentaire fourni. "
    "Si la réponse n'est pas dans le contexte, dis-le clairement. "
    "Sois concis, précis et réponds en français."
)


async def generate_answer(question: str, context: str) -> str:
    """Génère une réponse via LLM (Groq > OpenAI > Anthropic > démo)."""
    if GROQ_API_KEY:
        return await _call_groq(question, context)
    elif OPENAI_API_KEY:
        return await _call_openai(question, context)
    elif ANTHROPIC_API_KEY:
        return await _call_anthropic(question, context)
    else:
        return _demo_response(question, context)


async def _call_groq(question: str, context: str) -> str:
    from groq import AsyncGroq
    model = os.getenv("GROQ_MODEL", "llama3-8b-8192")
    client = AsyncGroq(api_key=GROQ_API_KEY)
    response = await client.chat.completions.create(
        model=model,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Contexte :\n{context}\n\nQuestion : {question}"},
        ],
        max_tokens=LLM_MAX_TOKENS,
        temperature=LLM_TEMPERATURE,
    )
    return response.choices[0].message.content.strip()


async def _call_openai(question: str, context: str) -> str:
    from openai import AsyncOpenAI
    client = AsyncOpenAI(api_key=OPENAI_API_KEY)
    response = await client.chat.completions.create(
        model=LLM_MODEL,
        messages=[
            {"role": "system", "content": SYSTEM_PROMPT},
            {"role": "user", "content": f"Contexte :\n{context}\n\nQuestion : {question}"},
        ],
        max_tokens=LLM_MAX_TOKENS,
        temperature=LLM_TEMPERATURE,
    )
    return response.choices[0].message.content.strip()


async def _call_anthropic(question: str, context: str) -> str:
    import anthropic
    model = os.getenv("ANTHROPIC_MODEL", "claude-haiku-4-5-20251001")
    client = anthropic.AsyncAnthropic(api_key=ANTHROPIC_API_KEY)
    message = await client.messages.create(
        model=model,
        max_tokens=LLM_MAX_TOKENS,
        system=SYSTEM_PROMPT,
        messages=[{"role": "user", "content": f"Contexte :\n{context}\n\nQuestion : {question}"}],
    )
    return message.content[0].text.strip()


def _demo_response(question: str, context: str) -> str:
    if context.strip():
        return (
            f"[Mode sans LLM] Voici les informations pertinentes trouvées :\n\n"
            f"{context[:600]}\n\n"
            "→ Ajoutez GROQ_API_KEY dans .env pour des réponses générées par LLM "
            "(gratuit sur console.groq.com)."
        )
    return "[Mode sans LLM] Aucune information pertinente trouvée dans la base documentaire."
