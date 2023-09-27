import requests


def send_message(bot_token: str, chat_id: str, message: str) -> None:
    params = {
        'chat_id': chat_id,
        'parse_mode': 'HTML',
        'text': message
    }
    requests.post(
        f'https://api.telegram.org/bot{bot_token}/sendMessage', params=params
    )
