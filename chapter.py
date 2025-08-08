import requests
from bs4 import BeautifulSoup
import json
import time

BASE_URL = "https://komikcast.li"

headers = {
    "User-Agent": "Mozilla/5.0"
}

def get_soup(url):
    r = requests.get(url, headers=headers)
    r.raise_for_status()
    return BeautifulSoup(r.text, "html.parser")

def get_komik_list(limit=10):
    soup = get_soup(f"{BASE_URL}/daftar-komik")
    komik_list = []
    for item in soup.select(".list-update_item"):
        if len(komik_list) >= limit:
            break
        title_tag = item.select_one(".title")
        link_tag = item.select_one("a")
        if title_tag and link_tag:
            komik_list.append({
                "judul": title_tag.get_text(strip=True),
                "link": link_tag["href"]
            })
    return komik_list

def get_chapter_list(komik_url):
    soup = get_soup(komik_url)
    chapters = []
    for li in soup.select("li.komik_info-chapters-item a.chapter-link-item"):
        chapters.append({
            "judul_chapter": li.get_text(strip=True),
            "link": li["href"]
        })
    return chapters

def get_images_from_chapter(chapter_url):
    soup = get_soup(chapter_url)
    images = []
    for img in soup.select(".main-reading-area img"):
        src = img.get("src") or img.get("data-src")
        if src:
            images.append(src)
    return images

# Main
all_data = []
komik_list = get_komik_list(limit=2)

for komik in komik_list:
    print(f"Ambil chapter untuk: {komik['judul']}")
    chapters = get_chapter_list(komik['link'])
    chapter_data = []
    for chap in chapters:
        print(f"   Ambil gambar di {chap['judul_chapter']}")
        images = get_images_from_chapter(chap['link'])
        chapter_data.append({
            "judul_chapter": chap['judul_chapter'],
            "link_chapter": chap['link'],
            "images": images
        })
        time.sleep(1)  # jeda agar server tidak blokir
    all_data.append({
        "judul_komik": komik['judul'],
        "link_komik": komik['link'],
        "chapters": chapter_data
    })
    time.sleep(2)

# Simpan ke file
with open("komik_data.json", "w", encoding="utf-8") as f:
    json.dump(all_data, f, ensure_ascii=False, indent=2)

print("Selesai! Data disimpan di komik_data.json")
