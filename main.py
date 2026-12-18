import requests
import os
import subprocess
import time
import re
import sys
from playwright.sync_api import sync_playwright, Playwright
from pathlib import Path

stream_ended = False
segment_number = None
downloaded_files = []

def fetch_master_playlist(playwright: Playwright):
    firefox = playwright.firefox
    browser = firefox.launch()
    page = browser.new_page()
    with page.expect_response(re.compile(r"\.m3u8")) as response_info:
        page.goto("https://www.twitch.tv/fps_shaka",
                  wait_until="domcontentloaded")
    response = response_info.value
    browser.close()

    return response.url

with sync_playwright() as playwright:
    master_playlist = fetch_master_playlist(playwright)

def is_live(master_playlist):
    master_playlist_response = requests.get(master_playlist)
    if master_playlist_response.status_code != 200:
        print("coudlnt fetch the master_playlist")
        print("the streamer may not be live")
        sys.exit()

    media_playlist_url = None

    for line in master_playlist_response.text.splitlines():
        if not line.startswith("#"):
            media_playlist_url = line.strip()

    if media_playlist_url != None:
        media_playlist_response = requests.get(media_playlist_url)
        media_playlist_text = media_playlist_response.text

        if "#EXT-X-ENDLIST" in media_playlist_text:
            return False,master_playlist_response
        else:
            return True,master_playlist_response
    else:
        print("couldnt fetch the media playlist")

live, master_playlist_response = is_live(master_playlist)

if live:
    with open("master_playlist.m3u8", "w") as file:
        file.write(master_playlist_response.text)
else:
    stream_ended = True

def get_media_m3u8():
    for line in open("master_playlist.m3u8"):
        li=line.strip()
        if not li.startswith("#"):
            media_m3u8_url = line.rstrip()

            if li.endswith(".m3u8"):
                print("Fetching media playlist...")
                response = requests.get(media_m3u8_url)
                print("media playlist response received")
                file_path = 'media_playlist.m3u8'

                if response.status_code == 200:
                    with open(file_path, 'wb') as file:
                        file.write(response.content)
                    print("media playlist downloaded")
                    return True
                elif response.status_code == 404:
                    print(f"coudlnt download the file status code:{response.status_code}")
                    return False



def download_segments(segment_url, filename, segment_number):
    response = requests.get(segment_url)

    #retry logic
    if 500 <= response.status_code <= 599:
        for retry in range(0, 3):
            response = requests.get(segment_url)

            if response.status_code == 200:
                break

            time.sleep(0.5)

    if response.status_code == 200:
        with open(filename, "wb") as file:
            file.write(response.content)
            print(f"{filename} downloaded successfully")

        return True
    else:
        print(f"download failed with status code:{response.status_code}")
        return False

try:
    while stream_ended is False:
        if get_media_m3u8():
            time.sleep(6)
        else:
            stream_ended = True

        media_playlist = "media_playlist.m3u8"

        for line in open(media_playlist):
            if "#EXT-X-ENDLIST" in line:
                stream_ended = True

        for line in open(media_playlist):
            if "#EXT-X-MEDIA-SEQUENCE" in line:
                segment_number = int(line.split(':')[1])

            if segment_number is None:
                continue

            li = line.strip()
            if li and not li.startswith("#"):
                filename = f"seg{segment_number}.ts"

                if Path(filename).exists():
                    segment_number += 1
                    continue
                else:
                    segment_url = li.rstrip()
                

                if download_segments(segment_url, filename, segment_url):
                    
                    with open("segments.txt", "a") as file:
                        file.write(f"file 'seg{segment_number}.ts'\n")
            

                    segment_number += 1

except KeyboardInterrupt:
    print("KeyboardInterrupt detected")


if stream_ended:
    print("the streamer is not live")

command = "ffmpeg -f concat -safe 0 -i segments.txt -c copy full_stream.mp4"
result = subprocess.call(command.split())

if result == 0:
    print("ffmpeg command executed successfully")
    with open('segments.txt', 'r') as file:
        for line in file:
            os.remove(line.split("'")[1])
    open("segments.txt", "w").close()
else:
    print("ffmpeg failed to combine")
