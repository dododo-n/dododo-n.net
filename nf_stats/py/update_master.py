import csv
import os
import glob
import shutil
from datetime import datetime

# --- 設定 ---
KEY_COLUMN = 'Account'
SORT_COLUMN = 'Account Num'
MASTER_FILE = '../NF_ALL_ID_MASTER.csv'
RANKING_PATTERN = '../NF_Ranking_*.csv'
HOF_PATTERN = '../NF_HallofFame_*.csv'
ARCHIVE_DIR = '../Archive'
CSV_ENCODING = 'utf-8-sig'

FINAL_HEADERS = [
    'Account', 'Fleet', 'Squadron', 'Last Connected', 'Account Num', 'Battles', 
    'Win', 'Tonnage Sunk', '# of Frigates(FF) Sunk', '# of Destroyers(DD) Sunk', 
    '# of Light Cruisers(CL) Sunk', '# of Heavy Cruisers(CA) Sunk', '# of Carriers(CV) Sunk', 
    '# of Battleships(BB) Sunk', '# of Submarines(SS) Sunk', 'Overall Rankings', 'Level Rankings'
]

TONNAGE_MAP = {
    'Tonnage Sunken': 'Tonnage Sunk',
}

INTEGER_COLUMNS = [
    'Battles', 'Win', 'Tonnage Sunk', '# of Frigates(FF) Sunk', 
    '# of Destroyers(DD) Sunk', '# of Light Cruisers(CL) Sunk', 
    '# of Heavy Cruisers(CA) Sunk', '# of Carriers(CV) Sunk', 
    '# of Battleships(BB) Sunk', '# of Submarines(SS) Sunk', 'Level Rankings',
    'Account Num',        
    'Overall Rankings'    
]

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
        os.makedirs(ARCHIVE_DIR, exist_ok=True)
        return None
    
    # 数字8桁のフォルダをリストアップ
    folders = [f for f in os.listdir(ARCHIVE_DIR) 
               if os.path.isdir(os.path.join(ARCHIVE_DIR, f)) and f.isdigit() and len(f) == 8]
    if not folders:
        return None
    folders.sort()
    return os.path.join(ARCHIVE_DIR, folders[-1])

def clean_to_int(value):
    if value is None or value == '':
        return None
    try:
        clean_val = str(value).replace(',', '').replace('"', '').strip()
        return int(float(clean_val))
    except (ValueError, TypeError):
        return None

def load_standardized_dict(file_path, key_col, encoding, header_map):
    data_dict = {}
    if not file_path or not os.path.exists(file_path):
        return data_dict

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
            
            for col in INTEGER_COLUMNS:
                if col in new_row:
                    new_row[col] = clean_to_int(new_row[col])
            
            data_dict[acc] = new_row
            
    return data_dict

# --- メイン処理関数 ---

def update_master_data():
    latest_ranking_file = get_latest_file(RANKING_PATTERN)
    latest_hof_file = get_latest_file(HOF_PATTERN)

    if not latest_ranking_file or not latest_hof_file:
        return

    try:
        master_data = load_standardized_dict(MASTER_FILE, KEY_COLUMN, CSV_ENCODING, TONNAGE_MAP)
        ranking_data = load_standardized_dict(latest_ranking_file, KEY_COLUMN, CSV_ENCODING, TONNAGE_MAP)
        hof_data = load_standardized_dict(latest_hof_file, KEY_COLUMN, CSV_ENCODING, TONNAGE_MAP)

        all_accounts = set(master_data.keys()) | set(ranking_data.keys()) | set(hof_data.keys())
        updated_list = []

        for acc in all_accounts:
            if acc in hof_data:
                row = hof_data[acc].copy()
            elif acc in ranking_data:
                row = ranking_data[acc].copy()
            else:
                row = master_data[acc].copy()

            if acc in master_data:
                m_row = master_data[acc]
                for key, val in m_row.items():
                    if row.get(key) is None:
                        row[key] = val
                row['Account Num'] = m_row.get('Account Num')

            updated_list.append(row)

    except Exception as e:
        print(f"ファイル処理中に予期せぬエラーが発生しました: {e}")
        return

    # 3. Account Num の補完
    existing_nums = [r['Account Num'] for r in updated_list if r['Account Num'] is not None]
    if existing_nums:
        imputation_value = min(existing_nums) - 1
        for r in updated_list:
            if r['Account Num'] is None:
                r['Account Num'] = imputation_value

    # 4. ソート
    updated_list.sort(key=lambda x: x['Account Num'] if x['Account Num'] is not None else float('inf'))

    # 5. バックアップと移動 (追加ロジック)
    now = datetime.now()
    current_time_str = now.strftime("%Y%m%d_%H%M%S")
    current_date_str = now.strftime("%Y%m%d")
    backup_file_name = f"NF_ALL_ID_MASTER_{current_time_str}.csv"
    
    try:
        if os.path.exists(MASTER_FILE):
            # 一時的にリネーム
            os.rename(MASTER_FILE, backup_file_name)
            
            # 既存の最新アーカイブフォルダを探す
            prev_archive_folder = get_latest_archive_folder()
            if prev_archive_folder:
                shutil.move(backup_file_name, os.path.join(prev_archive_folder, backup_file_name))
            else:
                print(f"   -> 以前のアーカイブフォルダが見つからないため、直下に保持します。")

        # 6. 新しいマスターファイルの書き出し
        sample_row = updated_list[0] if updated_list else {}
        output_fieldnames = FINAL_HEADERS + [k for k in sample_row.keys() if k not in FINAL_HEADERS]

        with open(MASTER_FILE, mode='w', encoding=CSV_ENCODING, newline='') as f:
            writer = csv.DictWriter(f, fieldnames=output_fieldnames, quoting=csv.QUOTE_MINIMAL, extrasaction='ignore')
            writer.writeheader()
            writer.writerows(updated_list)

        # 7. 当日のアーカイブ作成と配布ファイルの移動 (追加ロジック)
        new_archive_dir = os.path.join(ARCHIVE_DIR, current_date_str)
        os.makedirs(new_archive_dir, exist_ok=True)

        # Ranking と HoF ファイルを移動
        files_to_move = glob.glob(RANKING_PATTERN) + glob.glob(HOF_PATTERN)
        for f_path in files_to_move:
            shutil.move(f_path, os.path.join(new_archive_dir, os.path.basename(f_path)))
            
    except Exception as e:
        return

    print("- 4 - update_master.pyが完了しました。")

if __name__ == "__main__":
    if not os.path.exists(MASTER_FILE):
        print(f"エラー: 基準ファイル '{MASTER_FILE}' が見つかりません。")
    else:
        update_master_data()