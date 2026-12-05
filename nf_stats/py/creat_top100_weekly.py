import csv
import os
import glob
from datetime import datetime

# --- 設定 ---

# スクリプトがある場所 (pyフォルダ) の絶対パスを取得
BASE_PY_DIR = os.path.dirname(os.path.abspath(__file__))

# Weeklyフォルダへのパスを絶対パスで作成
# pyの親フォルダにある Weekly を指すように設定
ALL_DIR_PATTERN = os.path.join(BASE_PY_DIR, '..', 'Weekly', '20*')


DIFF_FILE_PATTERN = '../NF_diff_*.csv' 
CSV_ENCODING = 'utf-8-sig'
TOP_N = 100 

# カラム定義
SUNK_COLUMNS_BASE = [
    '# of Frigates(FF) Sunk', '# of Destroyers(DD) Sunk', 
    '# of Light Cruisers(CL) Sunk', '# of Heavy Cruisers(CA) Sunk', 
    '# of Carriers(CV) Sunk', '# of Battleships(BB) Sunk', 
    '# of Submarines(SS) Sunk'
]
TONNAGE_SUNK_COL = 'Tonnage Sunk'

RANKING_DEFINITIONS = [
    ('Battles', 'Battles.csv'),
    ('Tonnage Sunk', 'Tonnage Sunk.csv'),
    ('# of Battleships(BB) Sunk', 'BB Sunk.csv'),
    ('# of Carriers(CV) Sunk', 'CV Sunk.csv'),
    ('# of Heavy Cruisers(CA) Sunk', 'CA Sunk.csv'),
    ('# of Light Cruisers(CL) Sunk', 'CL Sunk.csv'),
    ('# of Destroyers(DD) Sunk', 'DD Sunk.csv'),
    ('# of Frigates(FF) Sunk', 'FF Sunk.csv'),
    ('# of Submarines(SS) Sunk', 'SS Sunk.csv'),
    ('Win Rate', 'Win Rate.csv'),
    ('Avg Tonnage Sunk', 'Avg Tonnage Sunk.csv'),
    ('Avg # of Battleships(BB) Sunk', 'Avg BB Sunk.csv'),
    ('Avg # of Carriers(CV) Sunk', 'Avg CV Sunk.csv'),
    ('Avg # of Heavy Cruisers(CA) Sunk', 'Avg CA Sunk.csv'),
    ('Avg # of Light Cruisers(CL) Sunk', 'Avg CL Sunk.csv'),
    ('Avg # of Destroyers(DD) Sunk', 'Avg DD Sunk.csv'),
    ('Avg # of Frigates(FF) Sunk', 'Avg FF Sunk.csv'),
    ('Avg # of Submarines(SS) Sunk', 'Avg SS Sunk.csv'),
]

# --- ユーティリティ関数 ---

def to_float(val):
    try:
        return float(str(val).replace(',', '').replace('"', '').strip())
    except (ValueError, TypeError):
        return 0.0

def get_dynamic_win_max_filter():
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
        
        # 1日143戦ペースで上限を計算
        return delta_days * 143
        
    except ValueError:
        return 1000

def calculate_stats(data_list, win_max_limit):
    """各行の統計計算と、動的な最小Battlesしきい値の算出"""
    valid_battles = []
    
    for row in data_list:
        b = to_float(row.get('Battles', 0))
        w = to_float(row.get('Win', 0))
        
        # 基本統計
        row['Battles'] = b
        row['Win'] = w
        row['Win Rate'] = (w / b * 100) if b > 0 else 0.0
        
        win_ratio = (w / b) if b > 0 else 0.0

        # Win Ratio Filter の計算 (w/b を比率として使用)
        if win_ratio < 0.5:
            row['Win Ratio Filter'] = 2.5
        elif win_ratio >= 0.66:
            row['Win Ratio Filter'] = win_ratio * 10
        else:
            row['Win Ratio Filter'] = (win_ratio * 10) - 2.5
            
        # 撃沈数合計と平均
        total_sunk = sum(to_float(row.get(col, 0)) for col in SUNK_COLUMNS_BASE)
        row['Total Sunk Count'] = total_sunk
        row['Calculated Total Sunk Avg'] = (total_sunk / b) if b > 0 else 0.0
        
        # Avg系カラムの作成
        for col in [TONNAGE_SUNK_COL] + SUNK_COLUMNS_BASE:
            val = to_float(row.get(col, 0))
            row[col] = val
            row[f'Avg {col}'] = (val / b) if b > 0 else 0.0

        # Battles平均算出用のリスト作成 (1 <= B <= WIN_MAX_FILTER)
        if 1 <= b <= win_max_limit:
            valid_battles.append(b)
            
    # 動的な最小Battlesフィルタの計算
    min_battles = (sum(valid_battles) / len(valid_battles) / 10) if valid_battles else 10
    return data_list, min_battles

# --- メイン処理 ---

def main():
    # 1. ファイル検索と日付準備
    latest_diff = max(glob.glob(DIFF_FILE_PATTERN), key=os.path.getctime) if glob.glob(DIFF_FILE_PATTERN) else None
    if not latest_diff:
        print("差分ファイルが見つかりません。")
        return

    current_date_str = datetime.now().strftime('%Y%m%d')
    output_dir = os.path.join('../Weekly', current_date_str)
    os.makedirs(output_dir, exist_ok=True)

    # 2. 動的フィルタ定数の取得
    win_max_filter = get_dynamic_win_max_filter()

    # 3. データ読み込み
    raw_data = []
    with open(latest_diff, mode='r', encoding=CSV_ENCODING) as f:
        reader = csv.DictReader(f)
        raw_data = [row for row in reader]

    # 4. 統計計算と最小Battlesの決定
    processed_data, min_battles_filter = calculate_stats(raw_data, win_max_filter)
    print(f"戦闘数フィルタ: {min_battles_filter:.2f}")

    # 5. 各ランキングの生成
    for sort_col, filename in RANKING_DEFINITIONS:
        exclude_prefixes = ('nffmt', 'team_event', 'teamfm', 'teamnf')
        # フィルタリング
        filtered = [
            r for r in processed_data
            if r['Battles'] >= min_battles_filter 
            and r['Battles'] < win_max_filter
            and not (r['Calculated Total Sunk Avg'] > r['Win Ratio Filter'])
            and not r['Account'].lower().startswith(exclude_prefixes)
        ]

        # ソート: 第一優先(指定カラム降順), 第二優先(Battles降順), 第三優先(Account昇順)
        filtered.sort(key=lambda x: (-x.get(sort_col, 0), -x['Battles'], x['Account']))

        # 順位付け (同点考慮なしの単純順位)
        for i, row in enumerate(filtered):
            row['Rank'] = i + 1

        # 上位100件
        top_n = filtered[:TOP_N]

        # 保存用カラムの決定
        base_cols = ['Rank', 'Account', 'Fleet']
        if sort_col == 'Battles':
            save_cols = base_cols + ['Battles', 'Win', 'Win Rate']
        elif sort_col == 'Tonnage Sunk':
            save_cols = base_cols + ['Tonnage Sunk', 'Avg Tonnage Sunk']
        elif sort_col == 'Win Rate':
            save_cols = base_cols + ['Win Rate', 'Battles']
        elif sort_col.startswith('# of'):
            save_cols = base_cols + [sort_col, f'Avg {sort_col}']
        elif sort_col.startswith('Avg '):
            orig = sort_col.replace('Avg ', '', 1)
            save_cols = base_cols + [sort_col, orig, 'Battles']
        else:
            save_cols = base_cols + [sort_col]

        # CSV出力
        out_path = os.path.join(output_dir, filename)
        with open(out_path, mode='w', encoding=CSV_ENCODING, newline='') as f:
            writer = csv.DictWriter(f, fieldnames=save_cols, extrasaction='ignore')
            writer.writeheader()
            writer.writerows(top_n)

    print(f"- 6 - creat_top100_weekly.pyが完了しました。")

if __name__ == '__main__':
    main()