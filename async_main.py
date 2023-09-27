import os
import re
import time
import datetime
import asyncio

from helpers import load_json
from notification import send_message
from playwright.async_api import Playwright, async_playwright, expect


async def run(playwright: Playwright) -> None:
    os.system('cls' if os.name == 'nt' else 'clear')
    browser = await playwright.chromium.launch(headless=False)
    context = await browser.new_context(storage_state="cookies.json")
    page = await context.new_page()

    await page.goto('https://web.snapchat.com', timeout=3000000)

    old_time = time.time()
    start_time = datetime.datetime.now()
    times = 0

    conf = load_json('config')
    chat_id = conf['chat_id']
    bot_token = conf['bot_token']
    usernames = conf['usernames']
    users = len(usernames)

    print(f'total users: {users} - snaps: {(users * 60) * 60:,}')

    while True:
        await page.locator('.FBYjn').first.click(timeout=30000000)
        await page.get_by_role('button', name='Send To').click(timeout=30000000)
        for username in usernames:
            await page.locator('div').filter(has_text=re.compile(rf'^{username}$')).first.click(timeout=30000000)
        await page.get_by_role('button', name='Send', exact=True).click(timeout=30000000)

        times += 1
        _time = datetime.datetime.now() - start_time

        fmt = f'{str(_time).split(".")[0]} - idx: {times:,} - sentSnaps: {users * times:,}'
        if len(bot_token) > 0:
            if time.time() - old_time > 600:
                send_message(bot_token, chat_id, fmt)
                old_time = time.time()
        print(fmt)


async def main() -> None:
    async with async_playwright() as playwright:
        await run(playwright)


asyncio.run(main())
