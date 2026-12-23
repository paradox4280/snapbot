# snapbot

snapbot raises your Snapscore by sending snaps over and over. It opens [Snapchat for Web](https://web.snapchat.com) in a browser window, takes a picture, sends it to the people you list, and starts again until you stop it.

### Before you start

- **Your account could get locked or banned.** [Snapchat's terms](https://www.snap.com/terms) do not allow third-party apps like this one without its permission.
- **The people on your list get real snaps**, one in every round. Only add people who agreed to it.
- **You may have to fix the camera step first.** The script is from September 2023, and Snapchat's website has changed since. See [It stops at the camera](#it-stops-at-the-camera).

### Requirements

- Python 3.10+
- A Snapchat account
- A webcam

## Installation

```bash
git clone https://github.com/paradox4280/snapbot.git
cd snapbot
pip install playwright requests
playwright install chromium
```

## Configuration

### 1. Save your login

```bash
playwright codegen --save-storage=cookies.json https://web.snapchat.com
```

Log in to Snapchat in the browser that opens, wait until you see your chats, then close that browser window. Your login is now in `cookies.json`. You can ignore the second window, the Playwright Inspector.

> [!WARNING]
> Anyone who has your `cookies.json` may be able to use your account. Do not share it. Git ignores this file, so it is not committed by accident.

### 2. Choose who gets the snaps

Add the names to `config.json`:

```json
{
  "chat_id": "",
  "bot_token": "",
  "usernames": ["Alex Smith", "Sam"]
}
```

Write each name exactly as Snapchat shows it in the **Send To** list, including capital letters. This can be different from the person's username.

If a name contains a character such as `(`, `)`, `+`, `*` or `?`, put `\\` in front of it: `"Sam \\(work\\)"`.

### 3. Get progress on Telegram (optional)

The script can send you its progress about every 10 minutes:

1. Create a bot with [@BotFather](https://t.me/BotFather) and put its token in `bot_token`.
2. Send your new bot any message.
3. Open `https://api.telegram.org/bot<token>/getUpdates` with your token in place of `<token>`, and put the number under `chat` → `id` in `chat_id`.

Leave `bot_token` empty if you do not want this. Do not commit `config.json` with your token in it.

## Usage

Run this in the `snapbot` folder:

```bash
python main.py
```

Allow the camera if the browser asks, and keep the window open. Press `Ctrl+C` in the terminal to stop.

The terminal shows the progress:

```text
total users: 2 - snaps: 7,200
0:00:04 - idx: 1 - sentSnaps: 2
0:00:08 - idx: 2 - sentSnaps: 4
```

- The first line shows how many people are on your list, and how many snaps an hour would give at one round per second. It is not a measured speed.
- Every other line shows the time since the start, the number of rounds, and the snaps sent so far (rounds × people).

`async_main.py` does the same with Playwright's async API. You only need one of the two.

## Troubleshooting

If the script cannot find a button or a name, it shows no error. It waits for more than 8 hours, so look at the browser to see where it stopped.

### It stops at the camera

The script finds the camera button by its class, `FBYjn`. In December 2026, Snapchat's website used that class for the lens buttons, so the script probably no longer takes the picture by itself.

To fix it, right-click the button that takes the picture, choose **Inspect** and look up its class. Then replace `FBYjn` in `main.py` with it and keep the dot in front. Snapchat can change the class again at any time.

### It stops at the Send To list

One of the names in `usernames` does not match. Check its spelling, capital letters and special characters.

### Snapchat asks you to log in

Your saved login is missing or no longer works. [Save it again](#1-save-your-login).

### `Error reading storage state from cookies.json`

There is no `cookies.json` in the folder you started the script from. [Save your login](#1-save-your-login), and run both commands in the `snapbot` folder.

## License

[MIT](LICENSE)
