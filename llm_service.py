import json
from openai import OpenAI
from app.config import settings

client = OpenAI(api_key=settings.openai_api_key) if settings.openai_api_key else None

def call_json(system: str, user: str) -> dict:
    if not client:
        raise RuntimeError("OPENAI_API_KEY is not configured.")
    r = client.chat.completions.create(
        model=settings.openai_model,
        temperature=0.2,
        response_format={"type": "json_object"},
        messages=[{"role":"system","content":system},{"role":"user","content":user}]
    )
    return json.loads(r.choices[0].message.content)
