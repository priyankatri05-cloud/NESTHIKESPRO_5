"""Takes screenshots of all 4 dashboard sections automatically.

1. Keep the dashboard running in one terminal:  streamlit run dashboard/app.py
2. In a second terminal:
       pip install playwright
       playwright install chromium
       python capture_screenshots.py
Screenshots are saved in the 'dashboard_screenshots' folder.
"""
import os
from playwright.sync_api import sync_playwright

URL = "http://localhost:8501"
OUT = "dashboard_screenshots"
SECTIONS = [("User Overview", "01_user_overview"),
            ("User Engagement", "02_user_engagement"),
            ("User Experience", "03_user_experience"),
            ("User Satisfaction", "04_user_satisfaction")]

os.makedirs(OUT, exist_ok=True)
with sync_playwright() as p:
    browser = p.chromium.launch()
    # very tall window so the whole page is visible in one screenshot
    page = browser.new_page(viewport={"width": 1600, "height": 3400})
    page.goto(URL)
    page.wait_for_timeout(4000)
    for label, name in SECTIONS:
        page.get_by_text(label, exact=True).first.click()
        page.wait_for_timeout(4000)
        path = os.path.join(OUT, f"{name}.png")
        page.screenshot(path=path)
        print("saved", path)
    browser.close()
