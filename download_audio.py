import requests
import xml.etree.ElementTree as ET
import re
def get_rss_feed(url):
    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3'
    }
    response = requests.get(url, headers=headers)
    response.raise_for_status()
    return response.text

def find_first_episode_info(feed_content):
    root = ET.fromstring(feed_content)
    for item in root.findall('.//item'):
        title_element = item.find('title')
        enclosure = item.find('enclosure')
        if title_element is not None and enclosure is not None and 'url' in enclosure.attrib:
            return enclosure.attrib['url'], title_element.text
    return None, None

def download_file(url, title):

    safe_title = re.sub(r'[^\w\s-]', '', title).strip()
    safe_title = re.sub(r'[-\s]+', '-', safe_title)
    local_filename = f"{safe_title}.mp3"

    headers = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/58.0.3029.110 Safari/537.3'
    }

    print(f"Downloading {url} to {local_filename}...")
    try:
        with requests.get(url, stream=True, headers=headers) as r:
            r.raise_for_status()
            with open(local_filename, 'wb') as f:
                for chunk in r.iter_content(chunk_size=8192):
                    f.write(chunk)
        print("Download complete.")
        return local_filename
    except requests.exceptions.RequestException as e:
        print(f"Error downloading file: {e}")
        return None

if __name__ == "__main__":
    feed_url = "https://feeds.acast.com/public/shows/6230990688da9b0013f124ce"
    try:
        feed_content = get_rss_feed(feed_url)
        print("Successfully fetched RSS feed.")
        audio_url, episode_title = find_first_episode_info(feed_content)
        if audio_url:
            print(f"Found audio URL: {audio_url}")
            download_file(audio_url, episode_title)
        else:
            print("No audio URL found in the RSS feed.")
    except requests.exceptions.RequestException as e:
        print(f"Error fetching RSS feed: {e}")
    except ET.ParseError as e:
        print(f"Error parsing XML: {e}")
