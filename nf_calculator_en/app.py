import csv
import json
import os
import re
import random
import string
from datetime import datetime
from math import floor
from flask import Flask, render_template, request, jsonify, send_from_directory
from dotenv import load_dotenv

# .envファイルの内容を読み込む
load_dotenv()

app = Flask(__name__)



BASE_STORAGE_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), '..', 'nf_sailor')

# CSVヘッダーと内部キーの対応付け
CSV_HEADER_MAP = {
    '潜在': '潜(Pot)', '命中': '命(Acc)', '連射': '連(Rel)', '魚雷': '雷(Tor)', 
    '対空': '対(AA)', '修理': '修(Rep)', '保守': '保(Res)', '機関': '機(Eng)', 
    '偵察': '偵(Air)', '戦闘': '戦(Fig)', '攻撃': '攻(Bom)'
}

ABILITY_KEYS = list(CSV_HEADER_MAP.values())

# --- マップ/ボーナス定義 ---
ABILITY_RESULT_MAP = {
    '潜(Pot)': 'pot', '命(Acc)': 'acc', '連(Rel)': 'rel', '雷(Tor)': 'tor', 
    '対(AA)': 'aa',   '修(Rep)': 'rep', '保(Res)': 'res', '機(Eng)': 'eng', 
    '偵(Air)': 'air', '戦(Fig)': 'fig', '攻(Bom)': 'bom'
}

NATION_BONUS = {
    'USN': {'対(AA)': 2, '戦(Fig)': 5},
    'RN': {'修(Rep)': 3, '保(Res)': 3},
    'IJN': {'雷(Tor)': 2, '攻(Bom)': 3},
    'KM': {'命(Acc)': 4, '連(Rel)': 4, '機(Eng)': 2, '戦(Fig)': 2},
    'MN': {'保(Res)': 2, '戦(Fig)': 2},
    'SN': {'命(Acc)': 4, '連(Rel)': 4, '機(Eng)': 2, '戦(Fig)': 2}, 
    'RM': {'連(Rel)': 8, '戦(Fig)': 2},
    'CN': {'命(Acc)': 4, '連(Rel)': 4, '機(Eng)': 2, '戦(Fig)': 2}, 
    'N': {} 
}

# --- データ読み込み ---
def load_csv_data(filename):
    data = []
    base_dir = os.path.dirname(os.path.abspath(__file__))
    path = os.path.join(base_dir, 'csv', filename)
    if os.path.exists(path):
        try:
            with open(path, mode='r', encoding='utf-8-sig') as f:
                reader = csv.DictReader(f)
                data = [row for row in reader]
        except Exception as e:
            print(f"Error loading {filename}: {e}")
    return data

def load_crew_data():
    base_dir = os.path.dirname(os.path.abspath(__file__))
    csv_file_path = os.path.join(base_dir, 'csv', '水兵増加値.csv')
    data_list = []
    try:
        with open(csv_file_path, 'r', encoding='utf-8-sig') as f:
            reader = csv.DictReader(f)
            for row in reader:
                new_row = {}
                for csv_key, internal_key in CSV_HEADER_MAP.items():
                    try:
                        new_row[internal_key] = int(row.get(csv_key, 0))
                    except (ValueError, TypeError):
                        new_row[internal_key] = 0
                
                try: new_row['人数'] = int(row.get('人数', 0))
                except: new_row['人数'] = 0
                try: new_row['ReqLV'] = int(row.get('ReqLV', 0))
                except: new_row['ReqLV'] = 0
                    
                new_row['国籍'] = row.get('国籍', '').strip()
                new_row['兵種'] = row.get('兵種', '').strip()
                new_row['前職'] = row.get('前職', '').strip()
                new_row['KEY'] = f"{new_row['国籍']}{new_row['兵種']}"
                data_list.append(new_row)



    except Exception as e:
        print(f"Error loading CSV: {e}")
    return data_list

def get_crew_options():
    options = {}
    predecessor_map = {}
    initial_crew_list = {n: [] for n in ["USN", "RN", "IJN", "KM", "MN", "SN", "RM", "CN", "N"]}
    required_level_map = {} 
    
    for row in CREW_DATA:
        current = row['KEY'].strip()
        pre = row['前職'].strip()
        required_level_map[current] = row.get('ReqLV', 0)
        if not pre:
            initial_crew_list[row['国籍']].append(current)
        if pre:
            pre_name_cleaned = re.sub(r'\d+$', '', pre)
            if pre_name_cleaned not in predecessor_map:
                predecessor_map[pre_name_cleaned] = []
            predecessor_map[pre_name_cleaned].append(current) 

    options['predecessor_map'] = predecessor_map
    options['initial_crew_list'] = initial_crew_list 
    options['required_level_map'] = required_level_map
    return options

CREW_DATA = load_crew_data()
CREW_OPTIONS = get_crew_options()

# --- 基礎能力値計算 ---
def calculate_base_ability(inputs):
    # 初期化
    initial_values = {}
    for internal_key, prefix in ABILITY_RESULT_MAP.items():
        try:
            initial_values[internal_key] = int(inputs.get(f'{prefix}_initial', 0))
        except:
            initial_values[internal_key] = 0

    # 全ての項目に対して初期値15をセット
    base_abilities = {key: 15 for key in ABILITY_KEYS}
    all_values = list(initial_values.values())

    # --- 1. 全一致の特殊ケース (これらは即時リターン) ---
    if all(v == 19 for v in all_values):
        return {key: 30 for key in ABILITY_KEYS}
    if all(v == 18 for v in all_values):
        return {key: 35 for key in ABILITY_KEYS}
    if all(v == 14 for v in all_values):
        return {key: 16 for key in ABILITY_KEYS}
    if all(v == 16 for v in all_values):
        return {key: 20 for key in ABILITY_KEYS}

    # 各値の取得
    pot_val = initial_values['潜(Pot)']
    acc_val = initial_values['命(Acc)']
    rel_val = initial_values['連(Rel)']

    # 潜(Pot) 15 の特殊ケース
    other_keys = [k for k in ABILITY_KEYS if k != '潜(Pot)']
    other_vals = [initial_values[k] for k in other_keys]
    if pot_val == 15 and all(v == 12 for v in other_vals):
        base_abilities['潜(Pot)'] = 35
        for key in other_keys:
            base_abilities[key] = 32
        return base_abilities

    # --- 2. 【追加条件】17に関する特殊ペア (Acc/Rel) ---
    # relが17でaccが14の場合
    if rel_val == 17 and acc_val == 14:
        for key in ABILITY_KEYS:
            base_abilities[key] = 20
        base_abilities['連(Rel)'] = 19
        base_abilities['命(Acc)'] = 22
        return base_abilities

    # accが17でrelが14の場合
    if acc_val == 17 and rel_val == 14:
        for key in ABILITY_KEYS:
            base_abilities[key] = 20
        base_abilities['命(Acc)'] = 19
        base_abilities['連(Rel)'] = 22
        return base_abilities

    # --- 3. 【追加条件】17に関する一般ルール ---
    # 指定されたいずれかのキーが17の場合
    target_keys_17 = ['潜(Pot)', '雷(Tor)', '対(AA)', '修(Rep)', '保(Res)', '機(Eng)', '偵(Air)', '戦(Fig)', '攻(Bom)']
    if any(initial_values[k] == 17 for k in target_keys_17) or acc_val == 17 or rel_val == 17:
        for key in ABILITY_KEYS:
            base_abilities[key] = 19 if initial_values[key] == 17 else 20
        return base_abilities

    # --- 4. 既存の処理 (15, 13, Pot 18/16 など) ---
    if pot_val == 18 and all(v != 18 for k, v in initial_values.items() if k != '潜(Pot)'):
        base_abilities['潜(Pot)'] = 18
    if pot_val == 16 and all(v != 16 for k, v in initial_values.items() if k != 'Pot' and k in initial_values): # 安全策
        base_abilities['潜(Pot)'] = 14

    # 15の判定
    if acc_val == 15:
        base_abilities['命(Acc)'] = 21
        base_abilities['連(Rel)'] = 24
    if rel_val == 15:
        base_abilities['連(Rel)'] = 21
        base_abilities['命(Acc)'] = 24
        
    for key, val in initial_values.items():
        if val == 15:
            if key not in ['命(Acc)', '連(Rel)'] or (acc_val != 15 and rel_val != 15): 
                base_abilities[key] = 21

    # 13の判定
    if acc_val == 13:
        base_abilities['命(Acc)'] = 17
        base_abilities['連(Rel)'] = 19
    if rel_val == 13:
        base_abilities['連(Rel)'] = 17
        base_abilities['命(Acc)'] = 19
        
    for key, val in initial_values.items():
        if val == 13:
            if key not in ['命(Acc)', '連(Rel)'] or (acc_val != 13 and rel_val != 13):
                base_abilities[key] = 17

    return base_abilities

# --- ★ 詳細表示用テキスト生成ロジック ★ ---
def calculate_performance_details(performance_map, active_crew_names, selected_nation):
    """
    発揮値と選択されたClassに基づいて、2行目に表示する詳細テキストを生成する
    """
    details = {}
    
    # Classの判定フラグ
    has_sonar = any('Sonar' in name for name in active_crew_names)
    has_helmsman = any('Planes' in name for name in active_crew_names)
    has_weapon = any('Armament' in name for name in active_crew_names)
    has_engine = any('Engine' in name for name in active_crew_names)
    
    # 条件3: 「Class 選択None、Sailor、特別兵、Supportの状態で次のClassが選択Noneの場合」
    last_crew = active_crew_names[-1] if active_crew_names else 'NONE'
    basic_classes = ['Sailor', 'Special', 'Support', 'None', 'NONE']
    is_basic_class = any(bc in last_crew for bc in basic_classes) or last_crew == 'NONE'
    
    # 兵器系判定
    is_weapon_condition = has_weapon or is_basic_class

    # --- 1. 潜在 (Pot): Sonar / 操舵 / ガイドライン値 ---
    pot_perf = performance_map.get('pot', 0)
    pot_labels = []
    
    # Sonar
    if has_sonar:
        cap = 3500000
        pct = 100 if pot_perf >= cap else floor((pot_perf / cap) * 100)
        pot_labels.append(f"Sonar：{pct}%")
    
    # 操舵
    if has_helmsman:
        cap = 4800000 if selected_nation == 'KM' else 5800000
        pct = 100 if pot_perf >= cap else floor((pot_perf / cap) * 100)
        pot_labels.append(f"AirCharge：{pct}%")
    
    # 表示用リストの構築（行単位）
    pot_lines = []
    
    # 既存のラベル（Sonar/操舵）があれば結合して1行目（実質2行目）とする
    if pot_labels:
        pot_lines.append(" / ".join(pot_labels))

    # ★ 追加: ガイドライン値の計算 (発揮値 / 1111 - 1, 切り捨て)
    guideline_val = floor((pot_perf / 1111) - 1)
    pot_lines.append(f"ガイドライン値：{guideline_val}")

    # HTMLの改行タグで結合して詳細テキストにセット
    # JS側で innerHTML にセットされるため <br> が有効になります
    if pot_lines:
        details['pot_detail'] = "<br>".join(pot_lines)

    # --- 3. 兵器系 (命中, 連射, 魚雷) ---
    if is_weapon_condition:
        # 命中 (Acc)
        acc_perf = performance_map.get('acc', 0)
        acc_cap = 1600000
        acc_pct = 100 if acc_perf >= acc_cap else floor((acc_perf / acc_cap) * 100)
        details['acc_detail'] = f"Acc：{acc_pct}%"

        # 連射 (Rel)
        rel_perf = performance_map.get('rel', 0)
        rel_cap = 2070000
        rel_pct = 100 if rel_perf >= rel_cap else floor((rel_perf / rel_cap) * 100)
        details['rel_detail'] = f"Rel：{rel_pct}%"

        # 魚雷 (Tor)
        tor_perf = performance_map.get('tor', 0)
        tor_cap = 845000
        tor_pct = 100 if tor_perf >= tor_cap else floor((tor_perf / tor_cap) * 100)
        details['tor_detail'] = f"Tor：{tor_pct}%"

    # --- 4. 機関 (Eng): OH ---
    if has_engine:
        eng_perf = performance_map.get('eng', 0)
        oh_val = floor((eng_perf / 111111) * 10) / 10
        details['eng_detail'] = f"OH：{oh_val:.1f} 秒"

    # --- 5. 修理 (Rep): 全Class共通 ---
    rep_perf = performance_map.get('rep', 0)
    rep_val = round(rep_perf / 136550, 2)
    details['rep_detail'] = f"Repair：{rep_val:.2f} 秒"

    return details

# --- 計算メイン ---
def calculate_sheet_values(inputs):
    results = {}
    BASE_MULTIPLIER = 5
    BASE_CREW = 55
    ZERO_DATA = {key: 0 for key in ABILITY_KEYS}
    ZERO_DATA['人数'] = BASE_MULTIPLIER
    
    # ★ 1. 計算モードの取得
    mode = inputs.get('mode', 'sailor') # 'sailor' or 'seaman'

    try: max_level = int(inputs.get('setting_level', 125)) 
    except: max_level = 125
    max_level = max(1, min(max_level, 125))
    selected_nation = inputs.get('select_nation', 'N')
    
    # ★ 2. 特水ロジックの分岐 (甲板兵は強制なし)
    if mode == 'seaman':
        special_water_status = 'なし' 
        multiplier = 1.0 # 甲板兵は特水なしで固定
    else:
        special_water_status = str(inputs.get('special_water', 'None')).strip()
        multiplier = 1.2222 if special_water_status == 'Apply' else 1.0


    current_csv_sum = {key: 0 for key in ABILITY_KEYS}
    timeline_map = {}
    timeline_map[1] = {'crew_data': ZERO_DATA, 'effective_increase': {key: 0 for key in ABILITY_KEYS}}
    
    active_crew_names = [] # 選択された兵種名を保存

    for i in range(1, 7):
        crew_key = inputs.get(f'crew_type_{i}')
        try: reclass_level = int(inputs.get(f'reclass_lv_{i}', '1'))
        except: reclass_level = 1 
            
        crew_data = next((row for row in CREW_DATA if row.get('KEY') == crew_key), None)
        
        # ★ 転職2以降は甲板兵のみ選択可能 (JS側で制御されているが、念のため)
        if mode == 'seaman' and i >= 2 and crew_key != 'NONE' and 'Seaman' not in crew_key:
            break

        if crew_data:
            active_crew_names.append(crew_key) # 名前リストに追加
            for key in ABILITY_KEYS:
                current_csv_sum[key] += crew_data.get(key, 0)
            if reclass_level < max_level: 
                timeline_map[reclass_level] = {'crew_data': crew_data, 'effective_increase': current_csv_sum.copy()}
    
    if not active_crew_names:
        active_crew_names.append('NONE')

    csv_increase_sum = current_csv_sum.copy()
    accumulated_growth = {key: 0 for key in ABILITY_KEYS}
    calculated_max_crew = BASE_CREW
    sorted_milestones = sorted(timeline_map.keys())
    
    for i in range(len(sorted_milestones)):
        current_lv = sorted_milestones[i]
        next_lv = sorted_milestones[i+1] if i < len(sorted_milestones) - 1 else max_level
        if next_lv > max_level: next_lv = max_level
        span = next_lv - current_lv
        
        if span > 0:
            segment_data = timeline_map[current_lv]
            current_crew_data = segment_data['crew_data']
            current_csv_increase = segment_data['effective_increase']
            mult = current_crew_data.get('人数', BASE_MULTIPLIER)
            calculated_max_crew += span * mult
            for key in ABILITY_KEYS:
                try: prefix = ABILITY_RESULT_MAP[key]
                except: continue
                initial_val = int(inputs.get(f'{prefix}_initial', 0) or 0)
                effective_rate = current_csv_increase.get(key, 0) + initial_val
                accumulated_growth[key] += span * effective_rate

    results['max_crew'] = calculated_max_crew
    base_abilities_to_add = calculate_base_ability(inputs)
    nation_bonus_values = NATION_BONUS.get(selected_nation, {})
    
    veteran_limit = floor(calculated_max_crew * 0.50)
    results['veteran_limit'] = veteran_limit
    recruit_crew = int(inputs.get('recruit_crew') or 0)
    expert_crew = int(inputs.get('expert_crew') or 0)
    veteran_crew = int(inputs.get('veteran_crew') or 0)
    total_input_crew = recruit_crew + expert_crew + veteran_crew
    results['deficit_crew'] = calculated_max_crew - total_input_crew
    
    weight_mult = 0.5
    if selected_nation == 'USN': weight_mult = 0.53
    elif selected_nation == 'RN': weight_mult = 0.55
    elif selected_nation == 'KM': weight_mult = 0.565
    results['weight'] = floor(total_input_crew * weight_mult)
    results['ss_weight'] = floor(results['weight'] * 0.12)

    crew_factor_numerator = (veteran_crew * 4) + expert_crew
    performance_mult_factor = 0.0
    if calculated_max_crew > 0 and total_input_crew > 0:
        performance_mult_factor = (crew_factor_numerator * total_input_crew) / calculated_max_crew
    
    # パフォーマンス値の一時保存マップ (詳細計算用)
    performance_map = {}

    for internal_key, prefix in ABILITY_RESULT_MAP.items():
        initial_val = int(inputs.get(f'{prefix}_initial', 0) or 0)
        csv_sum = csv_increase_sum.get(internal_key, 0)
        temp_increase = csv_sum + initial_val
        
        # 増加値の計算 (特水の影響を受けるため、multiplierを使う)
        multiplied_and_rounded = round(temp_increase * multiplier, 2)
        results[f'{prefix}_increase'] = floor(multiplied_and_rounded)
        
        # 最終能力値の補正前合計
        growth_val = accumulated_growth.get(internal_key, 0)
        base_match_val = base_abilities_to_add.get(internal_key, 0)
        final_base_ability = base_match_val + initial_val
        nation_add = nation_bonus_values.get(internal_key, 0)
        pre_final_ability = growth_val + final_base_ability + nation_add
        
        # ★ 3. 能力値・発揮値の最終計算ロジック分岐
        if mode == 'seaman':
            # 甲板兵: 能力値 = floor( pre_final_ability * 0.07 )
            post_final_ability = pre_final_ability * 0.07
            # ★ 修正: マイナスを0に丸める
            final_ability_int = max(0, floor(post_final_ability))
                
            # 発揮値計算はJS側で行うため、ここでは 0 を設定
            final_performance = 0 
                
        else:
            # 通常水兵: 能力値 = floor( pre_final_ability * multiplier )
            post_final_ability = pre_final_ability * multiplier
            # ★ 修正: マイナスを0に丸める
            final_ability_int = max(0, floor(post_final_ability))
                
            # 通常水兵: 発揮値 = floor( performance_mult_factor * final_ability_int )
            raw_performance = performance_mult_factor * final_ability_int
            # ★ 修正: マイナスを0に丸める (floor(raw_performance) の結果も0未満にならないように)
            final_performance = max(0, floor(raw_performance))

            # 結果格納
        results[f'{prefix}_ability'] = final_ability_int
        results[f'{prefix}_performance'] = final_performance
        
        # マップに保存
        performance_map[prefix] = final_performance

    # ★ 4. 詳細情報の計算と追加 (水兵モードでのみ実行)
    if mode == 'sailor':
        details = calculate_performance_details(performance_map, active_crew_names, selected_nation)
        results.update(details)

    return results

@app.route('/')
def index():
    NATIONS = ["USN", "RN", "IJN", "KM", "MN", "SN", "RM", "CN", "N"]
    return render_template('index.html', crew_options=CREW_OPTIONS, nations=NATIONS, fcs_data=load_csv_data('FCS.csv'), gun_data=load_csv_data('艦砲.csv'), engine_data=load_csv_data('機関.csv'))

@app.route('/calculate', methods=['POST'])
def calculate_data():
    try:
        data = request.get_json()
        results = calculate_sheet_values(data)
        return jsonify(results)
    except Exception as e:
        print(f"Error: {e}")
        return jsonify({"error": "Error", "details": str(e)}), 500

@app.route('/save_json', methods=['POST'])
def save_json():
    try:
        data = request.get_json()
        filename = data.get('filename')
        content = data.get('content')
        
        if not filename or not content:
            return jsonify({"error": "Invalid data"}), 400

        # ファイル名からディレクトリトラバーサル対策（念のため）
        safe_filename = os.path.basename(filename)
        
        # 日付フォルダの作成 (YYYYMM)
        today_str = datetime.now().strftime('%Y%m')
        save_dir = os.path.join(BASE_STORAGE_DIR, today_str)
        
        if not os.path.exists(save_dir):
            os.makedirs(save_dir, exist_ok=True)
            
        file_path = os.path.join(save_dir, safe_filename)
        
        # JSONファイルとして保存
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(content, f, ensure_ascii=False, indent=2)
            
        return jsonify({"message": "Saved successfully", "path": file_path})
        
    except Exception as e:
        print(f"Save Error: {e}")
        return jsonify({"error": str(e)}), 500

@app.route('/load_json', methods=['GET'])
def load_json():
    try:
        target_id = request.args.get('id')
        if not target_id:
            return jsonify({"error": "No ID provided"}), 400
            
        # 安全な検索のため、IDは英数字のみに限定するなどのバリデーション推奨
        
        found_file = None
        
        # nf_sailor ディレクトリ以下を走査して、ファイル名に ID が含まれるものを探す
        # ※ファイル数が多い場合は遅くなる可能性があるため、日付指定などで絞り込む設計も検討してください
        if os.path.exists(BASE_STORAGE_DIR):
            for root, dirs, files in os.walk(BASE_STORAGE_DIR):
                for file in files:
                    if file.endswith('.json') and target_id in file:
                        # ヒットしたらそのファイルを読み込む (ID重複時は最初に見つけたもの)
                        found_file = os.path.join(root, file)
                        break
                if found_file:
                    break
        
        if found_file:
            with open(found_file, 'r', encoding='utf-8') as f:
                data = json.load(f)
            return jsonify(data)
        else:
            return jsonify({"error": "File not found"}), 404

    except Exception as e:
        print(f"Load Error: {e}")
        return jsonify({"error": str(e)}), 500


if __name__ == '__main__':
    app.run(debug=False)