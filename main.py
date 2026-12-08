import os
import re
import requests

from urllib.parse import urlparse
from playwright.sync_api import sync_playwright

URL = os.environ["SOURCE_URL"]
RECEIVER_URL = os.environ["RECEIVER_URL"]

ALLOWED_HOSTS = [
    host.strip()
    for host in os.environ["ALLOWED_HOSTS"].split(",")
    if host.strip()
]


def is_valid(stream_url):
    parsed = urlparse(stream_url)

    return (
        parsed.scheme == "https"
        and parsed.hostname in ALLOWED_HOSTS
        and ".m3u8" in parsed.path
    )


with sync_playwright() as p:
    # browser = p.chromium.launch(
    #     headless=True,
    #     args=[
    #         "--no-sandbox",
    #         "--disable-setuid-sandbox",
    #         "--disable-dev-shm-usage",
    #         "--disable-gpu"
    #     ]
    # )
    # browser = p.firefox.launch(
    #     headless=True
    # )
    browser = p.chromium.launch(
        headless=False
    )
    
    print("Browser version:", browser.version)
    print("User Agent:", page.evaluate("navigator.userAgent"))
    print("Platform:", page.evaluate("navigator.platform"))

    try:
        context = browser.new_context(
            user_agent=(
                "Mozilla/5.0 (Windows NT 10.0; Win64; x64) "
                "AppleWebKit/537.36 (KHTML, like Gecko) "
                "Chrome/131.0.0.0 Safari/537.36"
            ),
            locale="bg-BG",
            timezone_id="Europe/Sofia",
            viewport={"width": 1920, "height": 1080},
            device_scale_factor=1,
        )
        page = browser.new_page()
        page.goto(URL, wait_until="domcontentloaded")
        page.wait_for_timeout(15000)

        html = page.content()

        match = re.search(r'file\s*:\s*"([^"]+)"', html)

        if not match:
            print("NOT FOUND")
        else:
            stream = match.group(1)
            
            parsed = urlparse(stream)
            
            print("Намерен URL:", stream)
            print("Scheme:", parsed.scheme)
            print("Hostname:", parsed.hostname)
            print("Path:", parsed.path)
            print("Разрешени домейни:", ALLOWED_HOSTS)

            if is_valid(stream):
                print("Валиден стрийм.")

                res = requests.post(
                    RECEIVER_URL,
                    data={"stream_url": stream},
                    timeout=30
                )

                print("HTTP:", res.status_code)
                print(res.text)
            else:
                print("Невалиден стрийм.")

    finally:
        browser.close()
