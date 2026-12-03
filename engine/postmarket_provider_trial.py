"""Prepare a bounded DeepSeek brief and render the Codex trial carousel."""
import argparse
import json
import os
from pathlib import Path

from provider_usage import deepseek_request


def prepare(directory):
    facts = json.loads(os.environ["SESSION_FACTS"])
    if not isinstance(facts, dict) or not facts.get("date") or not facts.get("verified_facts"):
        raise SystemExit("Supply a session date and verified market facts.")
    request = {
        "model": "deepseek-flash",
        "thinking": {"type": "disabled"},
        "max_tokens": 1800,
        "response_format": {"type": "json_object"},
        "messages": [
            {"role": "system", "content": (
                "Draft an eight-slide Indian post-market carousel for The Rupee Magazine. "
                "Use only the verified facts provided. Omit figures without verification. "
                "No trading calls or forecasts. Return JSON with a headline and a slides array "
                "of eight objects, each with a headline and short body. "
                "The sequence is cover, the close, why it moved, sectors, stock story, "
                "stocks in the news, what to watch, and a standalone follow slide."
            )},
            {"role": "user", "content": json.dumps(facts)},
        ],
    }
    response = deepseek_request("/chat/completions", request)
    brief = json.loads(response["choices"][0]["message"]["content"])
    if len(brief.get("slides", [])) != 8:
        raise SystemExit("DeepSeek did not return eight slides.")
    directory.mkdir(parents=True, exist_ok=True)
    (directory / "facts.json").write_text(json.dumps(facts, ensure_ascii=False, indent=2))
    (directory / "brief.json").write_text(json.dumps(brief, ensure_ascii=False, indent=2))
    usage = response.get("usage", {})
    (directory / "deepseek-run.json").write_text(json.dumps({
        "model": response.get("model", request["model"]),
        "prompt_tokens": usage.get("prompt_tokens"),
        "completion_tokens": usage.get("completion_tokens"),
    }, indent=2))


def render(directory):
    from playwright.sync_api import sync_playwright

    html = directory / "carousel.html"
    if not html.is_file():
        raise SystemExit("Codex did not produce carousel.html.")
    with sync_playwright() as playwright:
        browser = playwright.chromium.launch()
        page = browser.new_page(viewport={"width": 1080, "height": 1350})
        page.route("**/*", lambda route: route.abort() if route.request.url.startswith("http") else route.continue_())
        page.goto(html.resolve().as_uri())
        page.evaluate("document.fonts.ready")
        slides = page.locator(".slide")
        if slides.count() != 8:
            raise SystemExit("Expected eight carousel slides.")
        for index, slide in enumerate(slides.all(), 1):
            dimensions = slide.bounding_box()
            if not dimensions or (round(dimensions["width"]), round(dimensions["height"])) != (1080, 1350):
                raise SystemExit(f"Slide {index} is not 1080 × 1350.")
            if not slide.inner_text().strip():
                raise SystemExit(f"Slide {index} is empty.")
            if slide.evaluate("el => el.scrollWidth > el.clientWidth + 1 || el.scrollHeight > el.clientHeight + 1"):
                raise SystemExit(f"Slide {index} has overflowing content.")
            slide.screenshot(path=directory / f"slide-{index:02d}.png")


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("stage", choices=("prepare", "render"))
    parser.add_argument("directory", type=Path)
    args = parser.parse_args()
    (prepare if args.stage == "prepare" else render)(args.directory)


if __name__ == "__main__":
    main()
