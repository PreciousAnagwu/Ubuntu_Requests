"""
Ubuntu-Inspired Image Fetcher
---------------------------------
In the spirit of Ubuntu — "I am because we are" — this script
connects to the wider web community, respectfully fetches shared
image resources, and organizes them for later sharing.

Requirements satisfied:
  - Uses `requests` to fetch an image
  - Checks for HTTP errors and handles them gracefully
  - Creates Fetched_Images/ with exist_ok=True
  - Extracts a filename from the URL or generates one
  - Saves the image in binary mode
"""
import os
import re
import sys
import time
import uuid
import requests
from urllib.parse import urlparse, unquote

FETCH_DIR = "Fetched_Images"

def sanitize_filename(name: str) -> str:
    """
    Keep letters, numbers, dots, dashes and underscores.
    Replace other characters with underscores.
    """
    name = unquote(name).strip()
    # Avoid empty names
    if not name:
        return ""
    safe = re.sub(r'[^A-Za-z0-9._-]+', '_', name)
    return safe.lstrip("._")  # avoid hidden files like ".jpg"

def extension_from_content_type(content_type: str) -> str:
    """
    Map common image content types to sensible file extensions.
    """
    if not content_type:
        return ""
    ct = content_type.split(";")[0].strip().lower()
    mapping = {
        "image/jpeg": ".jpg",
        "image/jpg": ".jpg",
        "image/png": ".png",
        "image/gif": ".gif",
        "image/webp": ".webp",
        "image/bmp": ".bmp",
        "image/tiff": ".tiff",
        "image/x-icon": ".ico",
        "image/svg+xml": ".svg",
    }
    return mapping.get(ct, "")

def guess_filename(url: str, headers: dict, content_type: str) -> str:
    """
    Try (in order):
     1) filename from the URL path
     2) filename from Content-Disposition (if present)
     3) generate ubuntu_image_<timestamp>.<ext from content-type or .img>
    """
    # 1) From URL path
    parsed = urlparse(url)
    candidate = os.path.basename(parsed.path)  # may be '' or no extension
    candidate = sanitize_filename(candidate)

    # 2) From Content-Disposition
    cd = headers.get("Content-Disposition") or headers.get("content-disposition")
    if not candidate and cd:
        # naive extraction of filename="..."
        match = re.search(r'filename\*?=(?:UTF-8\'\')?"?([^";]+)"?', cd, flags=re.IGNORECASE)
        if match:
            candidate = sanitize_filename(match.group(1))

    # Ensure we have an extension
    base, ext = os.path.splitext(candidate)
    if not ext:
        # Try infer from content type
        ext = extension_from_content_type(content_type) or ".img"
    if not base:
        base = f"ubuntu_image_{int(time.time())}_{uuid.uuid4().hex[:6]}"

    return f"{base}{ext}"

def unique_path(path: str) -> str:
    """
    If the file already exists, append _1, _2, ... before the extension.
    """
    if not os.path.exists(path):
        return path
    base, ext = os.path.splitext(path)
    i = 1
    while True:
        new_path = f"{base}_{i}{ext}"
        if not os.path.exists(new_path):
            return new_path
        i += 1

def main():
    print("🌍 Ubuntu Image Fetcher — connecting to our shared web community.")
    if len(sys.argv) > 1:
        url = sys.argv[1].strip()
        print(f"🔗 Using URL from command line: {url}")
    else:
        url = input("🔗 Please paste an image URL (starts with http:// or https://): ").strip()

    if not url:
        print("🙏 No URL provided. Exiting respectfully.")
        return

    # Ensure destination folder exists (Practicality + Sharing)
    os.makedirs(FETCH_DIR, exist_ok=True)

    headers = {
        "User-Agent": "UbuntuImageFetcher/1.0 (+respectful; community-focused)"
    }

    try:
        print("🤝 Reaching out to the community for the image...")
        with requests.get(url, stream=True, timeout=15, headers=headers) as resp:
            # Raise for HTTP errors (Respect)
            resp.raise_for_status()

            content_type = resp.headers.get("Content-Type", "")
            if not content_type.lower().startswith("image/"):
                print(f"⚠️  The resource at the URL is not an image (Content-Type: {content_type}).")
                return

            filename = guess_filename(url, resp.headers, content_type)
            destination = unique_path(os.path.join(FETCH_DIR, filename))

            # Save in binary mode (Practicality)
            total = 0
            with open(destination, "wb") as f:
                for chunk in resp.iter_content(chunk_size=8192):
                    if chunk:  # filter out keep-alive chunks
                        f.write(chunk)
                        total += len(chunk)

            print(f"✅ Done! Saved {total} bytes to: {destination}")
            print("📂 Organized for later sharing in the Fetched_Images/ folder.")

    except requests.exceptions.MissingSchema:
        print("❌ That doesn't look like a valid URL. Please include http:// or https://")
    except requests.exceptions.Timeout:
        print("⏳ The request timed out. Please check your connection and try again.")
    except requests.exceptions.ConnectionError:
        print("🌐 Network error: unable to connect. Kindly verify your internet connection.")
    except requests.exceptions.HTTPError as e:
        code = e.response.status_code if e.response is not None else "unknown"
        print(f"🚫 HTTP error {code}: {e}")
    except Exception as e:
        print(f"😕 An unexpected error occurred: {e}")
    finally:
        print("🧡 Thank you for practicing Ubuntu — 'I am because we are.'")

if __name__ == "__main__":
    main()