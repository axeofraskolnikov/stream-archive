import requests

def get_media_m3u8():
    for line in open("stylishnoob4.m3u8"):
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




