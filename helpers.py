import json

# Snapchat turns its camera off after a while. This turns it on again, and is true
# once the video has started: a picture taken before that would be empty.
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
    return video?.videoWidth > 0
}'''
CAPTURE_BUTTON = 'button:has([aria-roledescription="draggable"])'
# The first button in the list of people closes the list
CLOSE_LIST_BUTTON = 'form button >> nth=0'


def load_json(file_name: str) -> json:
    with open(f'{file_name}.json', 'r') as f:
        return json.load(f)
