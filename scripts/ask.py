"""Sanity check: ask the bot a question and print the answer with cited URLs.

    python -m scripts.ask "How do I add a YouTube video?"
"""
import re
import sys

from google import genai
from google.genai import types

from src.config import load_config

SYSTEM_PROMPT = """You are OptiBot, the customer-support bot for OptiSigns.com.
• Tone: helpful, factual, concise.
• Only answer using the uploaded docs.
• Max 5 bullet points; else link to the doc.
• Cite up to 3 "Article URL:" lines per reply."""


def main(question: str) -> None:
    cfg = load_config()
    client = genai.Client(
        api_key=cfg.gemini_api_key, 
        http_options=types.HttpOptions(api_version="v1beta")
    )
    response = client.models.generate_content(
        model=cfg.gemini_model,
        contents=question,
        config=types.GenerateContentConfig(
            system_instruction=SYSTEM_PROMPT,
            tools=[types.Tool(file_search=types.FileSearch(file_search_store_names=[cfg.store_name]))],
        ),
    )
    print(response.text)
    meta = response.candidates[0].grounding_metadata
    urls: list[str] = []
    for chunk in (meta.grounding_chunks if meta else None) or []:
        ctx = chunk.retrieved_context
        if ctx and ctx.text:
            urls += re.findall(r"Article URL:\s*(\S+)", ctx.text)
    print("\nRetrieved from:")
    for url in dict.fromkeys(urls):
        print(f"  Article URL: {url}")


if __name__ == "__main__":
    main(" ".join(sys.argv[1:]) or "How do I add a YouTube video?")
