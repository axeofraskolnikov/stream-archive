import requests
import re

def is_live(channel_name: str):

    response = requests.get('https://www.twitch.tv/' +channel_name.lower()
                            ,timeout=10).content.decode('utf-8')
    if re.search(r'"isLiveBroadcast"\s*:\s*true\b', response):
        return True
    else:
        return False




