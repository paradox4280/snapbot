import json

# Snapchat turns its camera off after a while. This turns it on again, and is true
# once the video has started: a picture taken before that would be empty. It also waits
# while Snapchat says that a snap failed, because it drops such messages if there are many.
CAMERA_READY = '''() => {
    const video = document.querySelector('#local-video')
    if (!video) {
        const texts = [...document.querySelectorAll('p')]
        const text = texts.find(p => p.textContent.includes('Click the Camera to send Snaps'))
        // Some accounts only have a small camera button on the start page. The same button
        // in a chat, or with the title "Reply", would also send the snap to that chat
        const button = document.querySelector(
            'button:only-child:not([title]):has(> svg[viewBox="0 0 70 70"])')
        if (text) text.click()
        else if (['/web', '/web/'].includes(location.pathname)) button?.click()
    }
    return !window.failedShown && video?.videoWidth > 0
}'''
CAPTURE_BUTTON = 'button:has([aria-roledescription="draggable"])'
# The first button in the list of people closes the list
CLOSE_LIST_BUTTON = 'form button >> nth=0'
# Snapchat shows a message for 3 seconds for every snap that failed. If the next message
# follows directly, the text just stays, so this counts by how long it is there.
COUNT_FAILED = '''
    window.failedSnaps = 0
    let start = 0, counted = 0
    setInterval(() => {
        const text = 'boolean(//*[text()="Failed to send Snap"])'
        window.failedShown = document.evaluate(text, document).booleanValue
        if (!window.failedShown) {
            start = counted = 0
            return
        }
        start ||= Date.now()
        if (Date.now() - start > counted * 3000 + 1500) {
            counted++
            window.failedSnaps++
        }
    }, 200)
'''
# The snaps that failed since this was last asked
NEW_FAILED = '''() => {
    const failed = window.failedSnaps
    window.failedSnaps = 0
    return failed
}'''


def load_json(file_name: str) -> json:
    with open(f'{file_name}.json', 'r') as f:
        return json.load(f)
