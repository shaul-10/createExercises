"""Render every question HTML in Chromium (RTL page, as in Moodle) and save a screenshot
to <chapter>/work/render/. Run build.py first (it writes htmls.json). Needs Playwright.

Usage: python3 tools/writing/render.py <chapter folder>"""
import json, os, sys
from playwright.sync_api import sync_playwright

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import chapter
HERE, _ = chapter.load()
htmls = json.load(open(os.path.join(HERE, "htmls.json")))
out = os.path.join(HERE, "work", "render")
os.makedirs(out, exist_ok=True)

PAGE = """<!doctype html><html lang="he" dir="rtl"><head><meta charset="utf-8">
<style>body{font-family:Arial,sans-serif;font-size:15px;max-width:760px;margin:16px;background:#fff}</style>
</head><body>%s</body></html>"""

with sync_playwright() as p:
    b = p.chromium.launch()
    pg = b.new_page(viewport={"width": 800, "height": 600})
    for cls, html in htmls.items():
        pg.set_content(PAGE % html.replace("https://www.freeiconspng.com/uploads/bluej-icon-png-0.png", ""))
        pg.screenshot(path=os.path.join(out, cls + ".png"), full_page=True)
        print("rendered", cls)
    b.close()
