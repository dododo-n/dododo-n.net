import csv
import os
from datetime import datetime

# --- 設定 ---
INPUT_FILE = '../NF_ALL_ID_MASTER.csv' 
CSV_ENCODING = 'utf-8-sig'
TOP_N = 100 

CURRENT_DATE = datetime.now().strftime('%Y%m%d')
OUTPUT_DIR = os.path.join('../ALL', CURRENT_DATE)

# 統計量カラム
SUNK_COLUMNS_BASE = [
    '# of Frigates(FF) Sunk', 
    '# of Destroyers(DD) Sunk', 
    '# of Light Cruisers(CL) Sunk', 
    '# of Heavy Cruisers(CA) Sunk', 
    '# of Carriers(CV) Sunk', 
    '# of Battleships(BB) Sunk', 
    '# of Submarines(SS) Sunk'
]
TONNAGE_SUNK_COL = 'Tonnage Sunk'
ALL_STATS_FOR_AVG = [TONNAGE_SUNK_COL] + SUNK_COLUMNS_BASE

# ランキング定義 (ソート列名, 出力ファイル名, min_battles_filter適用?, anomaly_filter適用?)
RANKING_DEFINITIONS = [
    ('Battles', 'Battles.csv', False, False), 
    ('Tonnage Sunk', 'Tonnage Sunk.csv', False, False),
    ('# of Battleships(BB) Sunk', 'BB Sunk.csv', False, False),
    ('# of Carriers(CV) Sunk', 'CV Sunk.csv', False, False),
    ('# of Heavy Cruisers(CA) Sunk', 'CA Sunk.csv', False, False),
    ('# of Light Cruisers(CL) Sunk', 'CL Sunk.csv', False, False),
    ('# of Destroyers(DD) Sunk', 'DD Sunk.csv', False, False),
    ('# of Frigates(FF) Sunk', 'FF Sunk.csv', False, False),
    ('# of Submarines(SS) Sunk', 'SS Sunk.csv', False, False),
    ('Win Rate', 'Win Rate.csv', True, False),
    ('Avg Tonnage Sunk', 'Avg Tonnage Sunk.csv', True, True),
    ('Avg # of Battleships(BB) Sunk', 'Avg BB Sunk.csv', True, True),
    ('Avg # of Carriers(CV) Sunk', 'Avg CV Sunk.csv', True, True),
    ('Avg # of Heavy Cruisers(CA) Sunk', 'Avg CA Sunk.csv', True, True),
    ('Avg # of Light Cruisers(CL) Sunk', 'Avg CL Sunk.csv', True, True),
    ('Avg # of Destroyers(DD) Sunk', 'Avg DD Sunk.csv', True, True),
    ('Avg # of Frigates(FF) Sunk', 'Avg FF Sunk.csv', True, True),
    ('Avg # of Submarines(SS) Sunk', 'Avg SS Sunk.csv', True, True),
]

# --- ユーティリティ関数 ---

def to_float(val):
    """文字列から数値(float)へ変換。カンマや引用符を除去。変換不可なら0.0"""
    if val is None or val == '':
        return 0.0
    try:
        clean_val = str(val).replace(',', '').replace('"', '').strip()
        return float(clean_val)
    except (ValueError, TypeError):
        return 0.0

def calculate_stats(data_list):
    """統計量の計算を実行 (Win Rate, Averages, Anomaly Filters)"""

    for row in data_list:
        b = to_float(row.get('Battles', 0))
        w = to_float(row.get('Win', 0))
        
        # 数値型に上書き
        row['Battles'] = b
        row['Win'] = w
        
        # Win Rate
        row['Win Rate'] = (w / b * 100) if b > 0 else 0.0
        
        # 各種平均 (Avg)
        for col in ALL_STATS_FOR_AVG:
            val = to_float(row.get(col, 0))
            row[col] = val # 元のカラムも数値化
            row[f'Avg {col}'] = (val / b) if b > 0 else 0.0
            
        # 異常値検知用
        total_sunk = sum(to_float(row.get(col, 0)) for col in SUNK_COLUMNS_BASE)
        row['Calculated Total Sunk Avg'] = (total_sunk / b) if b > 0 else 0.0

        win_ratio = (w / b) if b > 0 else 0.0
        if win_ratio < 0.5:
            row['Win Ratio Filter'] = 2.5
        elif win_ratio >= 0.66:
            row['Win Ratio Filter'] = win_ratio * 10
        else:
            row['Win Ratio Filter'] = (win_ratio * 10) - 2.5
        
    return data_list

def generate_rankings(data_list):
    """各ランキングのフィルタ、ソート、CSV保存を実行"""
    os.makedirs(OUTPUT_DIR, exist_ok=True)

    for col_name, file_name, use_min_battles, use_anomaly in RANKING_DEFINITIONS:
        # 1. フィルタリング
        filtered_list = []

        exclude_prefixes = ('nffmt', 'team_event', 'teamfm', 'teamnf')

        for row in data_list:
            if row['Account'].lower().startswith(exclude_prefixes):
                continue

            # Battles 100 未満の除外
            if use_min_battles and row['Battles'] < 100:
                continue
            # 異常値フィルタ
            if use_anomaly:
                if row['Calculated Total Sunk Avg'] > row['Win Ratio Filter']:
                    continue
            filtered_list.append(row)

        # 2. ソート (指定カラム降順, Account Num昇順)
        # Account Num は文字列の場合があるため、ソート用に数値化して扱う
        filtered_list.sort(key=lambda x: (-x.get(col_name, 0), to_float(x.get('Account Num', 0))))

        # 3. 順位付け (method='min' 相当: 同じ値なら同じ順位)
        ranked_list = []
        current_rank = 1
        for i, row in enumerate(filtered_list):
            if i > 0:
                # 前の行と値が違えば、その時点のインデックス+1を順位にする
                if row.get(col_name) != filtered_list[i-1].get(col_name):
                    current_rank = i + 1
            
            row['Rank'] = current_rank
            ranked_list.append(row)
            
            if len(ranked_list) >= TOP_N and (i + 1 < len(filtered_list) and filtered_list[i+1].get(col_name) != row.get(col_name)):
                # TOP_Nを超え、かつ次の人と値が異なるなら終了（厳密にはTOP_N以上になる可能性ありだが、通常はhead(100)で切る）
                break
        
        # 保存用にTOP_Nでスライス
        final_top_n = ranked_list[:TOP_N]

        # 4. 出力カラムの決定
        base_cols = ['Rank', 'Account', 'Fleet', 'Account Num']
        if col_name == 'Battles':
            data_keys = base_cols + ['Battles', 'Win', 'Win Rate']
        elif col_name == 'Tonnage Sunk':
            data_keys = base_cols + ['Tonnage Sunk', 'Avg Tonnage Sunk']
        elif col_name == 'Win Rate':
            data_keys = base_cols + ['Win Rate', 'Battles']
        elif col_name.startswith('# of'):
            data_keys = base_cols + [col_name, f'Avg {col_name}']
        elif col_name.startswith('Avg '):
            orig_col = col_name.replace('Avg ', '', 1)
            data_keys = base_cols + [col_name, orig_col, 'Battles']
        else:
            data_keys = base_cols + [col_name]

        # CSV書き出し
        out_path = os.path.join(OUTPUT_DIR, file_name)
        with open(out_path, mode='w', encoding=CSV_ENCODING, newline='') as f:
            # data_keysに含まれるものだけを書き出す
            writer = csv.DictWriter(f, fieldnames=data_keys, extrasaction='ignore')
            writer.writeheader()
            writer.writerows(final_top_n)

    print(f"- 5 - creat_top100_all.pyが完了しました。")

# --- メイン実行 ---

if __name__ == '__main__':
    if not os.path.exists(INPUT_FILE):
        print(f"エラー: 基準ファイル '{INPUT_FILE}' が見つかりません。")
    else:
        try:
            with open(INPUT_FILE, mode='r', encoding=CSV_ENCODING) as f:
                reader = csv.DictReader(f)
                master_data = [row for row in reader]
            
            # 統計計算
            master_data = calculate_stats(master_data)
            
            # ランキング生成
            generate_rankings(master_data)
            
        except Exception as e:
            print(f"処理中に予期せぬエラーが発生しました: {e}")