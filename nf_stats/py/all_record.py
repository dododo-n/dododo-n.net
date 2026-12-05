import csv
import os
from datetime import datetime

# --- 設定 ---
MASTER_FILE = '../NF_ALL_ID_MASTER.csv'
RECORD_BASE_DIR = '../Record'
CSV_ENCODING = 'utf-8-sig'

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

def main():
    if not os.path.exists(MASTER_FILE):
        print(f"{MASTER_FILE} が見つかりません。")
        return

    processed_data = []
    with open(MASTER_FILE, mode='r', encoding=CSV_ENCODING) as f:
        reader = csv.DictReader(f)
        for row in reader:
            b = to_float(row.get('Battles', 0))
            if b < 1: continue
            
            w = to_float(row.get('Win', 0))
            row['Battles'] = b
            row['Win'] = w
            row['Win Rate'] = (w / b * 100) if b > 0 else 0.0
            
            # --- フィルタリング用数値の計算 ---
            win_ratio = (w / b) if b > 0 else 0.0

            # Weeklyと同じWin Ratio Filter
            if win_ratio < 0.5:
                row['Win Ratio Filter'] = 2.5
            elif win_ratio >= 0.66:
                row['Win Ratio Filter'] = win_ratio * 10
            else:
                row['Win Ratio Filter'] = (win_ratio * 10) - 2.5
            
            total_sunk = sum(to_float(row.get(col, 0)) for col in SUNK_COLUMNS_BASE)
            row['Calculated Total Sunk Avg'] = (total_sunk / b)
            
            # 各項目の平均値
            for col in [TONNAGE_SUNK_COL] + SUNK_COLUMNS_BASE:
                val = to_float(row.get(col, 0))
                row[col] = val
                row[f'Avg {col}'] = (val / b)
            
            processed_data.append(row)

    record_results = []

    for sort_col, label in RANKING_DEFINITIONS:
        # --- 基本フィルタ ---
        if sort_col == 'Win Rate':
            # 勝率は1戦以上のみ
            filtered = [r for r in processed_data if r['Battles'] >= 1]
        elif sort_col == 'Battles':
            filtered = processed_data
        else:
            # 平均値および累計撃沈系には「100戦以上」かつ「Win Ratioフィルタ」を適用
            filtered = [
                r for r in processed_data 
                if r['Battles'] >= 100 
                and not (r['Calculated Total Sunk Avg'] > r['Win Ratio Filter'])
            ]

        if not filtered:
            continue

        # 平均の算出
        values = [r.get(sort_col, 0.0) for r in filtered]
        avg_overall = sum(values) / len(values)

        # 1位の抽出
        filtered.sort(key=lambda x: (-x.get(sort_col, 0), -x['Battles']))
        top_p = filtered[0]

        # 備考
        remark1_label, remark1_val = "", ""
        remark2_label, remark2_val = "Total Battles", int(top_p['Battles'])

        if sort_col == 'Battles':
            remark1_label, remark1_val = "Win Rate", f"{top_p['Win Rate']:.3f}%"
        elif sort_col == 'Win Rate':
            remark1_label, remark1_val = "Total Wins", int(top_p['Win'])
        elif sort_col.startswith('Avg '):
            orig_col = sort_col.replace('Avg ', '', 1)
            remark1_label, remark1_val = f"Total {orig_col}", int(top_p[orig_col])
        else:
            remark1_label, remark1_val = f"Avg {sort_col}", f"{top_p[f'Avg {sort_col}']:.3f}"

        # 1位のスコアの表示形式を調整
        if 'Avg' in label or 'Rate' in label:
            display_score = round(top_p[sort_col], 3)
        else:
            # Total Battles, Total Tonnage, 各艦種撃沈数累計などは整数にする
            display_score = int(round(top_p[sort_col]))

        record_results.append({
            'Category': label,
            'Average (Filtered)': round(avg_overall, 3),
            'Top ID': top_p['Account'],
            'Top Score': display_score,
            'Remark1_Label': remark1_label,
            'Remark1_Value': remark1_val,
            'Remark2_Label': remark2_label,
            'Remark2_Value': int(top_p['Battles']) # 戦闘数備考も整数
        })

    # 保存
    output_dir = os.path.join(RECORD_BASE_DIR, 'ALL')
    os.makedirs(output_dir, exist_ok=True)
    output_file = os.path.join(output_dir, "NF_all_record.csv")
    
    headers = ['Category', 'Average (Filtered)', 'Top ID', 'Top Score', 'Remark1_Label', 'Remark1_Value', 'Remark2_Label', 'Remark2_Value']
    with open(output_file, mode='w', encoding=CSV_ENCODING, newline='') as f:
        writer = csv.DictWriter(f, fieldnames=headers)
        writer.writeheader()
        writer.writerows(record_results)

    print("- 7 - all_record.pyが完了しました。")

if __name__ == '__main__':
    main()