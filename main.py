import requests
import os
import subprocess
import time
from pathlib import Path
from get_media_m3u8 import get_media_m3u8


stream_ended = False
segment_number = None
downloaded_files = []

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
