import os
import re
import time
import datetime
import asyncio

from helpers import CAMERA_READY, CAPTURE_BUTTON, CLOSE_LIST_BUTTON, load_json
from notification import send_message
from playwright.async_api import Page, Playwright, async_playwright, expect
from playwright.async_api import TimeoutError as PlaywrightTimeoutError


async def take_picture(page: Page) -> None:
    for tries_left in (2, 1, 0):
        await page.wait_for_function(CAMERA_READY, polling=200, timeout=30000000)
        try:
            await page.locator(CAPTURE_BUTTON).click(timeout=10000)
            return
        except PlaywrightTimeoutError:
            # the camera can go off just before the click, so try again
            if not tries_left:
                raise


async def open_list(page: Page) -> bool:
    """Opens the list of people. False means that the snap before was not sent."""
    send_to = page.get_by_role('button', name='Send To')
    try:
        await send_to.click(timeout=30000)
        return True
    except PlaywrightTimeoutError:
        # Snapchat only closes its old list, which covers the button, once a snap is sent
        await page.locator(CLOSE_LIST_BUTTON).click(timeout=10000)
        await send_to.click(timeout=10000)
        return False


async def send_picture(page: Page, usernames: list[str]) -> bool:
    """Sends the picture. False means that the snap before was not sent."""
    last_sent = True
    for tries_left in (2, 1, 0):
        try:
            if not await open_list(page) and tries_left == 2:
                last_sent = False
            for username in usernames:
                await page.locator('div').filter(has_text=re.compile(rf'^{username}$')).first.click(timeout=10000)
            await page.get_by_role('button', name='Send', exact=True).click(timeout=10000)
            # the picture stays if Snapchat could not even start to send it. Trying again
            # too early could send it twice
            await page.get_by_role('button', name='Send To').wait_for(state='hidden', timeout=300000)
            return last_sent
        except PlaywrightTimeoutError:
            # the list also closes when the snap before is sent late, so try again
            if not tries_left:
                raise


async def run(playwright: Playwright) -> None:
    os.system('cls' if os.name == 'nt' else 'clear')
    browser = await playwright.chromium.launch(headless=False)
    context = await browser.new_context(storage_state="cookies.json")
    await context.grant_permissions(['camera'], origin='https://www.snapchat.com')
    page = await context.new_page()

    await page.goto('https://web.snapchat.com', timeout=3000000)

    old_time = time.time()
    start_time = datetime.datetime.now()
    times = 0
    failed = 0

    conf = load_json('config')
    chat_id = conf['chat_id']
    bot_token = conf['bot_token']
    usernames = conf['usernames']
    users = len(usernames)

    print(f'total users: {users} - snaps: {(users * 60) * 60:,}')

    while True:
        await take_picture(page)
        if not await send_picture(page, usernames):
            failed += 1
            print('the last snap was not sent within 30 seconds')

        times += 1
        _time = datetime.datetime.now() - start_time

        fmt = f'{str(_time).split(".")[0]} - idx: {times:,} - sentSnaps: {users * (times - failed):,}'
        if len(bot_token) > 0:
            if time.time() - old_time > 600:
                send_message(bot_token, chat_id, fmt)
                old_time = time.time()
        print(fmt)


async def main() -> None:
    async with async_playwright() as playwright:
        await run(playwright)


asyncio.run(main())
