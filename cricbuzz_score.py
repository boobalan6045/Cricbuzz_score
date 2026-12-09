import re
from pathlib import Path
from playwright.sync_api import sync_playwright, TimeoutError as PlaywrightTimeoutError

folder = Path(__file__).resolve().parent
score_pattern = re.compile(
    r"\b[A-Za-z][A-Za-z .]{0,15}\s+\d{1,3}\s*[/\-]\s*\d{1,2}"
    r"(?:\s*\(\s*\d{1,2}(?:\.\d)?\s*Ov(?:s)?\s*\))?",
    re.IGNORECASE,
)

with sync_playwright() as p:
    browser = p.chromium.launch(headless=False)
    page = browser.new_page()

    try:
        page.goto("https://www.cricbuzz.com/", wait_until="domcontentloaded")

        # Wait until a score-like text appears on the page.
        page.get_by_text(score_pattern).first.wait_for(
            state="visible",
            timeout=120_000,
        )

        matches = score_pattern.findall(page.locator("body").inner_text())
        if not matches:
            raise RuntimeError("A score appeared, but its text could not be read.")

        score_text = "\n".join("".join(match) for match in matches)
        (folder / "score.txt").write_text(score_text, encoding="utf-8")
        page.screenshot(path=str(folder / "score.png"), full_page=True)

        print("Score saved to score.txt:")
        print(score_text)
        print("Screenshot saved to score.png")

    except PlaywrightTimeoutError:
        print("No score appeared on Cricbuzz within 2 minutes.")
    finally:
        browser.close()