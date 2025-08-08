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

def get_komik_list(limit=2):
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

def get_komik_detail(komik_url):
    soup = get_soup(komik_url)
    data = {}

    # Judul utama
    judul = soup.select_one(".komik_info-content-body-title")
    data['judul'] = judul.get_text(strip=True) if judul else None

    # Judul asli (native)
    native = soup.select_one(".komik_info-content-native")
    data['judul_asli'] = native.get_text(strip=True) if native else None

    # Genre (list)
    genre_tags = soup.select(".komik_info-content-genre a.genre-item")
    data['genre'] = [g.get_text(strip=True) for g in genre_tags] if genre_tags else []

    # Helper untuk cari value dari label text
    def find_meta_value(label):
        for span in soup.select(".komik_info-content-meta span"):
            text = span.get_text(strip=True)
            if text.startswith(label):
                return text.replace(label, "").strip()
        return None

    data['released'] = find_meta_value("Released:")
    data['author'] = find_meta_value("Author:")
    data['status'] = find_meta_value("Status:")
    
    # Type ada link di dalam span khusus
    type_span = soup.select_one(".komik_info-content-info-type a")
    data['type'] = type_span.get_text(strip=True) if type_span else None
    
    data['total_chapter'] = find_meta_value("Total Chapter:")

    # Updated on - ambil dari <time> di dalam span. Jika tidak ada, None
    updated_time = soup.select_one(".komik_info-content-update time")
    data['updated_on'] = updated_time.get_text(strip=True) if updated_time else None

    return data

def main():
    komik_list = get_komik_list(limit=2)
    all_data = []
    for komik in komik_list:
        print(f"\nAmbil detail komik: {komik['judul']}")
        detail = get_komik_detail(komik['link'])
        print(json.dumps(detail, ensure_ascii=False, indent=2))
        all_data.append(detail)
        time.sleep(2)

    with open("komik_detail.json", "w", encoding="utf-8") as f:
        json.dump(all_data, f, ensure_ascii=False, indent=2)
    print("\nSelesai! Data detail komik disimpan di komik_detail.json")

if __name__ == "__main__":
    main()
