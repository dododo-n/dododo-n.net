import subprocess
import sys
import os
import time
import urllib.request
import re
from datetime import datetime

# --- 設定 ---
ARCHIVE_DIR = '../Archive'
RANKING_URL = 'https://www.navyfield.com/Community/Ranking/List.aspx'

# スクリプトがあるディレクトリを取得
base_dir = os.path.dirname(os.path.abspath(__file__))

def get_web_issue_date():
    """公式サイトから Issue Date を取得し YYYYMMDD の数値で返す"""
    print(f"NF Forumを確認中: {RANKING_URL}")
    try:
        req = urllib.request.Request(RANKING_URL, headers={'User-Agent': 'Mozilla/5.0'})
        with urllib.request.urlopen(req, timeout=10) as response:
            html = response.read().decode('utf-8')
        
        match = re.search(r"Issue Date\s*:\s*(\d{1,2})\.\s*(\d{1,2})\.\s*(\d{4})", html)
        if match:
            month, day, year = match.groups()
            date_str = f"{year}{month.zfill(2)}{day.zfill(2)}"
            return int(date_str)
        return None
    except Exception as e:
        print(f"日付取得エラー: {e}")
        return None

def get_latest_archive_date():
    """アーカイブフォルダ内の最新日付を数値で返す"""
    if not os.path.exists(ARCHIVE_DIR):
        return 0
    
    files = os.listdir(ARCHIVE_DIR)
    dates = []
    for f in files:
        match = re.search(r'(\d{8})', f)
        if match:
            dates.append(int(match.group(1)))
    
    return max(dates) if dates else 0

def run_script_with_retry(script_name):
    """
    中断コード(100)が返ってくる間、繰り返し同じスクリプトを実行する。
    """
    script_path = os.path.join(base_dir, script_name)
    if not os.path.exists(script_path):
        print(f"ファイルが見つかりません: {script_name}")
        return False

    while True:
        print(f"\n 実行開始: {script_name}")
        try:
            # sys.executable を使うことで /usr/local/bin/python3.13 が自動適用されます
            result = subprocess.run([sys.executable, script_path], check=False)
            
            # 中断（5分制限）による終了コード 100 の場合、再起動
            if result.returncode == 100:
                print(f"{script_name} が時間制限により一時中断されました。即時再開します。")
                time.sleep(1) 
                continue 
            
            # 正常終了
            elif result.returncode == 0:
                print(f"{script_name} が正常に完了しました。")
                return True
            
            # それ以外のエラー終了
            else:
                print(f" {script_name} が異常終了しました (Code: {result.returncode})")
                return False
                
        except Exception as e:
            print(f"実行エラー: {e}")
            return False

def main():

    # 1. 日付チェック
    web_date = get_web_issue_date()
    if web_date is None:
        print("日付の取得に失敗したため終了します。")
        sys.exit(1)

    latest_archive = get_latest_archive_date()
    print(f"NF Forumデータ: {web_date} / 取得済みデータ: {latest_archive}")

    if web_date > latest_archive:
        print("新しいデータを確認。開始します。")
    else:
        print("データは最新です。終了します。")
        sys.exit(0)

    start_time_total = time.time()

    # 2. 分割実行が必要なスクリプト（内部に5分制限/進捗保存があるもの）
    long_scripts = ["get_rank.py", "get_hof.py"]

    # 3. 通常のスクリプト（一回で完了するもの）
    normal_scripts = [
        "diff_data.py",
        "update_master.py",
        "creat_top100_all.py",
        "creat_top100_weekly.py",
        "all_record.py",
        "weekly_record.py"
    ]

    # --- 実行セクション ---
    
    # 長時間スクリプトの実行
    for script in long_scripts:
        if not run_script_with_retry(script):
            print(f"{script} の失敗により停止します。")
            sys.exit(1)

    # 通常スクリプトの実行
    for script in normal_scripts:
        script_path = os.path.join(base_dir, script)
        print(f"\n実行中: {script}")
        try:
            subprocess.run([sys.executable, script_path], check=True)
            print(f"{script} 完了")
        except subprocess.CalledProcessError:
            print(f"{script} でエラーが発生しました。停止します。")
            sys.exit(1)

    end_time_total = time.time()
    print(f"\n --- 総処理時間: {end_time_total - start_time_total:.2f}秒 --- ")

if __name__ == "__main__":
    main()