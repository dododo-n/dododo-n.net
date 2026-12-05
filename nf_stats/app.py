from flask import Flask, render_template, request, jsonify, session, redirect, url_for
import os
from secrets import token_hex
import glob
from datetime import datetime
import csv 
import sys
import math
from dotenv import load_dotenv

load_dotenv()

# --- 設定 ---
CSV_ENCODING = 'utf-8-sig' 
ID_MASTER_FILE = 'NF_ALL_ID_MASTER.csv' 
ID_MASTER_DATA = {} 

# --- 翻訳データ ---
TRANSLATIONS = {
    'en': {
        'title': 'NAVYFIELD Global Stats Top100',
        'select_stats': 'Select Stats',
        'issue_date': 'Issue Date',
        'search_id': 'Search ID',
        'search_placeholder': 'Search ID...',
        'search_btn': 'View',
        'err_search_empty': 'Please enter an Account Name.',
        'loading': 'Loading...',
        'footer_link': 'Dododo-n.net',
        # Nav
        'nav_global': 'Global (ALL) Stats',
        'nav_weekly': 'Weekly Stats',
        'nav_records': 'Stats Records',
        # Weekly
        'title_weekly': 'NF Weekly Stats',
        'h1_weekly': 'NAVYFIELD Weekly Stats Top100',
        # Records
        'title_records': 'NF Stats Record',
        'h1_records': 'NF Stats Record',
        'h2_all_time': 'All IDs Avg & Top Record',
        'h2_weekly_record': 'Weekly Record',
        'label_select_date': 'Select Date',
        'th_category': 'Category',
        'th_average': 'All ID Average',
        'th_champion': 'Champion',
        'th_weekly_champion': 'Weekly Champion',
        'th_score': 'Score',
        'th_battles': 'Battles',
        # ID Detail
        'title_id_detail': 'ID',
        'h1_id_detail': 'ID',
        'h2_global_stats': 'Global Stats (All Time)',
        'h2_weekly_stats': 'Weekly Stats',
        'th_value': 'Value',
        'th_battles_avg': 'Battles Average',
        'msg_no_weekly_id': 'Not found this ID in weekly data',
        'msg_no_weekly_data': 'Not found weekly data',
        # Error
        'title_error': 'Error',
        'h1_error': 'Error',
        'label_target': 'Target',
        'link_back': '← Back',
        # Columns / Data
        'Rank': 'Rank',
        'Account': 'Account',
        'Fleet': 'Fleet',
        'Battles': 'Battles',
        'Win': 'Win',
        'Win Rate': 'Win Rate',
        'Tonnage Sunk': 'Tonnage Sunk',
        'Avg Tonnage Sunk': 'Avg Ton Sunk',
        'Last Connected': 'Last Connected',
        'Sunk': 'Sunk',
        'Avg': 'Avg ',
        'Ranking': 'Ranking',
        # Ship Types (English keeps abbreviations)
        'BB': 'BB',
        'CV': 'CV',
        'CA': 'CA',
        'CL': 'CL',
        'DD': 'DD',
        'FF': 'FF',
        'SS': 'SS',
    },
    'ja': {
        'title': 'NAVYFIELD 総合戦績 Top100',
        'select_stats': 'ランキング項目を選択',
        'issue_date': '更新日',
        'search_id': 'ID検索',
        'search_placeholder': 'IDを入力...',
        'search_btn': '表示',
        'err_search_empty': 'アカウント名を入力してください。',
        'loading': '読み込み中...',
        'footer_link': 'Dododo-n.net',
        # Nav
        'nav_global': '総合戦績(全期間)',
        'nav_weekly': '週間戦績',
        'nav_records': '戦績記録',
        # Weekly
        'title_weekly': 'NF 週間戦績',
        'h1_weekly': 'NAVYFIELD 週間戦績 Top100',
        # Records
        'title_records': 'NF 戦績記録',
        'h1_records': 'NAVYFIELD 戦績記録',
        'h2_all_time': '全期間 平均値＆1位記録',
        'h2_weekly_record': '週間記録',
        'label_select_date': '日付を選択',
        'th_category': '項目',
        'th_average': '全ID平均値',
        'th_champion': '1位ID',
        'th_weekly_champion': '週間1位',
        'th_score': '数値',
        'th_battles': '戦闘数',
        # ID Detail
        'title_id_detail': 'ID詳細',
        'h1_id_detail': 'ID',
        'h2_global_stats': '総合戦績(全期間)',
        'h2_weekly_stats': '週間戦績',
        'th_value': '数値',
        'th_battles_avg': '1戦あたりの数値',
        'msg_no_weekly_id': 'このIDの週間データは見つかりませんでした',
        'msg_no_weekly_data': '週間データが見つかりません',
        # Error
        'title_error': 'エラー',
        'h1_error': 'エラー',
        'label_target': '検索対象',
        'link_back': '← 戻る',
        # Columns
        'Total Battles': '総戦闘数',
        'Rank': '順位',
        'Account': 'ID名',
        'Fleet': '艦隊',
        'Battles': '戦闘数',
        'Win': '勝利数',
        'Win Rate': '勝率',
        'Tonnage Sunk': '撃沈排水量',
        'Avg Tonnage Sunk': '(1戦平均)撃沈排水量',
        'Avg # of Battleships(BB) Sunk': '(1戦平均)戦艦撃沈数',
        'Avg # of Carriers(CV) Sunk': '(1戦平均)空母撃沈数',
        'Avg # of Heavy Cruisers(CA) Sunk': '(1戦平均)重巡撃沈数',
        'Avg # of Light Cruisers(CL) Sunk': '(1戦平均)軽巡撃沈数',
        'Avg # of Destroyers(DD) Sunk': '(1戦平均)駆逐撃沈数',
        'Avg # of Frigates(FF) Sunk': '(1戦平均)フリゲート撃沈数',
        'Avg # of Submarines(SS) Sunk': '(1戦平均)潜水艦撃沈数',
        'Total Wins': '総勝利数',
        'Total Tonnage Sunk': '(合計)撃沈排水量',
        'Total # of Battleships(BB) Sunk': '(合計)戦艦撃沈数',
        'Total # of Carriers(CV) Sunk': '(合計)空母撃沈数',
        'Total # of Heavy Cruisers(CA) Sunk': '(合計)重巡撃沈数',
        'Total # of Light Cruisers(CL) Sunk': '(合計)軽巡撃沈数',
        'Total # of Destroyers(DD) Sunk': '(合計)駆逐撃沈数',
        'Total # of Frigates(FF) Sunk': '(合計)フリゲート撃沈数',
        'Total # of Submarines(SS) Sunk': '(合計)潜水艦撃沈数',
        'Last Connected': '最終接続日',
        'Sunk': '撃沈数',
        'Avg': '(1戦平均)',
        'Ranking': 'ランキング',
        'Total Battles': '総戦闘数',
        'Total Tonnage Sunk': '(合計)撃沈排水量',
        'Total BB Sunk': '(合計)戦艦撃沈数',
        'Total CV Sunk': '(合計)空母撃沈数',
        'Total CA Sunk': '(合計)重巡撃沈数',
        'Total CL Sunk': '(合計)軽巡撃沈数',
        'Total DD Sunk': '(合計)駆逐撃沈数',
        'Total FF Sunk': '(合計)フリゲート撃沈数',
        'Total SS Sunk': '(合計)潜水艦撃沈数',
        'Avg BB Sunk': '(1戦平均)戦艦撃沈数',
        'Avg CV Sunk': '(1戦平均)空母撃沈数',
        'Avg CA Sunk': '(1戦平均)重巡撃沈数',
        'Avg CL Sunk': '(1戦平均)軽巡撃沈数',
        'Avg DD Sunk': '(1戦平均)駆逐撃沈数',
        'Avg FF Sunk': '(1戦平均)フリゲート撃沈数',
        'Avg SS Sunk': '(1戦平均)潜水艦撃沈数',
        # Ship Types (Japanese)
        'BB': '戦艦',
        'CV': '空母',
        'CA': '重巡',
        'CL': '軽巡',
        'DD': '駆逐',
        'FF': 'フリゲート',
        'SS': '潜水艦',
    },
    'zh': {
        'title': '艦隊使命 大海戰2 全球统计查看器 前100名',
        'select_stats': '选择统计项目',
        'issue_date': '更新日期',
        'search_id': '搜索ID',
        'search_placeholder': '输入ID...',
        'search_btn': '查看',
        'err_search_empty': '请输入账户名称。',
        'loading': '加载中...',
        'footer_link': 'Dododo-n.net',
        # Nav
        'nav_global': '全球战绩 (总战绩)',
        'nav_weekly': '每周战绩',
        'nav_records': '战绩记录',
        # Weekly
        'title_weekly': '艦隊使命 每周战绩',
        'h1_weekly': '艦隊使命 大海戰2 每周战绩 前100名',
        # Records
        'title_records': '艦隊使命 战绩记录',
        'h1_records': '艦隊使命 战绩记录',
        'h2_all_time': '全期间 平均 & 最高记录',
        'h2_weekly_record': '每周记录',
        'label_select_date': '选择日期',
        'th_category': '项目',
        'th_average': '全ID平均',
        'th_champion': '最高记录保持者',
        'th_weekly_champion': '本周最佳',
        'th_score': '分数',
        'th_battles': '参战总场次',
        # ID Detail
        'title_id_detail': 'ID详情',
        'h1_id_detail': 'ID',
        'h2_global_stats': '全球战绩 (总战绩)',
        'h2_weekly_stats': '每周战绩',
        'th_value': '分数',
        'th_battles_avg': '每次平均分数',
        'msg_no_weekly_id': '未找到该ID的每周数据',
        'msg_no_weekly_data': '未找到每周数据',
        # Error
        'title_error': '错误',
        'h1_error': '错误',
        'label_target': '目标',
        'link_back': '← 返回',
        # Columns
        'Rank': '排名',
        'Account': '账号',
        'Fleet': '所属舰队',
        'Battles': '参战总场次',
        'Win': '胜利数',
        'Win Rate': '胜率',
        'Tonnage Sunk': '击沉吨位',
        'Avg Tonnage Sunk': '(每次平均)击沉吨位',
        'Avg # of Battleships(BB) Sunk': '(每次平均)战列击沉数',
        'Avg # of Carriers(CV) Sunk': '(每次平均)航空母击沉数',
        'Avg # of Heavy Cruisers(CA) Sunk': '(每次平均)重巡洋击沉数',
        'Avg # of Light Cruisers(CL) Sunk': '(每次平均)轻巡洋击沉数',
        'Avg # of Destroyers(DD) Sunk': '(每次平均)驱逐击沉数',
        'Avg # of Frigates(FF) Sunk': '(每次平均)护卫击沉数',
        'Avg # of Submarines(SS) Sunk': '(每次平均)潜水艇击沉数',
        'Total Wins': '总胜利数',
        'Total Tonnage Sunk': '(总计)击沉吨位',
        'Total # of Battleships(BB) Sunk': '(总计)战列击沉数',
        'Total # of Carriers(CV) Sunk': '(总计)航空母击沉数',
        'Total # of Heavy Cruisers(CA) Sunk': '(总计)重巡洋击沉数',
        'Total # of Light Cruisers(CL) Sunk': '(总计)轻巡洋击沉数',
        'Total # of Destroyers(DD) Sunk': '(总计)驱逐击沉数',
        'Total # of Frigates(FF) Sunk': '(总计)护卫击沉数',
        'Total # of Submarines(SS) Sunk': '(总计)潜水艇击沉数',
        'Last Connected': '最后登舰时间',
        'Avg': '(每次平均)',
        'Sunk': '击沉数',
        'Ranking': '排名',
        'Total Battles': '总参战总场次',
        'Total Tonnage Sunk': '(总计)击沉吨位',
        'Total BB Sunk': '(总计)战列击沉数',
        'Total CV Sunk': '(总计)航空母击沉数',
        'Total CA Sunk': '(总计)重巡洋击沉数',
        'Total CL Sunk': '(总计)轻巡洋击沉数',
        'Total DD Sunk': '(总计)驱逐击沉数',
        'Total FF Sunk': '(总计)护卫击沉数',
        'Total SS Sunk': '(总计)潜水艇击沉数',
        'Avg BB Sunk': '(每次平均)战列击沉数',
        'Avg CV Sunk': '(每次平均)航空母击沉数',
        'Avg CA Sunk': '(每次平均)重巡洋击沉数',
        'Avg CL Sunk': '(每次平均)轻巡洋击沉数',
        'Avg DD Sunk': '(每次平均)驱逐击沉数',
        'Avg FF Sunk': '(每次平均)护卫击沉数',
        'Avg SS Sunk': '(每次平均)潜水艇击沉数',
        'BB': '战列',
        'CV': '航空母',
        'CA': '重巡洋',
        'CL': '轻巡洋',
        'DD': '驱逐',
        'FF': '护卫',
        'SS': '潜水艇',
    }
}

# 撃沈数に関するカラムのリスト
TONNAGE_SUNK_COL = 'Tonnage Sunk'
SUNK_COLUMNS_BASE = [
    '# of Frigates(FF) Sunk', 
    '# of Destroyers(DD) Sunk', 
    '# of Light Cruisers(CL) Sunk', 
    '# of Heavy Cruisers(CA) Sunk', 
    '# of Carriers(CV) Sunk', 
    '# of Battleships(BB) Sunk', 
    '# of Submarines(SS) Sunk'
]
SUNK_RANKING_ORDER = [
    '# of Battleships(BB) Sunk',
    '# of Carriers(CV) Sunk',
    '# of Heavy Cruisers(CA) Sunk',
    '# of Light Cruisers(CL) Sunk',
    '# of Destroyers(DD) Sunk',
    '# of Frigates(FF) Sunk',
    '# of Submarines(SS) Sunk'
]

# --- ランキング対象の定義とファイル名の紐づけ ---
RANKING_COLUMNS_MAP = {}
# オプションリスト生成のためのベース情報のみを保持し、表示名はリクエスト時に生成する
RANKING_BASE_INFO = [] 

BASE_RANKINGS = [
    ('Battles', 'Battles Ranking', 'Battles.csv'),
    (TONNAGE_SUNK_COL, 'Tonnage Sunk Ranking', 'Tonnage Sunk.csv'), 
]
for col, display_name_en, file_name in BASE_RANKINGS:
    RANKING_COLUMNS_MAP[col] = {'file': file_name}
    RANKING_BASE_INFO.append({'col': col, 'type': 'base', 'en_suffix': ' Ranking'})

for col in SUNK_RANKING_ORDER:
    ship_type = col.split('(')[1].split(')')[0]
    simple_file_name = ship_type + ' Sunk.csv' 
    RANKING_COLUMNS_MAP[col] = {'file': simple_file_name}
    RANKING_BASE_INFO.append({'col': col, 'type': 'sunk', 'ship': ship_type})

RANKING_COLUMNS_MAP['Win Rate'] = {'file': 'Win Rate.csv'}
RANKING_BASE_INFO.append({'col': 'Win Rate', 'type': 'win_rate'})

RANKING_COLUMNS_MAP[f'Avg {TONNAGE_SUNK_COL}'] = {'file': 'Avg Tonnage Sunk.csv'}
RANKING_BASE_INFO.append({'col': f'Avg {TONNAGE_SUNK_COL}', 'type': 'avg_ton'})

for col in SUNK_RANKING_ORDER:
    avg_col = f'Avg {col}'
    ship_type = col.split('(')[1].split(')')[0]
    simple_file_name = 'Avg ' + ship_type + ' Sunk.csv' 
    RANKING_COLUMNS_MAP[avg_col] = {'file': simple_file_name}
    RANKING_BASE_INFO.append({'col': avg_col, 'type': 'avg_sunk', 'ship': ship_type})


# --- ヘルパー関数 ---

def get_locale():
    if 'lang' in request.args:
        session['lang'] = request.args.get('lang')
    return session.get('lang', 'en')

def t(key):
    lang = get_locale()
    dct = TRANSLATIONS.get(lang, TRANSLATIONS['en'])
    return dct.get(key, key)

def get_translated_options():
    """現在の言語に合わせてランキングオプションのリストを生成する"""
    options = []
    word_ranking = t('Ranking')
    word_sunk = t('Sunk')
    word_avg = t('Avg')
    
    for info in RANKING_BASE_INFO:
        col = info['col']
        display_name = col
        
        if info['type'] == 'base':
            base_word = t(col)
            display_name = f"{base_word}{word_ranking}"
            
        elif info['type'] == 'sunk':
            # ★変更点: info['ship'] (BB, CV等) を翻訳する
            ship_translated = t(info['ship']) 
            display_name = f"{ship_translated} {word_sunk}{word_ranking}"
            
        elif info['type'] == 'win_rate':
            display_name = f"{t('Win Rate')}{word_ranking}"
            
        elif info['type'] == 'avg_ton':
            display_name = f"{t('Avg Tonnage Sunk')}{word_ranking}"
            
        elif info['type'] == 'avg_sunk':
            # ★変更点: info['ship'] を翻訳する
            ship_translated = t(info['ship'])
            display_name = f"{word_avg}{ship_translated} {word_sunk}{word_ranking}"
            
        options.append((col, display_name))
        
    return options

def get_translated_header(key):
    """CSVのカラムキーを表示用の翻訳済みヘッダー名に変換する"""
    lang = get_locale()
    word_Total = t('Total')
    word_sunk = t('Sunk')
    word_avg = t('Avg')

    # 基本的なマッピング
    if key in TRANSLATIONS['en'] or key in ['Battles', 'Win', 'Fleet']:
        return t(key)
    
    # 撃沈数 (# of XX Sunk) -> "BB 撃沈数"
    if key.startswith('# of') and 'Sunk' in key:
        try:
            # key="# of Battleships(BB) Sunk" -> ship="BB"
            ship = key.split('(')[1].split(')')[0]
            # ★変更点: ship("BB")を翻訳してから結合
            return f"{t(ship)} {word_sunk}"
        except:
            return key
        
    # 平均撃沈数 (Avg # of XX Sunk) -> "平均 BB 撃沈数"
    if key.startswith('Avg # of'):
        try:
            ship = key.split('(')[1].split(')')[0]
            # ★変更点: ship("BB")を翻訳してから結合
            return f"{word_avg} {t(ship)} {word_sunk}"
        except:
            return key
        
    # 平均トン数
    if key == 'Avg Tonnage Sunk':
        return t('Avg Tonnage Sunk')

    if key == 'Total Battles':
        return t('Total Battles')

    if key == 'Total Tonnage Sunk':
        return t('Total Tonnage Sunk')


    if key == 'Total BB Sunk':
        return t('Total BB Sunk')

    if key == 'Total CV Sunk':
        return t('Total CV Sunk')

    if key == 'Total CA Sunk':
        return t('Total CA Sunk')

    if key == 'Total CL Sunk':
        return t('Total CL Sunk')

    if key == 'Total DD Sunk':
        return t('Total DD Sunk')

    if key == 'Total FF Sunk':
        return t('Total FF Sunk')

    if key == 'Total SS Sunk':
        return t('Total SS Sunk')


    if key == 'Avg BB Sunk':
        return t('Avg BB Sunk')

    if key == 'Avg CV Sunk':
        return t('Avg CV Sunk')

    if key == 'Avg CA Sunk':
        return t('Avg CA Sunk')

    if key == 'Avg CL Sunk':
        return t('Avg CL Sunk')

    if key == 'Avg DD Sunk':
        return t('Avg DD Sunk')

    if key == 'Avg FF Sunk':
        return t('Avg FF Sunk')

    if key == 'Avg SS Sunk':
        return t('Avg SS Sunk')


    return key.replace('_', ' ')

def load_and_filter_csv(file_path, target_columns):
    """指定されたCSVファイルから必要な列のデータだけを抽出する"""
    data_rows = []
    try:
        with open(file_path, mode='r', encoding=CSV_ENCODING, newline="") as f:
            reader = csv.reader(f)
            try:
                header = next(reader)
            except StopIteration:
                return [], []
            
            column_indices = [header.index(col) for col in target_columns if col in header]
            final_header = [header[i] for i in column_indices]
            
            for row in reader:
                if len(row) >= max(column_indices) + 1 if column_indices else 0:
                    filtered_row = [row[i] if row[i] != '' else '' for i in column_indices]
                    data_rows.append(filtered_row)
            return final_header, data_rows
    except FileNotFoundError:
        raise FileNotFoundError(f"ファイルが見つかりません: {file_path}")
    except Exception as e:
        raise Exception(f"CSV読み込み中にエラーが発生しました: {e}")

def load_id_master():
    """IDマスターファイル（NF_ALL_ID_MASTER.csv）を読み込み"""
    global ID_MASTER_DATA
    script_dir = os.path.dirname(os.path.abspath(__file__)) 
    possible_paths = [os.path.join(script_dir, ID_MASTER_FILE), ID_MASTER_FILE]
    
    loaded = False
    ID_MASTER_DATA = {}
    
    for file_path in possible_paths:
        if os.path.exists(file_path):
            try:
                with open(file_path, mode='r', encoding=CSV_ENCODING, newline="") as f:
                    reader = csv.DictReader(f)
                    temp_data = {}
                    if 'Account' not in reader.fieldnames: continue 
                    for row in reader:
                        if row.get('Account'): temp_data[row['Account']] = row
                    if temp_data:
                        ID_MASTER_DATA = temp_data
                        loaded = True
                        break 
            except Exception: continue 
    if not loaded:
        print(f"警告: IDマスターファイル '{ID_MASTER_FILE}' のロードに失敗しました。")

def get_latest_ranking_dir():
    date_dir_paths = [d for d in glob.glob(os.path.join('ALL', '*')) 
                      if os.path.isdir(d) and os.path.basename(d).isdigit() and len(os.path.basename(d)) == 8]
    if not date_dir_paths: return None
    date_dir_paths.sort(reverse=True)
    return os.path.basename(date_dir_paths[0])

def get_latest_weekly_ranking_dir():
    date_dir_paths = [d for d in glob.glob(os.path.join('Weekly', '*')) 
                      if os.path.isdir(d) and os.path.basename(d).isdigit() and len(os.path.basename(d)) == 8]
    if not date_dir_paths: return None
    date_dir_paths.sort(reverse=True)
    return os.path.basename(date_dir_paths[0])

def get_latest_diff_file_path():
    diff_files = glob.glob('NF_diff_*.csv') 
    if not diff_files: return None, None
    diff_files.sort(reverse=True)
    latest_file = diff_files[0]
    try:
        parts = os.path.basename(latest_file).split('_')
        datetime_part = parts[2] + '_' + parts[3].split('.')[0]
    except IndexError: return None, None
    return latest_file, datetime_part

# ID詳細表示用のロジック
# 表示順序の定義などは内部キー(英語)に依存するため変更不要です。
CALC_KEYS_MAP = {
    'Win': 'Win / Battles',
    'Tonnage Sunk': 'Ton Sunk / Battles',
    '# of Battleships(BB) Sunk': 'BB Sunk / Battles',
    '# of Carriers(CV) Sunk': 'CV Sunk / Battles',
    '# of Heavy Cruisers(CA) Sunk': 'CA Sunk / Battles',
    '# of Light Cruisers(CL) Sunk': 'CL Sunk / Battles',
    '# of Destroyers(DD) Sunk': 'DD Sunk / Battles',
    '# of Frigates(FF) Sunk': 'FF Sunk / Battles',
    '# of Submarines(SS) Sunk': 'SS Sunk / Battles',
}
FIXED_DISPLAY_ORDER = [
    'Fleet', 'Battles', 'Win', 'Tonnage Sunk',
    '# of Battleships(BB) Sunk', '# of Carriers(CV) Sunk', '# of Heavy Cruisers(CA) Sunk',
    '# of Light Cruisers(CL) Sunk', '# of Destroyers(DD) Sunk', '# of Frigates(FF) Sunk', '# of Submarines(SS) Sunk',
    'Last Connected'
]
WEEKLY_DISPLAY_ORDER = [
    'Battles', 'Win', 'Tonnage Sunk',
    '# of Battleships(BB) Sunk', '# of Carriers(CV) Sunk', '# of Heavy Cruisers(CA) Sunk',
    '# of Light Cruisers(CL) Sunk', '# of Destroyers(DD) Sunk', '# of Frigates(FF) Sunk', '# of Submarines(SS) Sunk'
]

def format_key_for_display_3col(key):
    # ID詳細画面の行ラベルを翻訳
    return get_translated_header(key)

def format_large_number(value):
    try:
        num = float(value)
        if num >= 1000: return f'{int(num):,}'
        else: return value 
    except: return value

def format_avg_value(value, is_win_rate=False):
    if is_win_rate: return f'{value * 100:.2f}%'
    else: return f'{value:.3f}'

def get_weekly_stats_for_account(account_name):

    weekly_diff_file, datetime_part = get_latest_diff_file_path()
    if not weekly_diff_file: return None, None
    try:
        with open(weekly_diff_file, mode='r', encoding=CSV_ENCODING, newline="") as f:
            reader = csv.DictReader(f)
            for row in reader:
                if row.get('Account') == account_name: return row, datetime_part
    except Exception: return None, datetime_part
    return None, datetime_part

def get_all_time_record():
    path = './Record/ALL/NF_all_record.csv'
    if os.path.exists(path):
        try:
            with open(path, mode='r', encoding='utf-8-sig') as f:
                return list(csv.DictReader(f))
        except Exception: pass
    return None

def get_weekly_records():
    record_base_dir = './Record'
    weekly_data = []
    record_files = glob.glob(os.path.join(record_base_dir, '[0-9]*', 'NF_record_*.csv'))
    record_files.sort(reverse=True)
    for file_path in record_files:
        date_folder = os.path.basename(os.path.dirname(file_path))
        try:
            with open(file_path, mode='r', encoding='utf-8-sig') as f:
                weekly_data.append({'date': date_folder, 'rows': list(csv.DictReader(f))})
        except Exception: pass
    return weekly_data


# --- Flask アプリケーション ---

app = Flask(__name__)
app.secret_key = os.getenv('FLASK_SECRET_KEY') or token_hex(32)

# テンプレートで t(), get_translated_header() を使えるようにする
@app.context_processor
def inject_translator():
    return dict(t=t, t_header=get_translated_header, current_lang=get_locale())

with app.app_context():
    load_id_master()

# --- ルーティング ---

@app.route('/')
def index():
    latest_dir = get_latest_ranking_dir()
    if latest_dir is None: return "<h1>Error: No data found.</h1>", 500
    id_master_loaded = len(ID_MASTER_DATA) > 0
    ranking_options = get_translated_options()
    return render_template('ranking_viewer.html', 
                           ranking_options=ranking_options,
                           latest_date=latest_dir,
                           id_master_loaded=id_master_loaded)

@app.route('/weekly_stats')
def weekly_stats():
    latest_dir = get_latest_weekly_ranking_dir()
    if latest_dir is None: return "<h1>Error: No weekly data found.</h1>", 500
    id_master_loaded = len(ID_MASTER_DATA) > 0
    ranking_options = get_translated_options()
    return render_template('weekly_stats.html', 
                           ranking_options=ranking_options,
                           latest_date=latest_dir,
                           id_master_loaded=id_master_loaded)

@app.route('/get_ranking', methods=['POST'])
def get_ranking():
    return get_common_ranking('ALL')

@app.route('/get_weekly_ranking', methods=['POST'])
def get_weekly_ranking():
    return get_common_ranking('Weekly')

def get_common_ranking(base_folder):
    # 前回のコード + display_headersの翻訳
    if base_folder == 'ALL': latest_dir = get_latest_ranking_dir()
    elif base_folder == 'Weekly': latest_dir = get_latest_weekly_ranking_dir()
    else: return jsonify({'error': 'Invalid base folder'}), 500
    if latest_dir is None: return jsonify({'error': f'{base_folder} data not found'}), 500
    data = request.get_json()
    sort_column = data.get('column')
    
    if sort_column not in RANKING_COLUMNS_MAP:
        return jsonify({'error': f'Invalid column: {sort_column}'}), 400

    file_info = RANKING_COLUMNS_MAP[sort_column]
    
    # タイトルの再生成
    display_name = ''
    temp_options = get_translated_options()
    for k, v in temp_options:
        if k == sort_column:
            display_name = v
            break
            
    ranking_file_path = os.path.join(base_folder, latest_dir, file_info['file'])
    if not os.path.exists(ranking_file_path):
        return jsonify({'error': f'File not found'}), 404

    try:
        data_keys_to_fetch = ['Rank', 'Account', 'Fleet', 'Battles', 'Win', 'Win Rate', TONNAGE_SUNK_COL, f'Avg {TONNAGE_SUNK_COL}']
        sunk_cols_and_avg = []
        for col in SUNK_COLUMNS_BASE:
            sunk_cols_and_avg.append(col)
            sunk_cols_and_avg.append(f'Avg {col}')
        data_keys_to_fetch.extend(sunk_cols_and_avg)
        data_keys_to_fetch.append('Last Connected')
        if sort_column not in data_keys_to_fetch: data_keys_to_fetch.append(sort_column)

        final_data_keys, rows = load_and_filter_csv(ranking_file_path, data_keys_to_fetch)
        
        base_display_order = ['Rank', 'Account', 'Fleet', 'Battles', 'Win', 'Win Rate',
                              TONNAGE_SUNK_COL, f'Avg {TONNAGE_SUNK_COL}', *sunk_cols_and_avg, 'Last Connected']
        
        final_display_order = base_display_order
        b_idx = base_display_order.index('Battles')
        if sort_column == 'Win Rate':
            cols_to_swap = ['Battles', 'Win', 'Win Rate']
            temp = [c for c in base_display_order if c not in cols_to_swap]
            final_display_order = temp[:b_idx] + ['Win Rate', 'Win', 'Battles'] + temp[b_idx:]
        elif sort_column == f'Avg {TONNAGE_SUNK_COL}':
            cols_to_swap = ['Battles', TONNAGE_SUNK_COL, f'Avg {TONNAGE_SUNK_COL}']
            temp = [c for c in base_display_order if c not in cols_to_swap]
            final_display_order = temp[:b_idx] + [f'Avg {TONNAGE_SUNK_COL}', TONNAGE_SUNK_COL, 'Battles'] + temp[b_idx:]
        elif sort_column.startswith('Avg '):
            col = sort_column.replace('Avg ', '', 1)
            avg_col = sort_column
            cols_to_swap = ['Battles', col, avg_col]
            temp = [c for c in base_display_order if c not in cols_to_swap]
            final_display_order = temp[:b_idx] + [avg_col, col, 'Battles'] + temp[b_idx:]
        
        display_keys = [key for key in final_display_order if key in final_data_keys]
        key_index_map = {key: i for i, key in enumerate(final_data_keys)}
        final_rows = [[row[key_index_map[key]] for key in display_keys] for row in rows]
        
        # ヘッダー翻訳
        display_headers = [get_translated_header(key) for key in display_keys]

        return jsonify({
            'title': display_name,
            'sort_column': sort_column,
            'data_keys': display_keys,
            'display_headers': display_headers, 
            'data_rows': final_rows     
        })
    except Exception as e: return jsonify({'error': str(e)}), 500

@app.route('/search_ids', methods=['GET'])
def search_ids():
    query = request.args.get('q', '').strip()
    if not query or not ID_MASTER_DATA: return jsonify([])
    results = []
    lower_query = query.lower()
    for account_name in ID_MASTER_DATA.keys():
        if lower_query in account_name.lower():
            results.append(account_name)
            if len(results) >= 50: break
    return jsonify(results)

@app.route('/id_detail/<account_name>')
def id_detail(account_name):
    account_name = account_name.strip()
    if not ID_MASTER_DATA:
        return render_template('id_detail_error.html', error_message='ID Master not loaded.', account_name=account_name), 500
    if not account_name:
        return render_template('id_detail_error.html', error_message=t('err_search_empty'), account_name='N/A'), 400

    result = ID_MASTER_DATA.get(account_name)
    detail_table_data = []

    if result:
        # Global Stats
        try: battles = float(result.get('Battles', '0'))
        except: battles = 0.0
        for key in FIXED_DISPLAY_ORDER:
            if key not in result:
                detail_table_data.append((format_key_for_display_3col(key), 'N/A', ''))
                continue
            value = result.get(key, '')
            display_value = format_large_number(value)
            avg_display = ''
            if key in CALC_KEYS_MAP:
                is_win_rate = (key == 'Win')
                is_ton_sunk_avg = (key == 'Tonnage Sunk')
                try: val_f = float(value)
                except: val_f = 0.0
                avg_val = 0.0
                if battles > 0 and val_f: avg_val = val_f / battles
                if is_ton_sunk_avg: avg_display = f'{int(round(avg_val)):,}'
                else: avg_display = format_avg_value(avg_val, is_win_rate)
            detail_table_data.append((format_key_for_display_3col(key), display_value, avg_display))
        
        # Weekly Stats
        weekly_result, latest_diff_datetime = get_weekly_stats_for_account(account_name)
        weekly_table_data = []
        weekly_battles_diff = 0.0
        try: weekly_battles_diff = float(weekly_result.get('Battles', '0')) if weekly_result else 0.0
        except: weekly_battles_diff = 0.0

        if weekly_result:
            for key in WEEKLY_DISPLAY_ORDER:
                diff_val_raw = weekly_result.get(key, '')
                diff_val_float = 0.0
                try: diff_val_float = float(diff_val_raw)
                except: pass
                diff_val_disp = f'{int(round(diff_val_float)):,}' if diff_val_raw else diff_val_raw
                
                diff_avg_disp = ''
                if key in CALC_KEYS_MAP:
                    is_win_rate = (key == 'Win')
                    is_ton_sunk_avg = (key == 'Tonnage Sunk')
                    w_avg = 0.0
                    if weekly_battles_diff > 0 and diff_val_float: w_avg = diff_val_float / weekly_battles_diff
                    if is_ton_sunk_avg: diff_avg_disp = f'{int(round(w_avg)):,}'
                    else: diff_avg_disp = format_avg_value(w_avg, is_win_rate)
                weekly_table_data.append((format_key_for_display_3col(key), diff_val_disp, diff_avg_disp))

        return render_template('id_detail.html',
            account_name=account_name,
            detail_table_data=detail_table_data, 
            weekly_table_data=weekly_table_data, 
            latest_weekly_date=latest_diff_datetime)
    else:
        return render_template('id_detail_error.html', error_message=f'Account Name "{account_name}" is not found', account_name=account_name), 404

@app.route('/history_records')
def history_records():
    all_time_best = get_all_time_record()
    weekly_records = get_weekly_records()
    return render_template('history_records.html', all_time_best=all_time_best, weekly_records=weekly_records)

if __name__ == '__main__':
    app.run(debug=False)