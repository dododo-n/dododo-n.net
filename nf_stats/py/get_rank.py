import requests
from bs4 import BeautifulSoup
import csv
import datetime
import re
import time
import os
import sys
from urllib.parse import urlparse, parse_qs, urljoin
from concurrent.futures import ThreadPoolExecutor
import gc

# --- 設定 ---
MAX_THREADS = 5
REQUEST_DELAY = 0
TIMEOUT = 5
PROGRESS_FILE = "progress_ranking.txt"
MAX_RUN_TIME = 300

# 定数
BASE_LIST_URL = "https://www.navyfield.com/Community/Ranking/List.aspx?server=1&category=1&searchType=1&searchValue="
BASE_VIEW_URL = "https://www.navyfield.com/Community/Ranking/View.aspx"
HEADERS = {'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'}

# 以前のコードにある Tonnage Sunken 修正ロジックが必要な場合はここへ追加してください
OVERFLOW_VALUE_1X = 4294967296 
OVERFLOW_VALUE_2X = OVERFLOW_VALUE_1X * 2 
OVERFLOW_VALUE_3X = OVERFLOW_VALUE_1X * 3 
OVERFLOW_TARGET_MAP = {"47690": 2, "48050": 1, "47797":1, "47792":1 ,"47697": 1, "47686": 1, "47701": 1, "52116": 1, "71569": 1}

FINAL_HEADERS_ORDER = [
    'Account', 'Fleet', 'Squadron', 'Last Connected', 'Account Num',
    'Battles', 'Win', 'Tonnage Sunken',
    '# of Frigates(FF) Sunk', '# of Destroyers(DD) Sunk', 
    '# of Light Cruisers(CL) Sunk', '# of Heavy Cruisers(CA) Sunk',
    '# of Carriers(CV) Sunk', '# of Battleships(BB) Sunk', 
    '# of Submarines(SS) Sunk', 'Overall Rankings', 'Level Rankings'
]

session = requests.Session()
adapter = requests.adapters.HTTPAdapter(pool_connections=MAX_THREADS, pool_maxsize=MAX_THREADS)
session.mount('https://', adapter)
session.headers.update(HEADERS)

def get_player_details(num):
    if not num: return {}
    url = f"{BASE_VIEW_URL}?num={num}&searchtype=1&category=1&server=1&searchvalue=&page=1"
    try:
        response = session.get(url, timeout=TIMEOUT)
        soup = BeautifulSoup(response.text, 'html.parser')
        details = {}
        table = soup.find('table', class_='content_table_R')
        if table:
            for row in table.find_all('tr'):
                cols = row.find_all('td')
                if len(cols) >= 2:
                    key = cols[0].get_text(strip=True)
                    val = cols[1].get_text(strip=True)
                    if key == 'Tonnage Sunken':
                        # ここにオーバーフロー補正を入れる
                        try:
                            v = int(val.replace(',', ''))
                            t_lvl = OVERFLOW_TARGET_MAP.get(num, 0)
                            corr = {1: OVERFLOW_VALUE_1X, 2: OVERFLOW_VALUE_2X, 3: OVERFLOW_VALUE_3X}.get(max(t_lvl, 1) if v < 0 else t_lvl, 0)
                            details[key] = str(v + corr)
                        except: details[key] = val.replace(',', '')
                    elif key == '# of Win & Battles':
                        parts = val.split('/')
                        if len(parts) == 2:
                            details['Win'], details['Battles'] = parts[0].strip(), parts[1].strip()
                    else:
                        details[key] = val
        return details
    except:
        return {}

def process_one_player(row_data):
    try:
        cols = row_data.find_all('td')
        if not cols or len(cols) < 5: return None
        acc_col = cols[0]
        acc_num = ""
        link = acc_col.find('a')
        if link and 'href' in link.attrs:
            m = re.search(r'num=(\d+)', link['href'])
            if m: acc_num = m.group(1)
        data = {
            'Account': acc_col.get_text(strip=True),
            'Fleet': cols[2].get_text(strip=True),
            'Squadron': cols[3].get_text(strip=True),
            'Last Connected': cols[-1].get_text(strip=True),
            'Account Num': acc_num
        }
        if acc_num:
            data.update(get_player_details(acc_num))
        return data
    except:
        return None

# --- 進捗管理関数 ---
def load_progress():
    if os.path.exists(PROGRESS_FILE):
        with open(PROGRESS_FILE, "r") as f:
            lines = f.read().splitlines()
            if len(lines) >= 2: return lines[0], int(lines[1])
    return None, 0

def save_progress(filename, page_idx):
    with open(PROGRESS_FILE, "w") as f:
        f.write(f"{filename}\n{page_idx}")

def main():
    start_time = time.time()
    
    try:
        res = session.get(BASE_LIST_URL + "&page=1", timeout=10)
        soup = BeautifulSoup(res.text, 'html.parser')
        max_p = 1
        wdpn = soup.find('div', class_='wdpn')
        if wdpn:
            last_img = wdpn.find('img', alt='Last')
            if last_img:
                m = re.search(r'page=(\d+)', last_img.parent.get('href', ''))
                if m: max_p = int(m.group(1))
        print(f"Ranking - {max_p} ページを処理します")
    except Exception as e:
        print(f"初期取得エラー: {e}")
        return

    # 進捗確認
    saved_csv, start_page = load_progress()
    if saved_csv and os.path.exists(saved_csv):
        csv_filename = saved_csv
        all_results = [] # 追記モードにするためメモリは空で開始
        print(f"再開: {csv_filename} ({start_page + 1}ページ目から)")
    else:
        timestamp = datetime.datetime.now().strftime('%Y%m%d_%H%M%S')
        csv_filename = f"../NF_Ranking_{timestamp}.csv"
        all_results = []
        with open(csv_filename, 'w', newline='', encoding='utf-8-sig') as f:
            csv.DictWriter(f, fieldnames=FINAL_HEADERS_ORDER).writeheader()
        start_page = 0

    # ループ開始
    for p in range(start_page + 1, max_p + 1):
        if time.time() - start_time > MAX_RUN_TIME:
            print(f"!!! 制限時間({MAX_RUN_TIME}秒)に達したため、進捗を保存して一時中断します !!!")
            # 進捗は save_progress(csv_filename, p) で保存済み（1ページごと）
            sys.exit(100)  # 中断を意味する独自の終了コード 100 を返す

        url = f"{BASE_LIST_URL}&page={p}"
        
        try:
            r = session.get(url, timeout=TIMEOUT)
            s = BeautifulSoup(r.text, 'html.parser')
            table = s.find('table', class_='content_table_R')
            if not table: continue
            rows = table.find_all('tr')[1:] 
            
            with ThreadPoolExecutor(max_workers=MAX_THREADS) as executor:
                page_results = list(executor.map(process_one_player, rows))
                # 1ページごとにCSVへ追記
                with open(csv_filename, 'a', newline='', encoding='utf-8-sig') as f:
                    writer = csv.DictWriter(f, fieldnames=FINAL_HEADERS_ORDER)
                    for res in page_results:
                        if res: writer.writerow({h: res.get(h, '') for h in FINAL_HEADERS_ORDER})
            
            save_progress(csv_filename, p)
                    
        except Exception as e:
            print(f"Page {p} スキップ: {e}")
            continue

    # 全ページ完了時
    if os.path.exists(PROGRESS_FILE):
        os.remove(PROGRESS_FILE)
    print(f"- 1 - get_rank.pyが完了しました。")
    sys.exit(0) # 完全に終わった場合は 0 を返す

if __name__ == "__main__":
    main()