# snapbot

snapbot raises your Snapscore by sending snaps over and over. It opens [Snapchat for Web](https://web.snapchat.com) in a browser window, takes a picture, sends it to the people you list, and starts again until you stop it.

### Before you start

- **Your account could get locked or banned.** [Snapchat's terms](https://www.snap.com/terms) do not allow third-party apps like this one without its permission.
- **The people on your list get real snaps**, one in every round. Only add people who agreed to it.
- **It can stop working at any time.** The script depends on how Snapchat's website is built. If Snapchat changes it, the script may need a fix. See [Troubleshooting](#troubleshooting).

### Requirements

- Python 3.10+
- A Snapchat account, with Snapchat in English: the script looks for the English button texts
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

The script lets Snapchat use your webcam, so the browser does not ask first. Keep the window open. Press `Ctrl+C` in the terminal to stop.

The terminal shows the progress:

```text
total users: 2 - snaps: 7,200
0:00:04 - idx: 1 - sentSnaps: 2
0:00:08 - idx: 2 - sentSnaps: 4
```

- The first line shows how many people are on your list, and how many snaps an hour would give at one round per second. It is not a measured speed.
- The lines after it show the time since the start, the number of rounds, and the snaps sent so far (rounds × people, without the ones that failed).

`async_main.py` does the same with Playwright's async API. You only need one of the two.

## Troubleshooting

If nothing happens, look at the browser to see where the script stopped. It waits for the camera for more than 8 hours without showing an error.

### It stops at the camera

Check that Snapchat shows the picture of your webcam. If it does not, close other programs that use the webcam, then click the camera in Snapchat. The script goes on once the picture is there.

The script can only turn the camera on from Snapchat's start page. If a chat is open in the browser, click it again in the list to close it.

If you see the picture and the script ends with an error that mentions `aria-roledescription`, it could not click the button that takes the snap. Snapchat has probably changed its website. What the script looks for is in `helpers.py`: `CAMERA_READY` turns the camera on and waits for its picture, `CAPTURE_BUTTON` is the button that takes the snap.

### It ends with an error that shows a name from your list

The script could not find that name in the **Send To** list. Check its spelling, capital letters and special characters in `usernames`. This error takes about a minute and a half to appear.

### `Snapchat could not send 1 of the last pictures`

Snapchat said that a picture failed. The script does not count it for anyone on your list and goes on with the next one, which can take about half a minute longer. If you keep seeing this, stop the script and check whether you can still send snaps yourself.

Snapchat can take a few rounds to say that a picture failed, and `sentSnaps` then goes down again. If many pictures fail at once, Snapchat does not say it for each of them, so `sentSnaps` can be a little too high.

### It stops after clicking Send

Snapchat could not even start to send the picture. The script waits 5 minutes and tries the same picture again, without printing anything while it waits. After three tries it stops with an error that mentions `Send To`.

### Snapchat asks you to log in

Your saved login is missing or no longer works. [Save it again](#1-save-your-login).

### `Error reading storage state from cookies.json`

There is no `cookies.json` in the folder you started the script from. [Save your login](#1-save-your-login), and run both commands in the `snapbot` folder.

## License

[MIT](LICENSE)
