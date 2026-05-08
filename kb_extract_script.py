import os
import requests
from dotenv import load_dotenv

load_dotenv()

TOKEN = os.getenv("BOTPRESS_TOKEN")
BOT_ID = os.getenv("BOT_ID")
WORKSPACE_ID = os.getenv("WORKSPACE_ID")

HEADERS = {
    "Authorization": f"Bearer {TOKEN}",
    "x-workspace-id": WORKSPACE_ID,
    "x-bot-id": BOT_ID
}

BASE_URL = "https://api.botpress.cloud/v1/files"

DOWNLOAD_FOLDER = "kb"

os.makedirs(DOWNLOAD_FOLDER, exist_ok=True)


def sanitize_filename(name):

    invalid_chars = ['<', '>', ':', '"', '/', '\\', '|', '?', '*']

    for char in invalid_chars:
        name = name.replace(char, "_")

    return name


def download_file(file_url, filename):

    try:

        response = requests.get(file_url)

        if response.status_code == 200:

            filepath = os.path.join(
                DOWNLOAD_FOLDER,
                filename
            )

            with open(filepath, "wb") as f:
                f.write(response.content)

            print(f"✅ Downloaded: {filename}")

        else:

            print(f"❌ Failed: {filename}")

    except Exception as e:

        print("DOWNLOAD ERROR:", e)


def fetch_all_files():

    all_files = []

    next_token = None

    while True:

        params = {}

        if next_token:
            params["nextToken"] = next_token

        response = requests.get(
            BASE_URL,
            headers=HEADERS,
            params=params
        )

        print("STATUS:", response.status_code)

        if response.status_code != 200:

            print(response.text)
            break

        data = response.json()

        files = data.get("files", [])

        print(f"Fetched {len(files)} files")

        all_files.extend(files)

        meta = data.get("meta", {})

        next_token = meta.get("nextToken")

        if not next_token:
            break

    return all_files


def main():

    files = fetch_all_files()

    print(f"\nTOTAL FILES: {len(files)}")

    downloaded = 0

    for file in files:

        tags = file.get("tags", {})

        source = tags.get("source", "")

        # ONLY KNOWLEDGE BASE FILES
        if source == "knowledge-base":

            key = file.get("key", "")

            file_url = file.get("url", "")

            filename = sanitize_filename(
                key.split("/")[-1]
            )

            print(f"\n⬇ Downloading: {filename}")

            download_file(
                file_url,
                filename
            )

            downloaded += 1

    print(f"\n✅ TOTAL DOWNLOADED: {downloaded}")


if __name__ == "__main__":
    main()