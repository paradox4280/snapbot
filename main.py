import os
import re
import time
import datetime

from helpers import (CAMERA_READY, CAPTURE_BUTTON, CLOSE_LIST_BUTTON, COUNT_FAILED, NEW_FAILED,
                     load_json)
from notification import send_message
from playwright.sync_api import Page, Playwright, sync_playwright
from playwright.sync_api import TimeoutError as PlaywrightTimeoutError


def take_picture(page: Page) -> None:
    for tries_left in (2, 1, 0):
        page.wait_for_function(CAMERA_READY, polling=200, timeout=30000000)
        try:
            page.locator(CAPTURE_BUTTON).click(timeout=10000)
            return
        except PlaywrightTimeoutError:
            # the camera can go off just before the click, so try again
            if not tries_left:
                raise


def open_list(page: Page) -> None:
    send_to = page.get_by_role('button', name='Send To')
    try:
        send_to.click(timeout=30000)
    except PlaywrightTimeoutError:
        # Snapchat only closes its old list, which covers the button, once a snap is sent
        page.locator(CLOSE_LIST_BUTTON).click(timeout=10000)
        send_to.click(timeout=10000)


def send_picture(page: Page, usernames: list[str]) -> int:
    """Sends the picture and returns the number of tries. Every try can fail on its own."""
    tries = 0
    for tries_left in (2, 1, 0):
        try:
            open_list(page)
            for username in usernames:
                page.locator('div').filter(has_text=re.compile(rf'^{username}$')).first.click(timeout=10000)
            page.get_by_role('button', name='Send', exact=True).click(timeout=10000)
            tries += 1
            # the picture stays if Snapchat could not even start to send it. Trying again
            # too early could send it twice
            page.get_by_role('button', name='Send To').wait_for(state='hidden', timeout=300000)
            return tries
        except PlaywrightTimeoutError:
            # the list also closes when the snap before is sent late, so try again
            if not tries_left:
                raise


def run(playwright: Playwright) -> None:
    os.system('cls' if os.name == 'nt' else 'clear')
    browser = playwright.chromium.launch(headless=False)
    context = browser.new_context(storage_state='cookies.json')
    context.grant_permissions(['camera'], origin='https://www.snapchat.com')
    context.add_init_script(COUNT_FAILED)
    page = context.new_page()

    page.goto('https://web.snapchat.com', timeout=3000000)

    old_time = time.time()
    start_time = datetime.datetime.now()
    times = 0
    tries = 0
    failed = 0

    conf = load_json('config')
    chat_id = conf['chat_id']
    bot_token = conf['bot_token']
    usernames = conf['usernames']
    users = len(usernames)

    print(f'total users: {users} - snaps: {(users * 60) * 60:,}')

    while True:
        take_picture(page)
        tries += send_picture(page, usernames)
        new_failed = page.evaluate(NEW_FAILED)
        if new_failed:
            failed += new_failed
            print(f'Snapchat could not send {new_failed} of the last pictures')

        times += 1
        _time = datetime.datetime.now() - start_time

        fmt = f'{str(_time).split(".")[0]} - idx: {times:,} - sentSnaps: {users * (tries - failed):,}'
        if len(bot_token) > 0:
            if time.time() - old_time > 600:
                send_message(bot_token, chat_id, fmt)
                old_time = time.time()
        print(fmt)


with sync_playwright() as playwright:
    run(playwright)
