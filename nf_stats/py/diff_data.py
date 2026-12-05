import csv
import os
import glob
import shutil
from datetime import datetime

# --- 設定 ---
KEY_COLUMN = 'Account'
MASTER_FILE = '../NF_ALL_ID_MASTER.csv'
RANKING_PATTERN = '../NF_Ranking_*.csv'
HOF_PATTERN = '../NF_HallofFame_*.csv'
ARCHIVE_DIR = '../Archive'
CSV_ENCODING = 'utf-8-sig'

# 差分を計算する統計量カラム
DIFF_COLUMNS_BASE = [
    'Battles', 'Win', 'Tonnage Sunk', '# of Frigates(FF) Sunk', 
    '# of Destroyers(DD) Sunk', '# of Light Cruisers(CL) Sunk', 
    '# of Heavy Cruisers(CA) Sunk', '# of Carriers(CV) Sunk', 
    '# of Battleships(BB) Sunk', '# of Submarines(SS) Sunk'
]

# Tonnageのヘッダー統一マッピング
TONNAGE_MAP = {'Tonnage Sunken': 'Tonnage Sunk'}

# 差分ファイルに含める付加情報
INFO_COLUMNS = ['Account', 'Fleet']

# --- ユーティリティ関数 ---

def get_latest_file(pattern):
    all_files = glob.glob(pattern)
    if not all_files:
        return None
    all_files.sort()
    return all_files[-1]

def get_latest_archive_folder():
    """../Archive/ 内にある YYYYMMDD 形式の最新フォルダを取得する"""
    if not os.path.exists(ARCHIVE_DIR):
        return None
    
    # 数字8桁のフォルダをリストアップ
    folders = [f for f in os.listdir(ARCHIVE_DIR) 
               if os.path.isdir(os.path.join(ARCHIVE_DIR, f)) and f.isdigit() and len(f) == 8]
    if not folders:
        return None
    folders.sort()
    return os.path.join(ARCHIVE_DIR, folders[-1])

def move_previous_diff():
    """既存の最新差分ファイルを最新アーカイブフォルダへ移動する"""
    latest_diff = get_latest_file('../NF_diff_*.csv')
    if not latest_diff:
        return

    target_folder = get_latest_archive_folder()
    if target_folder:
        try:
            shutil.move(latest_diff, os.path.join(target_folder, os.path.basename(latest_diff)))
        except Exception as e:
            print(f"   警告: 移動中にエラーが発生しました: {e}")
    else:
        print("0. アーカイブフォルダが見つからないため、前回の差分ファイルの移動をスキップします。")

def clean_numeric(value):
    if value is None or value == '':
        return 0.0
    try:
        clean_val = str(value).replace(',', '').replace('"', '').strip()
        return float(clean_val)
    except ValueError:
        return 0.0

def load_csv_to_dict(file_path, key_col, encoding, header_map):
    data_dict = {}
    if not os.path.exists(file_path):
        return {}
    with open(file_path, mode='r', encoding=encoding) as f:
        reader = csv.DictReader(f)
        for row in reader:
            new_row = {}
            for k, v in row.items():
                new_key = header_map.get(k, k)
                new_row[new_key] = v
            
            acc = new_row.get(key_col)
            if not acc:
                continue
            
            for col in DIFF_COLUMNS_BASE:
                new_row[col] = clean_numeric(new_row.get(col, 0))
            
            data_dict[acc] = new_row
    return data_dict

# --- メイン処理関数 ---

def calculate_and_output_diff():
    # --- 開始時の処理: 前回のファイルを移動 ---
    move_previous_diff()

    latest_ranking_file = get_latest_file(RANKING_PATTERN)
    latest_hof_file = get_latest_file(HOF_PATTERN)

    if not latest_ranking_file or not latest_hof_file:
        print("エラー: 最新のランキングファイルまたはHoFファイルが見つかりません。")
        return
    
    try:
        master_data = load_csv_to_dict(MASTER_FILE, KEY_COLUMN, CSV_ENCODING, TONNAGE_MAP)
        ranking_data = load_csv_to_dict(latest_ranking_file, KEY_COLUMN, CSV_ENCODING, TONNAGE_MAP)
        hof_data = load_csv_to_dict(latest_hof_file, KEY_COLUMN, CSV_ENCODING, TONNAGE_MAP)

        # HoFデータを優先結合
        latest_combined = ranking_data.copy()
        latest_combined.update(hof_data)

    except Exception as e:
        print(f"ファイル処理中にエラーが発生しました: {e}")
        return

    final_results = []
    for acc, latest_row in latest_combined.items():
        master_row = master_data.get(acc, {})
        diff_entry = {'Account': acc, 'Fleet': latest_row.get('Fleet', '')}
        
        for col in DIFF_COLUMNS_BASE:
            l_val = latest_row.get(col, 0.0)
            m_val = master_row.get(col, 0.0)
            diff_entry[col] = l_val - m_val
        final_results.append(diff_entry)

    # 4. ファイル出力
    timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")
    output_file = f"../NF_diff_{timestamp}.csv"
    output_headers = INFO_COLUMNS + DIFF_COLUMNS_BASE

    try:
        with open(output_file, mode='w', encoding=CSV_ENCODING, newline='') as f:
            writer = csv.DictWriter(f, fieldnames=output_headers, quoting=csv.QUOTE_MINIMAL)
            writer.writeheader()
            writer.writerows(final_results)
    except Exception as e:
        print(f"書き込み中にエラーが発生しました: {e}")
        return

    print("- 3 - diff_data.pyが完了しました。")

if __name__ == "__main__":
    if not os.path.exists(MASTER_FILE):
        print(f"エラー: 基準ファイル '{MASTER_FILE}' が見つかりません。")
    else:
        calculate_and_output_diff()