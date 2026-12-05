import csv
import os
import glob
from datetime import datetime

# --- 設定 ---
DIFF_FILE_PATTERN = '../NF_diff_*.csv'
# スクリプトがある場所 (pyフォルダ) の絶対パスを取得
BASE_PY_DIR = os.path.dirname(os.path.abspath(__file__))

# Weeklyフォルダへのパスを絶対パスで作成
# pyの親フォルダにある Weekly を指すように設定
ALL_DIR_PATTERN = os.path.join(BASE_PY_DIR, '..', 'Record', '20*')

RECORD_BASE_DIR = '../Record'  # ベースディレクトリ
CSV_ENCODING = 'utf-8-sig'

# 運営IDの除外プレフィックス
EXCLUDE_PREFIXES = ('nffmt', 'team_event', 'teamfm', 'teamnf')

SUNK_COLUMNS_BASE = [
    '# of Frigates(FF) Sunk', '# of Destroyers(DD) Sunk', 
    '# of Light Cruisers(CL) Sunk', '# of Heavy Cruisers(CA) Sunk', 
    '# of Carriers(CV) Sunk', '# of Battleships(BB) Sunk', 
    '# of Submarines(SS) Sunk'
]
TONNAGE_SUNK_COL = 'Tonnage Sunk'

RANKING_DEFINITIONS = [
    ('Battles', 'Total Battles'),
    ('Tonnage Sunk', 'Total Tonnage Sunk'),
    ('# of Battleships(BB) Sunk', 'Total BB Sunk'),
    ('# of Carriers(CV) Sunk', 'Total CV Sunk'),
    ('# of Heavy Cruisers(CA) Sunk', 'Total CA Sunk'),
    ('# of Light Cruisers(CL) Sunk', 'Total CL Sunk'),
    ('# of Destroyers(DD) Sunk', 'Total DD Sunk'),
    ('# of Frigates(FF) Sunk', 'Total FF Sunk'),
    ('# of Submarines(SS) Sunk', 'Total SS Sunk'),
    ('Win Rate', 'Win Rate'),
    ('Avg Tonnage Sunk', 'Avg Tonnage Sunk'),
    ('Avg # of Battleships(BB) Sunk', 'Avg BB Sunk'),
    ('Avg # of Carriers(CV) Sunk', 'Avg CV Sunk'),
    ('Avg # of Heavy Cruisers(CA) Sunk', 'Avg CA Sunk'),
    ('Avg # of Light Cruisers(CL) Sunk', 'Avg CL Sunk'),
    ('Avg # of Destroyers(DD) Sunk', 'Avg DD Sunk'),
    ('Avg # of Frigates(FF) Sunk', 'Avg FF Sunk'),
    ('Avg # of Submarines(SS) Sunk', 'Avg SS Sunk'),
]

def to_float(val):
    try:
        return float(str(val).replace(',', '').replace('"', '').strip())
    except (ValueError, TypeError):
        return 0.0

def get_dynamic_battle_max_filter():
    # 1. フォルダ一覧を取得
    all_folders = [f for f in glob.glob(ALL_DIR_PATTERN) if os.path.isdir(f)]
    
    # 2. 今日の日付文字列を取得 (例: "20251218")
    today_str = datetime.now().strftime('%Y%m%d')
    
    # 3. 今日のフォルダを除外してリストを再作成
    past_folders = [f for f in all_folders if os.path.basename(f) != today_str]
    
    if not past_folders:
        return 1000
    
    # 4. 今日を除いた中から最新のフォルダ（20251203など）を取得
    latest_folder_name = max([os.path.basename(f) for f in past_folders])
    
    try:
        prev_date = datetime.strptime(latest_folder_name, '%Y%m%d')
        # 現在時刻との差分を計算
        delta_days = (datetime.now() - prev_date).days
        
        # 1日未満（同日実行など）の場合は1日として扱う
        if delta_days < 1:
            delta_days = 1
        
        # 1日135戦ペースで上限を計算
        return delta_days * 135
        
    except ValueError:
        return 1000

def calculate_stats(data_list, battle_max_limit):
    valid_battles = []
    processed_list = []
    
    for row in data_list:
        # 運営IDの除外
        account = row.get('Account', '')
        if account.lower().startswith(EXCLUDE_PREFIXES):
            continue
            
        b = to_float(row.get('Battles', 0))
        w = to_float(row.get('Win', 0))
        row['Battles'] = b
        row['Win'] = w
        row['Win Rate'] = (w / b * 100) if b > 0 else 0.0
        
        win_ratio = (w / b) if b > 0 else 0.0
        if win_ratio < 0.5:
            row['Win Ratio Filter'] = 2.5
        elif win_ratio >= 0.66:
            row['Win Ratio Filter'] = win_ratio * 10
        else:
            row['Win Ratio Filter'] = (win_ratio * 10) - 2.5
            
        total_sunk = sum(to_float(row.get(col, 0)) for col in SUNK_COLUMNS_BASE)
        row['Total Sunk Count'] = total_sunk
        row['Calculated Total Sunk Avg'] = (total_sunk / b) if b > 0 else 0.0
        
        for col in [TONNAGE_SUNK_COL] + SUNK_COLUMNS_BASE:
            val = to_float(row.get(col, 0))
            row[col] = val
            row[f'Avg {col}'] = (val / b) if b > 0 else 0.0

        if 1 <= b <= battle_max_limit:
            valid_battles.append(b)
        
        processed_list.append(row)
            
    min_battles = (sum(valid_battles) / len(valid_battles) / 10) if valid_battles else 10
    return processed_list, min_battles

def main():
    diff_files = glob.glob(DIFF_FILE_PATTERN)
    if not diff_files:
        print("差分ファイルが見つかりません。")
        return
    latest_diff = max(diff_files, key=os.path.getctime)

    raw_data = []
    with open(latest_diff, mode='r', encoding=CSV_ENCODING) as f:
        reader = csv.DictReader(f)
        raw_data = [row for row in reader]

    battle_max_filter = get_dynamic_battle_max_filter()

    processed_data, min_battles_filter = calculate_stats(raw_data, battle_max_filter)

    avg_source = [
	r for r in processed_data
	if r['Battles'] >= 1
        and r['Battles'] < battle_max_filter
        and not (r['Calculated Total Sunk Avg'] > r['Win Ratio Filter'])
    ]

    top_source = [
        r for r in processed_data
        if r['Battles'] >= min_battles_filter 
        and r['Battles'] < battle_max_filter
        and not (r['Calculated Total Sunk Avg'] > r['Win Ratio Filter'])
    ]

    record_results = []
    for sort_col, label in RANKING_DEFINITIONS:
        values = [r.get(sort_col, 0.0) for r in avg_source]
        avg_overall = sum(values) / len(values) if values else 0.0

        if top_source:
            top_source.sort(key=lambda x: (-x.get(sort_col, 0), -x['Battles']))
            top_p = top_source[0]
            
            remark1_label, remark1_val = "", ""
            remark2_label, remark2_val = "Total Battles", int(top_p['Battles'])

            if sort_col == 'Battles':
                remark1_label, remark1_val = "Win Rate", f"{top_p['Win Rate']:.3f}%"
            elif sort_col == 'Win Rate':
                remark1_label, remark1_val = "Total Wins", int(top_p['Win'])
            elif sort_col.startswith('Avg '):
                orig_col = sort_col.replace('Avg ', '', 1)
                remark1_label, remark1_val = f"Total {orig_col}", int(round(top_p[orig_col]))
            elif sort_col in SUNK_COLUMNS_BASE or sort_col == TONNAGE_SUNK_COL:
                remark1_label, remark1_val = f"Avg {sort_col}", f"{top_p[f'Avg {sort_col}']:.3f}"

            # 表示用スコアの整数化/小数点判定
            if 'Avg' in label or 'Rate' in label:
                display_score = round(top_p[sort_col], 3)
            else:
                display_score = int(round(top_p[sort_col]))

            record_results.append({
                'Category': label,
                'Average (All_B>=1)': round(avg_overall, 3),
                'Top ID': top_p['Account'],
                'Top Score': display_score,
                'Remark1_Label': remark1_label,
                'Remark1_Value': remark1_val,
                'Remark2_Label': remark2_label,
                'Remark2_Value': remark2_val
            })

    # --- 保存ディレクトリの作成 (YYYYMMDD形式のサブフォルダ) ---
    current_date = datetime.now().strftime('%Y%m%d')
    output_dir = os.path.join(RECORD_BASE_DIR, current_date)
    
    if not os.path.exists(output_dir):
        os.makedirs(output_dir, exist_ok=True)
    
    output_file = os.path.join(output_dir, f"NF_record_{current_date}.csv")
    
    headers = [
        'Category', 'Average (All_B>=1)', 'Top ID', 'Top Score', 
        'Remark1_Label', 'Remark1_Value', 'Remark2_Label', 'Remark2_Value'
    ]
    
    with open(output_file, mode='w', encoding=CSV_ENCODING, newline='') as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(record_results)

    print("- 8 - weekly_record.pyが完了しました。")

if __name__ == '__main__':
    main()