import requests
from bs4 import BeautifulSoup
import csv
import datetime
import re
import time
import os
import sys
from urllib.parse import urlparse, parse_qs, urljoin
from concurrent.futures import ThreadPoolExecutor, as_completed
import gc

# --- 設定 ---
MAX_THREADS = 5
REQUEST_DELAY = 0.5
MAX_RUN_TIME = 300
PROGRESS_FILE = "progress_hof.txt"

# 定数定義
BASE_LIST_URL = "https://www.navyfield.com/Community/HallofFame/List.aspx"
BASE_VIEW_URL = "https://www.navyfield.com/Community/HallofFame/View.aspx"

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
}

# --- Tonnage Sunk オーバーフロー修正用 定数 ---
OVERFLOW_VALUE_1X = 4294967296 
OVERFLOW_VALUE_2X = OVERFLOW_VALUE_1X * 2 
OVERFLOW_VALUE_3X = OVERFLOW_VALUE_1X * 3 

OVERFLOW_TARGET_MAP = {
    "aspid47":2, "zxziihanying":1, "ms06zaku":1, "meifutuzi":1,
    "huitainan_a":1, "ak47ok":1, "bz019":1, "uue119":1, "hz111111":1
}

FINAL_HEADERS_ORDER = [
    'Account', 'Fleet', 'Squadron', 'Last Connected', 'Account Num',
    'Battles', 'Win', 'Tonnage Sunk', 
    '# of Frigates(FF) Sunk', '# of Destroyers(DD) Sunk', 
    '# of Light Cruisers(CL) Sunk', '# of Heavy Cruisers(CA) Sunk',
    '# of Carriers(CV) Sunk', '# of Battleships(BB) Sunk', 
    '# of Submarines(SS) Sunk', 'Overall Rankings', 'Level Rankings'
]

# セッションの作成
session = requests.Session()
session.headers.update(HEADERS)

def get_player_details(account_id):
    url = f"{BASE_VIEW_URL}?id={account_id}&serverIdx=1&sort=1&searchtype=1&server=&searchvalue=&page=1"
    details = {}
    try:
        response = session.get(url, timeout=10)
        response.raise_for_status()
        soup = BeautifulSoup(response.text, 'html.parser')
        tables = soup.find_all('table', class_='content_table_H')
        target_table = next((t for t in tables if 'Category' in t.get_text() and 'Details' in t.get_text()), None)
        
        if target_table:
            for row in target_table.find_all('tr'):
                cells = row.find_all(['td', 'th'])
                if len(cells) >= 2:
                    raw_category = cells[0].get_text(strip=True)
                    val_text = cells[1].get_text(strip=True)
                    key_text = raw_category[:raw_category.index('Sunk')+4] if 'Sunk' in raw_category else raw_category.replace('\xa0', ' ').strip()
                    
                    if key_text and key_text not in ["Category", "Details"]:
                        if key_text == 'Tonnage Sunk':
                            try:
                                value = int(val_text.replace(',', ''))
                                t_level = OVERFLOW_TARGET_MAP.get(account_id, 0)
                                corr_level = max(t_level, 1) if value < 0 else t_level
                                add_val = {1: OVERFLOW_VALUE_1X, 2: OVERFLOW_VALUE_2X, 3: OVERFLOW_VALUE_3X}.get(corr_level, 0)
                                details[key_text] = str(value + add_val)
                            except: details[key_text] = val_text
                        elif key_text == '# of Win & Battles':
                            parts = [p.strip() for p in val_text.split('&')]
                            if len(parts) == 2:
                                details['Win'], details['Battles'] = parts[0], parts[1]
                        else:
                            details[key_text.replace('\xa0', ' ').strip()] = val_text
        return details
    except: return {}

def extract_player_data(row):
    ths, tds = row.find_all('th'), row.find_all('td')
    if not ths or not tds: return None
    account_id = ths[0].get_text(strip=True)
    if not account_id: return None

    raw_lc = tds[-1].get_text(strip=True)
    match = re.search(r'\((.*?)\)', raw_lc)
    last_connected = match.group(1).strip() if match else raw_lc

    player_record = {
        'Account': account_id,
        'Fleet': tds[3].get_text(strip=True),
        'Squadron': tds[4].get_text(strip=True),
        'Last Connected': last_connected,
        'Account Num': ''
    }
    player_record.update(get_player_details(account_id))
    time.sleep(REQUEST_DELAY)
    return player_record

def get_max_page():
    try:
        response = session.get(BASE_LIST_URL, timeout=10)
        soup = BeautifulSoup(response.text, 'html.parser')
        wdpn = soup.find('div', class_='wdpn')
        if not wdpn: return 1
        
        # 1. Lastボタンを探す
        last_img = wdpn.find('img', alt='Last')
        if last_img:
            m = re.search(r'page=(\d+)', last_img.parent.get('href', ''))
            if m: return int(m.group(1))
        
        # 2. Lastボタンがない場合、数字のリストから最大値を探す
        page_links = wdpn.find_all('a', class_='numlist')
        if page_links:
            pages = []
            for link in page_links:
                txt = link.get_text(strip=True)
                if txt.isdigit(): pages.append(int(txt))
            if pages: return max(pages)
            
        return 1
    except: return 1

def save_progress(filename, page_idx):
    with open(PROGRESS_FILE, "w", encoding="utf-8") as f:
        f.write(f"{filename}\n{page_idx}")

def load_progress():
    if os.path.exists(PROGRESS_FILE):
        with open(PROGRESS_FILE, "r", encoding="utf-8") as f:
            lines = f.read().splitlines()
            if len(lines) >= 2: return lines[0], int(lines[1])
    return None, 0

def main():
    start_time = time.time()
    max_p = get_max_page()
    print(f"HoF - {max_p}を処理します")

    csv_path, start_p = load_progress()
    if csv_path and os.path.exists(csv_path):
        print(f"再開モード: {csv_path} (Page {start_p + 1}から)")
    else:
        timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        csv_path = f"../NF_HallofFame_{timestamp}.csv"
        with open(csv_path, 'w', newline='', encoding='utf-8-sig') as f:
            csv.DictWriter(f, fieldnames=FINAL_HEADERS_ORDER).writeheader()

    for p in range(start_p + 1, max_p + 1):
        # 5分制限チェック
        if time.time() - start_time > MAX_RUN_TIME:
            print(f"!!! 制限時間に達しました。進捗を保存して中断します (Page: {p-1}/{max_p}) !!!")
            sys.exit(100) # run_all.py側で再実行を判断するためのコード

        url = f"{BASE_LIST_URL}?page={p}"
        
        try:
            res = session.get(url, timeout=10)
            soup = BeautifulSoup(res.text, 'html.parser')
            table = soup.find('table', class_='content_table_H')
            if not table: continue
            rows = table.find_all('tr')[1:] # ヘッダー飛ばし
            
            with ThreadPoolExecutor(max_workers=MAX_THREADS) as executor:
                results = list(executor.map(extract_player_data, rows))
                
                with open(csv_path, 'a', newline='', encoding='utf-8-sig') as f:
                    writer = csv.DictWriter(f, fieldnames=FINAL_HEADERS_ORDER)
                    for r in results:
                        if r: writer.writerow({h: r.get(h, '') for h in FINAL_HEADERS_ORDER})
            
            save_progress(csv_path, p)
            gc.collect() # メモリ解放
                    
        except Exception as e:
            print(f"Error Page {p}: {e}")

    if os.path.exists(PROGRESS_FILE): os.remove(PROGRESS_FILE)
    print(f"- 2 - get_hof.pyが完了しました。")
    sys.exit(0) # 完全に終わった場合は 0 を返す

if __name__ == "__main__":
    main()