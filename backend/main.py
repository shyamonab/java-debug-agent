from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional
import httpx
import os
import json
import re

app = FastAPI(title="Java Debugging Assistant", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# --- Config ---
# Set one of these in your environment:
#   GROQ_API_KEY   → uses Groq (free tier available)
#   OPENAI_API_KEY → uses OpenAI
GROQ_API_KEY   = os.getenv("GROQ_API_KEY", "")
OPENAI_API_KEY = os.getenv("OPENAI_API_KEY", "")


class DebugRequest(BaseModel):
    code: str
    error: Optional[str] = None


class DebugResponse(BaseModel):
    issues: str
    fixed_code: str
    explanation: str


def build_prompt(code: str, error: Optional[str]) -> str:
    error_section = f"\n\nError message provided by user:\n{error}" if error else ""
    return (
        "You are a Java expert and debugging assistant.\n"
        "Analyze the following Java code carefully, identify all bugs, "
        "explain each issue clearly, and provide the corrected code.\n\n"
        "Respond ONLY with valid JSON in this exact format (no markdown, no extra text):\n"
        "{\n"
        '  "issues": "List every bug or problem found, numbered if multiple",\n'
        '  "fixed_code": "The complete corrected Java code",\n'
        '  "explanation": "A clear explanation of what was wrong and what was changed"\n'
        "}\n\n"
        f"Java code to analyze:\n```java\n{code}\n```"
        f"{error_section}"
    )


async def call_groq(prompt: str) -> dict:
    url = "https://api.groq.com/openai/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {GROQ_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": "llama3-70b-8192",
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.2,
        "max_tokens": 2048,
    }
    async with httpx.AsyncClient(timeout=60) as client:
        resp = await client.post(url, headers=headers, json=payload)
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"]


async def call_openai(prompt: str) -> str:
    url = "https://api.openai.com/v1/chat/completions"
    headers = {
        "Authorization": f"Bearer {OPENAI_API_KEY}",
        "Content-Type": "application/json",
    }
    payload = {
        "model": "gpt-4o-mini",
        "messages": [{"role": "user", "content": prompt}],
        "temperature": 0.2,
        "max_tokens": 2048,
    }
    async with httpx.AsyncClient(timeout=60) as client:
        resp = await client.post(url, headers=headers, json=payload)
        resp.raise_for_status()
        return resp.json()["choices"][0]["message"]["content"]


def parse_llm_response(raw: str) -> dict:
    """Extract JSON from the LLM response, handling markdown fences gracefully."""
    # Strip markdown code fences if present
    cleaned = re.sub(r"```(?:json)?", "", raw).strip()
    try:
        return json.loads(cleaned)
    except json.JSONDecodeError:
        # Fallback: wrap raw response
        return {
            "issues": "Could not parse structured response from LLM.",
            "fixed_code": "",
            "explanation": raw,
        }


@app.get("/")
async def root():
    return {"message": "Java Debugging Assistant API is running. POST to /debug"}


@app.post("/debug", response_model=DebugResponse)
async def debug_java(request: DebugRequest):
    if not request.code.strip():
        raise HTTPException(status_code=400, detail="Code cannot be empty.")

    if not GROQ_API_KEY and not OPENAI_API_KEY:
        raise HTTPException(
            status_code=500,
            detail="No API key configured. Set GROQ_API_KEY or OPENAI_API_KEY as an environment variable.",
        )

    prompt = build_prompt(request.code, request.error)

    try:
        if GROQ_API_KEY:
            raw = await call_groq(prompt)
        else:
            raw = await call_openai(prompt)
    except httpx.HTTPStatusError as e:
        raise HTTPException(status_code=502, detail=f"LLM API error: {e.response.text}")
    except Exception as e:
        raise HTTPException(status_code=502, detail=f"LLM call failed: {str(e)}")

    parsed = parse_llm_response(raw)

    return DebugResponse(
        issues=parsed.get("issues", "No issues description returned."),
        fixed_code=parsed.get("fixed_code", ""),
        explanation=parsed.get("explanation", "No explanation returned."),
    )
