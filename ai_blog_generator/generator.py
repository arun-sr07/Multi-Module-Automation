import os
import time
import json
import requests
import textwrap
from typing import List, Dict, Tuple
from dotenv import load_dotenv
load_dotenv()

API_URL_TEMPLATE = "https://generativelanguage.googleapis.com/v1/{model}:generateContent"




def _get_headers():
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise EnvironmentError("Please set GEMINI_API_KEY in your environment.")
    return {"Content-Type": "application/json; charset=utf-8"}




def _model_endpoint(model_name: str = None):
    model_name = model_name or os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    if not model_name.startswith("models/"):
        model_path = f"models/{model_name}"
    else:
        model_path = model_name
    return API_URL_TEMPLATE.format(model=model_path)




def build_prompt(title: str, description: str, topic_hint: str = None) -> str:
    hint_part = f"\nFocus topics: {topic_hint}\n" if topic_hint else ""
    prompt = textwrap.dedent(f"""
    You are a helpful, expert technical blogger. Write a well-structured, readable article.
    Title: {title}
    Short description: {description}
    {hint_part}


    Requirements:
    - Include an introduction, multiple sections, and a takeaways section.
    - Include Markdown formatting and fenced code blocks.
    - Keep length between 800-1200 words.
    """)
    return prompt




def _call_gemini_via_http(prompt: str, model_name: str, temperature: float, max_output_tokens: int) -> str:
    endpoint = _model_endpoint(model_name)
    headers = _get_headers()
    params = {"key": os.getenv("GEMINI_API_KEY")}
    payload = {
        "contents": [{"role": "user", "parts": [{"text": prompt}]}],
        "generationConfig": {"temperature": temperature, "maxOutputTokens": max_output_tokens},
    }
    resp = requests.post(endpoint, headers=headers, params=params, json=payload, timeout=60)
    resp.raise_for_status()
    data = resp.json()
    text = None
    try:
        cands = data.get("candidates") or []
        if cands:
            parts = (cands[0].get("content") or {}).get("parts") or []
            if parts and isinstance(parts[0], dict):
                text = parts[0].get("text")
    except Exception:
        text = None
    if not text:
        text = data.get("text") or data.get("output")
    if not text:
        raise RuntimeError(f"Unexpected API response: {json.dumps(data)[:500]}")
    return text


def _call_gemini_via_sdk(prompt: str, model_name: str, temperature: float, max_output_tokens: int) -> str:
    import google.generativeai as genai
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise EnvironmentError("Please set GEMINI_API_KEY in your environment.")
    genai.configure(api_key=api_key)
    model = genai.GenerativeModel(model_name)
    resp = model.generate_content(
        prompt,
        generation_config={
            "temperature": temperature,
            "max_output_tokens": max_output_tokens,
        },
    )
    # SDK returns a response object with .text
    text = getattr(resp, "text", None)
    if not text:
        # Some SDK versions use candidates
        cands = getattr(resp, "candidates", None) or []
        if cands:
            parts = (cands[0].content.parts if hasattr(cands[0], "content") else [])
            if parts:
                text = getattr(parts[0], "text", None)
    if not text:
        raise RuntimeError("Empty response from Gemini SDK")
    return text


def call_gemini(prompt: str, temperature: float = 0.3, max_output_tokens: int = 1000) -> str:
    preferred = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")
    fallbacks = [preferred, "gemini-2.0-flash", "gemini-1.5-flash"]

    last_err = None
    # Try SDK first
    for model_name in fallbacks:
        try:
            return _call_gemini_via_sdk(prompt, model_name, temperature, max_output_tokens)
        except ImportError as e:
            last_err = e
            break  # SDK not installed; go to HTTP path
        except Exception as e:
            last_err = e
            continue

    # Then try HTTP path
    for model_name in fallbacks:
        try:
            return _call_gemini_via_http(prompt, model_name, temperature, max_output_tokens)
        except Exception as e:
            last_err = e
            continue

    # If everything failed
    raise last_err or RuntimeError("Failed to generate content with Gemini")




def sanitize_filename(s: str) -> str:
    return ''.join(ch.lower() if ch.isalnum() else '-' for ch in s)[:50]




def save_markdown(title: str, content: str, out_dir: str = "blog") -> str:
    os.makedirs(out_dir, exist_ok=True)
    filename = f"{sanitize_filename(title)}.md"
    path = os.path.join(out_dir, filename)
    with open(path, 'w', encoding='utf-8') as f:
        f.write(content)
    return path


def generate_from_list(titles: List[Dict[str, str]], out_dir: str = "blog", topic_hint: str = None) -> List[str]:
    saved_files = []
    for i, item in enumerate(titles, start=1):
        title = item.get("title")
        desc = item.get("description", "")
        prompt = build_prompt(title, desc, topic_hint)
        print(f"Generating {i}/{len(titles)}: {title}")


        try:
            content = call_gemini(prompt)
        except Exception as e:
            content = f"Error generating blog for {title}: {e}"
        file_path = save_markdown(title, content, out_dir)
        saved_files.append(file_path)
        time.sleep(1)

    return saved_files


# ---------------- Outline-first workflow helpers ----------------

def length_to_constraints(length: str) -> Tuple[str, int]:
    length = (length or "medium").lower()
    if length == "short":
        return ("~600-900 words", 800)
    if length == "long":
        return ("~1200-1800 words", 1600)
    return ("~900-1200 words", 1200)


def build_outline_prompt(title: str, description: str, topic_hint: str = None, length: str = "medium") -> str:
    length_text, _ = length_to_constraints(length)
    hint_part = f"\nFocus topics: {topic_hint}\n" if topic_hint else ""
    return textwrap.dedent(f"""
    You are an expert technical blogger. Create a clean Markdown outline for an article.
    Title: {title}
    Short description: {description}
    {hint_part}

    Requirements:
    - Output ONLY an outline with Markdown headings.
    - Start with an Introduction section and end with Key Takeaways.
    - Use 4-6 main sections with 2-4 bullet points each.
    - Do not write the full article yet.
    - Target final article length: {length_text}.
    """)


def parse_outline_sections(outline_md: str) -> List[str]:
    lines = [ln.strip() for ln in outline_md.splitlines()]
    sections: List[str] = []
    current: List[str] = []
    for ln in lines:
        if ln.startswith('#'):
            if current:
                sections.append('\n'.join(current).strip())
                current = []
        if ln:
            current.append(ln)
    if current:
        sections.append('\n'.join(current).strip())
    # Filter tiny sections
    return [s for s in sections if len(s.split()) > 2]


def build_article_prompt(title: str, description: str, selected_sections: List[str], topic_hint: str = None, length: str = "medium") -> str:
    length_text, max_tokens = length_to_constraints(length)
    hint_part = f"\nFocus topics: {topic_hint}\n" if topic_hint else ""
    section_block = '\n\n'.join(selected_sections) if selected_sections else ""
    return textwrap.dedent(f"""
    You are a helpful, expert technical blogger. Expand the provided outline sections into a complete article.
    Title: {title}
    Short description: {description}
    {hint_part}

    Outline sections to cover:
    {section_block}

    Requirements:
    - Produce a full article in Markdown with headings and fenced code blocks where relevant.
    - Keep the structure coherent; include Introduction and Key Takeaways.
    - Target length: {length_text}.
    - Be precise, practical, and example-driven.
    """)


def generate_outline(title: str, description: str, topic_hint: str = None, length: str = "medium") -> List[str]:
    prompt = build_outline_prompt(title, description, topic_hint, length)
    outline = call_gemini(prompt, temperature=0.2, max_output_tokens=800)
    return parse_outline_sections(outline)


def generate_article(title: str, description: str, selected_sections: List[str], topic_hint: str = None, length: str = "medium") -> str:
    prompt = build_article_prompt(title, description, selected_sections, topic_hint, length)
    text = call_gemini(prompt, temperature=0.35, max_output_tokens=1600)
    return text