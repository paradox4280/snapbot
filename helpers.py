import json

# Snapchat turns its camera off after a while. This turns it on again, and is true
# once the video has started: a picture taken before that would be empty. It also waits
# while Snapchat says that a snap failed, so that failed snaps do not pile up.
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
# Snapchat shows its messages about failed snaps one after another, for 3 seconds each, and
# drops those that wait too long. So this reads the list that Snapchat's website (made with
# React) keeps of them: it goes from the text up to the part of the page that has the list.
# If Snapchat changes that, it counts by how long the text stays.
COUNT_FAILED = '''
    window.failedSnaps = 0
    const seen = new WeakSet()
    let start = 0, counted = 0, hasList = false

    function getFailed(text) {
        let part = text[Object.keys(text).find(key => key.startsWith('__reactFiber$'))]
        for (; part; part = part.return) {
            for (let state = part.memoizedState; state; state = state.next) {
                const list = state.queue?.getSnapshot?.()
                if (list?.queuedToasts) {
                    return [list.activeToast, ...list.queuedToasts]
                        .filter(message => message?.key === 'snap-send-failure')
                }
            }
        }
        return []
    }

    setInterval(() => {
        const path = '//*[text()="Failed to send Snap"]'
        const text = document.evaluate(path, document).iterateNext()
        window.failedShown = !!text
        if (!text) {
            start = counted = 0
            hasList = false
            return
        }
        const failed = getFailed(text)
        // the list can be empty for a moment while the last text leaves the page
        if (failed.length) hasList = true
        if (hasList) {
            window.failedSnaps += failed.filter(message => !seen.has(message)).length
            failed.forEach(message => seen.add(message))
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
