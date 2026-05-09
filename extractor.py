from pathlib import Path

from config import client, MODEL

TEMPLATE_PATH = Path(__file__).parent / "prompt_template.txt"


def extract_grants(article_text: str) -> list[str]:
    template = TEMPLATE_PATH.read_text()
    prompt = template.format(article_text=article_text)
    print("Sending article to model for grant extraction...")
    response = client.chat.completions.create(
        model=MODEL,
        messages=[{"role": "user", "content": prompt}],
        temperature=0.0,
    )
    raw = response.choices[0].message.content or ""
    return _parse_grants(raw)


def _parse_grants(raw: str) -> list[str]:
    lines = [line.strip() for line in raw.splitlines()]
    return [line for line in lines if line and line.lower() not in ("none", "n/a")]
