import requests

def get_media_m3u8():
    for line in open("asmoada.m3u8"):
        li=line.strip()
        if not li.startswith("#"):
            media_m3u8_url = line.rstrip()

            if li.endswith(".m3u8"):
                response = requests.get(media_m3u8_url)
                file_path = 'media_playlist.m3u8'

                if response.status_code == 200:
                    with open(file_path, 'wb') as file:
                        file.write(response.content)
                    print("media playlist downloaded")
                    return True
                else:
                    print("coudlnt download the file")




