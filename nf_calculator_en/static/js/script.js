// static/js/script.js
let CREW_OPTIONS = {}; 
const ABILITY_KEYS = ['pot', 'acc', 'rel', 'tor', 'aa', 'rep', 'res', 'eng', 'air', 'fig', 'bom'];

// Seamanの固定タブ数
const SEAMAN_FIXED_COUNT = 4;
// Seamanの計算用データキャッシュ (TabID -> 能力値オブジェクト)
const SEAMAN_CALC_CACHE = {};
// Seamanの最終発揮値（除算後）を保存するキャッシュ
const SEAMAN_FINAL_CACHE = {}; 
// SailorタブごとのAPIから返された「素の」パフォーマンスデータと詳細テキストを保存
const SAILOR_RAW_CACHE = {};

// タブIDごとの固定除算値を定義
const SEAMAN_DIVISORS = {
    1: 23,
    2: 35,
    3: 41,
    4: 46
};

// 既存の能力値プリセット定義
const PRESETS = {
    'Santa': { base: 19 },
    'NF X': { base: 18 },
    'A-HERO': { base: 16 },
    'HERO': { base: 14 },
    'ALL10': { base: 10 },
    'ALL9': { base: 9 },
    'Neutral': { base: 12, specific: { pot: 15 } },
    'SE-Pot': { base: 10, specific: { pot: 18 } },
    'SE-Acc': { base: 10, specific: { acc: 15, rel: 12 } },
    'SE-Rel': { base: 10, specific: { acc: 12, rel: 15 } },
    'SE-Tor': { base: 10, specific: { tor: 15 } },
    'SE-Rep': { base: 10, specific: { rep: 15 } },
    'SE-Res': { base: 10, specific: { res: 15 } },
    'SE-Eng': { base: 10, specific: { eng: 15 } },
    'SE-Fig': { base: 10, specific: { fig: 15 } },
    'SE-Bom': { base: 10, specific: { bom: 15 } },
    'AE-Acc': { base: 10, specific: { acc: 17, rel: 14 } },
    'AE-Rel': { base: 10, specific: { acc: 14, rel: 17 } },
    'AE-Tor': { base: 10, specific: { tor: 17 } },
    'AE-Rep': { base: 10, specific: { rep: 17 } },
    'AE-Res': { base: 10, specific: { res: 17 } },
    'AE-Eng': { base: 10, specific: { eng: 17 } },
    'AE-Fig': { base: 10, specific: { fig: 17 } },
    'AE-Bom': { base: 10, specific: { bom: 17 } },
    'E-Pot': { base: 9, specific: { pot: 16 } },
    'E-Acc': { base: 9, specific: { acc: 13 } },
    'E-Rel': { base: 9, specific: { rel: 13 } },
    'E-Tor': { base: 9, specific: { tor: 13 } },
    'E-Rep': { base: 9, specific: { rep: 13 } },
    'E-Res': { base: 9, specific: { res: 13 } },
    'E-Eng': { base: 9, specific: { eng: 13 } },
    'E-Fig': { base: 9, specific: { fig: 13 } },
    'E-Bom': { base: 9, specific: { bom: 13 } },
};

const COMMON_CREW_ROUTES = {
    'BO：': { Route: ['Sailor', 'BO', 'NONE', 'NONE', 'NONE', 'NONE'], Overrides: {} },
    'RelGunner：': {
        Route: ['Sailor', 'Armament', 'RelGunner', 'RelHvyGun', 'RelHugeGun', 'NONE'],
        Overrides: {
            'USN': {}, 'RN': { 2: 'Gunner' }, 'IJN': { 2: 'Gunner', 3: 'HvyGun', 4: 'HugeGun', 5: 'ChfGun' },
            'KM': { 2: 'Gunner', 3: 'HvyGun', 4: 'HugeGun', 5: 'ChfGun' }, 'MN': { 2: 'Gunner', 3: 'HvyGun', 4: 'HugeGun', 5: 'ChfGun' },
            'SN': { 2: 'Gunner', 3: 'HvyGun', 4: 'HugeGun', 5: 'ChfGun' }, 'RM': { 2: 'Gunner', 3: 'HvyGun', 4: 'HugeGun', 5: 'ChfGun' },
            'CN': { 2: 'Gunner', 3: 'HvyGun', 4: 'HugeGun', 5: 'ChfGun' }
        }
    },
    'AccGunner：': {
        Route: ['Sailor', 'Armament', 'AccGunner', 'AccHvyGun', 'AccHugeGun', 'NONE'],
        Overrides: {
            'USN': {}, 'RN': { 2: 'Gunner' }, 'IJN': { 2: 'Gunner', 3: 'HvyGun', 4: 'HugeGun', 5: 'ChfGun' },
            'KM': { 2: 'Gunner', 3: 'HvyGun', 4: 'HugeGun', 5: 'ChfGun' }, 'MN': { 2: 'Gunner', 3: 'HvyGun', 4: 'HugeGun', 5: 'ChfGun' },
            'SN': { 2: 'Gunner', 3: 'HvyGun', 4: 'HugeGun', 5: 'ChfGun' }, 'RM': { 2: 'Gunner', 3: 'HvyGun', 4: 'HugeGun', 5: 'ChfGun' },
            'CN': { 2: 'Gunner', 3: 'HvyGun', 4: 'HugeGun', 5: 'ChfGun' }
        }
    },
    'AAW：': {
        Route: ['Sailor', 'Armament', '2ndAAGun', '1stAAGun', 'ChfAAGun', 'NONE'],
        Overrides: {
            'USN': {}, 'RN': { 4: 'NONE' }, 'IJN': { 2: 'AAGun', 3: 'NONE', 4: 'NONE' },
            'KM': { 2: 'AAGun', 3: 'RpdAAGun', 4: 'ChfRelAAGun' }, 'MN': { 2: 'NONE', 3: 'NONE', 4: 'NONE' },
            'SN': { 2: 'NONE', 3: 'NONE', 4: 'NONE' }, 'RM': { 2: 'NONE', 3: 'NONE', 4: 'NONE' }, 'CN': { 2: 'NONE', 3: 'NONE', 4: 'NONE' }
        }
    },
    'Torpedo：': {
        Route: ['Sailor', 'Armament', 'Torpedo', 'HvyTorpedo', 'NONE', 'NONE'],
        Overrides: {
            'USN': { 3: 'NONE' }, 'RN': {}, 'IJN': { 4: 'SpcTorpedo', 5: 'SpcTorpedoKai' },
            'KM': { 2: 'Gunner' }, 'MN': { 2: 'Gunner' }, 'SN': { 2: 'Gunner' }, 'RM': { 2: 'Gunner' }, 'CN': {}
        }
    },
    'Repair：': {
        Route: ['Sailor', 'Support', '2ndRepair', '1stRepair', 'ChfRepair', 'NONE'],
        Overrides: {
            'USN': { 4: 'NONE' }, 'RN': {}, 'IJN': { 4: 'NONE'}, 'KM': { 4: 'NONE'}, 'MN': { 4: 'NONE'}, 'SN': { 4: 'NONE'}, 'RM': {}, 'CN': {}
        }
    },
    'Engine：': {
        Route: ['Sailor', 'Support', '2ndEngine', '1stEngine', 'ChfEngine', 'NONE'],
        Overrides: {
            'USN': { 4: 'NONE'}, 'RN': { 4: 'NONE'}, 'IJN': { 4: 'NONE'}, 'KM': {}, 'MN': { 4: 'NONE'}, 'SN': {}, 'RM': { 4: 'NONE'}, 'CN': { 4: 'NONE'}
        }
    },
    'Sonar：': { Route: ['Sailor', 'Support', '2ndSonar', '1stSonar', 'ChfSonar', 'NONE'], Overrides: {} },
    'Planes：': { Route: ['Sailor', 'Support', '2ndPlanes', '1stPlanes', 'ChfPlanes', 'NONE'], Overrides: {} },
    'ReconP：': { Route: ['Sailor', 'Special', 'RookiePilot', 'ReconPilot', 'AceRecon', 'NONE'], Overrides: {} },
    'FighterP：': {
        Route: ['Sailor', 'Special', 'RookiePilot', 'FighterPilot', 'AceFighter', 'FighterSQLdr'],
        Overrides: { 'RN': { 5: 'NONE' }, 'IJN': { 5: 'NONE' }, 'MN': { 5: 'NONE' }, 'SN': { 5: 'NONE' }, 'RM': { 5: 'NONE' }, 'CN': { 5: 'NONE' } }
    },
    'DiveBomberP：': {
        Route: ['Sailor', 'Special', 'RookiePilot', 'DiveBomber', 'AceDB', 'DBSQLdr'],
        Overrides: { 'USN': { 3: 'TorpedoBomber',4: 'DiveBomber', 5: 'AceDB' }, 'RN': { 3: 'TorpedoBomber',4: 'DiveBomber', 5: 'NONE' }, 'RM': { 3: 'TorpedoBomber',4: 'DiveBomber', 5: 'AceDB' } }
    },
    'TorpedoBomberP：': {
        Route: ['Sailor', 'Special', 'RookiePilot', 'TorpedoBomber', 'AceTB', 'TBSQLdr'],
        Overrides: { 'USN': { 5: 'NONE' }, 'KM': { 5: 'NONE' }, 'MN': { 5: 'NONE' }, 'SN': { 5: 'NONE' }, 'CN': { 5: 'NONE' } }
    },
    'Seaman：': { Route: ['Sailor', '2ndSeaman', '1stSeaman', 'ChfSeaman', 'NONE', 'NONE'], Overrides: {} },
};


// タブカウンター (種別ごとに管理)
const tabCounters = {
    sailor: 0,
    seaman: 0
};

// Seamanの最大タブ数
const SEAMAN_TAB_LIMIT = 4;

window.onload = function() {
    const crewOptionsElement = document.getElementById('crew-data');
    if (crewOptionsElement) {
        try { CREW_OPTIONS = JSON.parse(crewOptionsElement.textContent); } 
        catch (e) { console.error(e); }
    }
    
    // 合計用セレクトボックスのイベント設定
    const summaryDeckSelect = document.getElementById('summary_seaman_crew');
    if (summaryDeckSelect) {
        summaryDeckSelect.addEventListener('change', updateSummaryDisplay);
    }

    // 初期タブ作成 (Sailor1つ)
    createNewTab('sailor');
    
    // Seamanは固定で4つ作成し、追加ボタンを隠す
    const seamanHeader = document.getElementById('header-seaman');
    const addBtn = seamanHeader.querySelector('.add-tab-button');
    if(addBtn) addBtn.style.display = 'none';

    for (let i = 0; i < SEAMAN_FIXED_COUNT; i++) {
        createNewTab('seaman');
    }
    
    // Seamanの削除ボタンを全て非表示にする
    const closeButtons = seamanHeader.querySelectorAll('.close-tab');
    closeButtons.forEach(btn => btn.style.display = 'none');
    
    // 最初のタブをアクティブにする
    switchTab('seaman', 1);
};

// ----------------------------------------------------
// タブ管理
// ----------------------------------------------------
function createNewTab(type) {
    if (type === 'seaman' && tabCounters.seaman >= SEAMAN_TAB_LIMIT) {
        return;
    }

    tabCounters[type]++;
    const tabId = tabCounters[type];
    const uniqueKey = `${type}_${tabId}`; 
    
    const headerContainer = document.getElementById(`header-${type}`);
    const contentContainer = document.getElementById(`container-${type}`);
    const addBtn = headerContainer.querySelector('.add-tab-button');

    // 1. タブボタン作成
    const newBtn = document.createElement('div');
    newBtn.className = 'tab-button active';
    const label = type === 'sailor' ? 'Sailor' : 'Seaman';
    // 初期テキストをセット
    newBtn.textContent = type === 'sailor' ? `${label}${tabId}` : `${label} ${tabId}`; 
    newBtn.dataset.type = type;
    newBtn.dataset.tabId = tabId;

    if (type === 'sailor') {
        newBtn.innerHTML = `
            <div class="tab-main-name"></div>
            <div class="tab-veteran-sub"></div>
        `;
    } else {
        // Seamanなどの場合は今まで通り
        newBtn.textContent = `${label} ${tabId}`;
    }
    
    // タブボタンのクリックイベント
    newBtn.onclick = (e) => {
        if (e.target.classList.contains('close-tab')) {
            e.stopPropagation();
            removeTab(type, tabId);
            return;
        }

        const isCurrentlyActive = newBtn.classList.contains('active');
        
        if (type === 'sailor') {
            // 除外状態（背景色）をトグルする。
            if (isCurrentlyActive) {
                toggleSummaryInclusion(type, tabId);
            } else {
                // アクティブでない場合は、単にタブを切り替えるだけ
                switchTab(type, tabId);
            }
        } else {
            // Seamanタブは今まで通り切り替えのみ
            switchTab(type, tabId);
        }
    };

    if (addBtn) {
        headerContainer.insertBefore(newBtn, addBtn);
    } else {
        headerContainer.appendChild(newBtn);
    }

    // 2. コンテンツ複製
    const template = document.getElementById('common-template');
    const clone = template.content.cloneNode(true);
    const contentDiv = clone.querySelector('.tab-content');
    
    contentDiv.id = `content_${uniqueKey}`;
    contentDiv.classList.add('active');
    contentDiv.dataset.type = type;

    // ID書き換え
    const elementsWithId = contentDiv.querySelectorAll('[id]');
    elementsWithId.forEach(el => {
        el.id = `${el.id}_${uniqueKey}`;
    });

    contentContainer.appendChild(contentDiv);

    // 3. イベント初期化 & 表示切替
    initializeTabEvents(type, tabId);
    switchTab(type, tabId);
    
    // Sailorタブ作成時に、inputの初期値を設定し、タブのラベルを更新
    if (type === 'sailor') {
        const uniqueKey = `${type}_${tabId}`;
        const nameInput = document.getElementById(`sailor_name_${uniqueKey}`);
        if (nameInput) nameInput.value = `Sailor${tabId}`;
        updateSailorTabLabel(type, tabId); // ラベルの初期設定
    }
}

async function duplicateActiveTab(type) {
    const activeTab = document.querySelector(`.tab-button[data-type="${type}"].active`);
    if (!activeTab) return;

    const sourceTabId = activeTab.dataset.tabId;
    const sourceData = getInputs(type, sourceTabId);

    // 1. 新しいタブを作成
    createNewTab(type);
    const newTabId = tabCounters[type];
    const newSuffix = `${type}_${newTabId}`;

    // 2. DOMの反映を待つ (少し長めに設定)
    await new Promise(resolve => setTimeout(resolve, 50));

    // 3. 数値情報の流し込み（イベントを発生させない）
    const fields = ['setting_level', 'rookie_crew', 'expert_crew', 'veteran_crew', 'officer_crew'];
    fields.forEach(f => {
        const el = document.getElementById(`${f}_${newSuffix}`);
        if (el) el.value = sourceData[f] || 0;
    });

    ABILITY_KEYS.forEach(key => {
        const el = document.getElementById(`${key}_initial_${newSuffix}`);
        if (el) el.value = sourceData[`${key}_initial`] || 0;
    });

    // 4. 転職ルートを「順番に」同期する
    // 一斉にdispatchEventせず、1つずつセットしていく
    for (let i = 1; i <= 6; i++) {
        const sourceSelect = document.getElementById(`crew_type_${i}_${type}_${sourceTabId}`);
        const targetSelect = document.getElementById(`crew_type_${i}_${newSuffix}`);
        const targetLv = document.getElementById(`reclass_lv_${i}_${newSuffix}`);

        if (sourceSelect && targetSelect) {
            // 選択肢のHTMLを完全にコピー
            targetSelect.innerHTML = sourceSelect.innerHTML;
            // 値をセット
            targetSelect.value = sourceData[`crew_type_${i}`];
        }
        if (targetLv) {
            targetLv.value = sourceData[`reclass_lv_${i}`];
        }
    }

    // 5. 【ここが最重要】
    // 通信やイベントに頼らず、手動で一度「全ての制約計算」を強制起動する
    if (typeof applyLevelConstraintsAndCalculate === 'function') {
        // 第3引数などに「強制再計算フラグ」があれば渡したいところですが、
        // 無ければそのまま呼び出し、その後に通信を明示的に行います。
        await applyLevelConstraintsAndCalculate(type, newTabId);
    }

    // 6. ラベル更新
    updateSailorTabLabel('sailor', newTabId);

    // 7. 最終的な同期をFlaskへ送る
    if (typeof sendDataToFlask === 'function') {
        sendDataToFlask(type, newTabId);
    }
}


function removeActiveTab(type) {
    const activeTab = document.querySelector(`.tab-button[data-type="${type}"].active`);
    if (!activeTab) return;

    const tabId = activeTab.dataset.tabId;
    const name = document.getElementById(`sailor_name_${type}_${tabId}`)?.value || `Sailor${tabId}`;

    if (confirm(`「${name}」- Do you want to delete it?`)) {
        removeTab(type, tabId);
    }
}

function switchTab(type, targetId) {
    const headerContainer = document.getElementById(`header-${type}`);
    const contentContainer = document.getElementById(`container-${type}`);

    headerContainer.querySelectorAll('.tab-button').forEach(btn => {
        if (parseInt(btn.dataset.tabId) === targetId) btn.classList.add('active');
        else btn.classList.remove('active');
    });

    contentContainer.querySelectorAll('.tab-content').forEach(div => {
        if (div.id === `content_${type}_${targetId}`) div.classList.add('active');
        else div.classList.remove('active');
    });
}

function removeTab(type, targetId) {
    if (type === 'seaman') return;

    const uniqueKey = `${type}_${targetId}`;
    const content = document.getElementById(`content_${uniqueKey}`);
    const btn = document.querySelector(`.tab-button[data-type="${type}"][data-tab-id="${targetId}"]`);

    if (content) content.remove();
    if (btn) btn.remove();
    
    if (SAILOR_RAW_CACHE[uniqueKey]) {
        delete SAILOR_RAW_CACHE[uniqueKey];
        updateSummaryDisplay();
    }

    const headerContainer = document.getElementById(`header-${type}`);
    const remaining = headerContainer.querySelectorAll('.tab-button');
    
    if (remaining.length > 0) {
        const lastBtn = remaining[remaining.length - 1];
        const lastId = parseInt(lastBtn.dataset.tabId);
        switchTab(type, lastId);
        
        // 追加：切り替え先のタブの2行表示を再リフレッシュ
        if (type === 'sailor') {
            updateSailorTabLabel(type, lastId);
        }
    } else {
        updateSummaryDisplay(); 
    }
}


// ----------------------------------------------------
// 合計計算ON/OFF (タブ背景色トグル)
// ----------------------------------------------------
function toggleSummaryInclusion(type, tabId) {
    if (type !== 'sailor') return;
    
    const tabButton = document.querySelector(`.tab-button[data-type="${type}"][data-tab-id="${tabId}"]`);
    if (!tabButton) return;
    
    // トグル
    tabButton.classList.toggle('excluded-from-summary');
    
    // 合計を再計算
    updateSummaryDisplay();
}


// ----------------------------------------------------
// イベント設定 & IDヘルパー
// ----------------------------------------------------
function initializeTabEvents(type, tabId) {
    const suffix = `${type}_${tabId}`;
    const attach = (baseId, event, func) => {
        const el = document.getElementById(`${baseId}_${suffix}`);
        if (el) el.addEventListener(event, () => func(type, tabId));
    };

    const targetIds = [
        `setting_level_${suffix}`,
        `recruit_crew_${suffix}`,
        `expert_crew_${suffix}`,
        `veteran_crew_${suffix}`
    ];

    // 能力初期値(ABILITY_KEYS)の入力欄も追加
    ABILITY_KEYS.forEach(key => {
        targetIds.push(`${key}_initial_${suffix}`);
    });

    // 全ての対象に一括適用
    targetIds.forEach(id => {
        const el = document.getElementById(id);
        restrictToNumbersOnly(el, type, tabId);
    });

    // Veteran入力欄のイベント登録
    const veteranInput = document.getElementById(`veteran_crew_${suffix}`);
    if (veteranInput) {
        veteranInput.addEventListener('input', () => {
            // 値が変わるたびにラベル更新関数を呼ぶ
            updateSailorTabLabel(type, tabId);
        });
    }

    // 名前入力欄のイベント登録
    const nameInput = document.getElementById(`sailor_name_${suffix}`);
    if (nameInput) {
        nameInput.addEventListener('input', () => {
            updateSailorTabLabel(type, tabId);
        });
    }

    // --- Seaman(seaman)タブ専用の初期表示・自動設定 ---
    if (type === 'seaman') {
        // 兵員・重量の行を非表示にする
        const headerRow = document.getElementById(`personnel_header_row_${suffix}`);
        const inputRow = document.getElementById(`personnel_input_row_${suffix}`);
        if (headerRow) headerRow.style.display = 'none';
        if (inputRow) inputRow.style.display = 'none';

        // プリセット選択（セレクトボックスとボタン）を非表示にする
        const presetSelect = document.getElementById(`crew_preset_select_${suffix}`);
        const applyBtn = document.getElementById(`apply_autojob_button_${suffix}`);
        if (presetSelect) presetSelect.closest('td').style.display = 'none';
        if (applyBtn) applyBtn.style.display = 'none';

        // 初期ロード時に「Seaman：」ルートを自動適用（少し遅らせて実行）
        setTimeout(() => {
            const autoNation = document.getElementById(`auto_nation_select_${suffix}`);
            const crewPreset = document.getElementById(`crew_preset_select_${suffix}`);
            if (autoNation && crewPreset) {
                autoNation.value = "N"; // デフォルト
                crewPreset.value = "Seaman：";
                applyPresetRoute(type, tabId);
            }
        }, 0);
    }

    // 元のコードの「seaman」判定（仕様に合わせて維持）
    if (type === 'seaman') {
        const sw = document.getElementById(`special_water_${suffix}`);
        if (sw) {
            sw.value = 'なし';
            sw.disabled = true; 
        }
        const ds = document.getElementById(`seaman_crew_${suffix}`);
        if(ds) {
            ds.value = "NONE";
            ds.disabled = true;
        }
    }

    populateCrewOptions(type, tabId);
    populatePresetOptions(type, tabId);

    // 転職関連イベント
    for (let i = 1; i <= 6; i++) {
        const select = document.getElementById(`crew_type_${i}_${suffix}`);
        if (select) {
            select.addEventListener('change', () => {
                // Sailor1段階目かつseaman型の場合の特殊処理を維持
                if (type === 'seaman' && i === 1) {
                    syncDeckCrewType1(type, tabId);
                }
                // 次の段階の選択肢をフィルタリング
                filterNextCrewOptions(i, type, tabId);
                applyLevelConstraintsAndCalculate(type, tabId);
            });
        }
        
        attach(`reclass_lv_${i}`, 'input', sendDataToFlask);
        attach(`reclass_lv_${i}`, 'change', applyLevelConstraintsAndCalculate);
    }

    // 基本入力・能力値
    attach('setting_level', 'input', sendDataToFlask);
    attach('setting_level', 'change', applyLevelConstraintsAndCalculate);

    ['recruit_crew', 'expert_crew', 'veteran_crew'].forEach(key => attach(key, 'input', sendDataToFlask));
    ABILITY_KEYS.forEach(key => attach(`${key}_initial`, 'input', sendDataToFlask));

    attach('select_nation', 'change', applyLevelConstraintsAndCalculate);
    attach('special_water', 'change', applyLevelConstraintsAndCalculate);

    const crewInputIds = [`recruit_crew_${suffix}`, `expert_crew_${suffix}`, `veteran_crew_${suffix}`];
    crewInputIds.forEach(id => {
        const el = document.getElementById(id);
        if (el) {
            // inputイベントで値が変わるたびにチェック
            el.addEventListener('input', () => {
                if (parseInt(el.value) < 0) {
                    el.value = 0; // マイナスなら強制的に0にする
                    // 必要に応じて再計算を走らせる
                    sendDataToFlask(type, tabId); 
                }
            });
        }
    });
    
    // Sailorタブ：Seaman選択時の連動（合計表示更新を追加）
    const seamanSelect = document.getElementById(`seaman_crew_${suffix}`);
    if (seamanSelect && type === 'sailor') {
        seamanSelect.addEventListener('change', () => {
            updateSailorDisplay(type, tabId);
            updateSummaryDisplay(); // 合計表示を更新
        });
    }

    if (type === 'sailor') {
        attach('sailor_name', 'input', updateSailorTabLabel); 
    }
    
    attach('preset_select', 'change', applyPreset);

    // Nation変更時のイベント（Seamanルート自動適用を追加）
    const autoNationSelect = document.getElementById(`auto_nation_select_${suffix}`);
    if (autoNationSelect) {
        autoNationSelect.addEventListener('change', () => {
            updatePresetButtonState(type, tabId);

            if (type === 'seaman') {
                const crewPreset = document.getElementById(`crew_preset_select_${suffix}`);
                if (crewPreset) {
                    crewPreset.value = "Seaman：";
                    applyPresetRoute(type, tabId);
                }
            }
            syncSeamanAutoNation(tabId, autoNationSelect.value);
        });
    }

    attach('crew_preset_select', 'change', updatePresetButtonState);
    attach('apply_autojob_button', 'click', applyPresetRoute);

    // ヘッダークリックでの自動振り分け
    attach('recruit_header', 'click', () => autoFillCrew('recruit', type, tabId));
    attach('expert_header', 'click', () => autoFillCrew('expert', type, tabId));
    attach('veteran_header', 'click', () => autoFillCrew('veteran', type, tabId));


    updatePresetButtonState(type, tabId);
    applyLevelConstraintsAndCalculate(type, tabId);
}


function syncDeckCrewType1(type, tabId) {
    if (type !== 'seaman') return;
    
    const suffix = `${type}_${tabId}`;
    const changedSelect = document.getElementById(`crew_type_1_${suffix}`);
    if (!changedSelect) return;
    
    const newValue = changedSelect.value;

    for (let i = 1; i <= SEAMAN_FIXED_COUNT; i++) {
        if (i === tabId) continue; // 変更元はスキップ
        
        const targetSuffix = `seaman_${i}`;
        const targetSelect = document.getElementById(`crew_type_1_${targetSuffix}`);
        
        if (targetSelect && targetSelect.value !== newValue) {
            targetSelect.value = newValue;
            applyLevelConstraintsAndCalculate('seaman', i);
        }
    }
}

function updateSailorTabLabel(type, tabId) {
    if (type !== 'sailor') return;

    const suffix = `${type}_${tabId}`;
    const nameInput = document.getElementById(`sailor_name_${suffix}`);
    const veteranInput = document.getElementById(`veteran_crew_${suffix}`);
    const tabBtn = document.querySelector(`.tab-button[data-type="${type}"][data-tab-id="${tabId}"]`);

    if (!tabBtn) return;

    const name = nameInput?.value || `Sailor${tabId}`;
    const veteranCount = parseInt(veteranInput?.value) || 0;

    // クラス名で要素を探す
    const nameEl = tabBtn.querySelector('.tab-main-name');
    const veteranEl = tabBtn.querySelector('.tab-veteran-sub');

    // 要素が存在する場合のみテキストを書き換える
    if (nameEl) nameEl.textContent = name;
    if (veteranEl) veteranEl.textContent = `${veteranCount}`;
}


// ----------------------------------------------------
// データ取得 & 送信
// ----------------------------------------------------
function getInputs(type, tabId) {
    const inputs = {};
    const suffix = `${type}_${tabId}`;
    const getVal = (baseId) => document.getElementById(`${baseId}_${suffix}`)?.value;

    inputs['mode'] = type; 
    
    let lv = parseInt(getVal('setting_level')) || 1;
    if (lv < 1) lv = 1;
    if (lv > 125) lv = 125;
    inputs['setting_level'] = lv;

    inputs['recruit_crew']  = Math.max(0, parseInt(getVal('recruit_crew')) || 0);
    inputs['expert_crew'] = Math.max(0, parseInt(getVal('expert_crew')) || 0);
    inputs['veteran_crew'] = Math.max(0, parseInt(getVal('veteran_crew')) || 0);

    inputs['special_water'] = getVal('special_water');
    inputs['seaman_crew'] = getVal('seaman_crew'); 
    inputs['select_nation'] = getVal('select_nation');

    for (let i = 1; i <= 6; i++) {
        const crewSelect = document.getElementById(`crew_type_${i}_${suffix}`);
        const lvInput = document.getElementById(`reclass_lv_${i}_${suffix}`);
        
        if (crewSelect && crewSelect.value === 'NONE') {
             inputs[`crew_type_${i}`] = 'NONE';
             inputs[`reclass_lv_${i}`] = '';
             continue;
        }
        inputs[`crew_type_${i}`] = crewSelect ? crewSelect.value : 'NONE';
        inputs[`reclass_lv_${i}`] = lvInput ? lvInput.value : '';
    }

    ABILITY_KEYS.forEach(key => {
        inputs[`${key}_initial`] = getVal(`${key}_initial`) || 0;
    });

    return inputs;
}

function sendDataToFlask(type, tabId) {
    const inputs = getInputs(type, tabId);
    fetch('./calculate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(inputs),
    })
    .then(response => response.json())
    .then(results => {
        if (results.error) {
            console.error("Calculation error:", results.details);
            return;
        }
        updateResults(results, type, tabId);
        
        if (type === 'seaman') {
            updateDeckAggregation(tabId, results);
        }
    })
    .catch(error => console.error('Network error:', error));
}

// ----------------------------------------------------
// Seaman 合算・発揮値計算ロジック
// ----------------------------------------------------
function updateDeckAggregation(updatedTabId, results) {
    const currentTabAbilities = {};
    ABILITY_KEYS.forEach(key => {
        currentTabAbilities[key] = results[`${key}_ability`] || 0;
    });
    
    SEAMAN_CALC_CACHE[updatedTabId] = {
        abilities: currentTabAbilities,
        isActive: Object.values(currentTabAbilities).some(v => v > 0)
    };

    recalcAllDeckPerformances();
}

function recalcAllDeckPerformances() {
    const cumulativeAbilities = {};
    ABILITY_KEYS.forEach(k => cumulativeAbilities[k] = 0);

    for (let i = 1; i <= SEAMAN_FIXED_COUNT; i++) {
        const currentTabId = i;
        const cacheEntry = SEAMAN_CALC_CACHE[currentTabId];

        if (!cacheEntry) continue;
        
        ABILITY_KEYS.forEach(key => {
            cumulativeAbilities[key] += cacheEntry.abilities[key];
        });

        const divisor = SEAMAN_DIVISORS[currentTabId];

        if (!SEAMAN_FINAL_CACHE[currentTabId]) SEAMAN_FINAL_CACHE[currentTabId] = {};

        ABILITY_KEYS.forEach(key => {
            const totalAbility = cumulativeAbilities[key];
            const rawPerformance = totalAbility / divisor;
            const performanceVal = Math.floor(rawPerformance * 100) / 100;
            const finalPerformanceVal = Math.max(0, performanceVal);
            
            // 値を保存
            SEAMAN_FINAL_CACHE[currentTabId][key] = finalPerformanceVal;

            const formattedPerformance = finalPerformanceVal.toFixed(2);
            const suffix = `seaman_${currentTabId}`;
            const perfElem = document.getElementById(`${key}_performance_${suffix}`);
            if (perfElem) {
                perfElem.textContent = formattedPerformance;
                if(cacheEntry.isActive) { 
                    perfElem.style.color = "#0000cc"; 
                    perfElem.style.fontWeight = "bold";
                } else {
                    perfElem.style.color = "#666"; 
                    perfElem.style.fontWeight = "normal";
                }
            }
        });
    }

    updateAllSailorDisplays();
    updateSummaryDisplay();
}

function updateAllSailorDisplays() {
    const sailorHeader = document.getElementById('header-sailor');
    if (!sailorHeader) return;
    
    const tabs = sailorHeader.querySelectorAll('.tab-button');
    tabs.forEach(btn => {
        const tabId = parseInt(btn.dataset.tabId);
        if (!isNaN(tabId)) {
            updateSailorDisplay('sailor', tabId);
        }
    });
}

// ----------------------------------------------------
// 合計表示ロジック (タブの赤色表示をチェック)
// ----------------------------------------------------
function updateSummaryDisplay() {
    // 合計セクションで選択されているSeamanIDを取得
    const summaryDeckSelect = document.getElementById('summary_seaman_crew');
    const selectedDeckId = summaryDeckSelect ? summaryDeckSelect.value : "NONE";

    // Seamanの能力値を取得
    let seamanValues = null;
    if (selectedDeckId !== "NONE" && SEAMAN_FINAL_CACHE[selectedDeckId]) {
        seamanValues = SEAMAN_FINAL_CACHE[selectedDeckId];
    }

    // 集計用変数
    let maxCaptainPotential = 0; // ガイドライン用
    let totalRepair = 0;         // Repair用
    let totalEngine = 0;         // 機関用
    let maxSonarPotential = 0;   // Sonar用
    let maxHelmsmanPercent = 0;  // AirCharge用
    let sailorTotalWeight = 0;
    let ssTotalWeight = 0;

    // 各Sailorタブをループ
    Object.keys(SAILOR_RAW_CACHE).forEach(key => {
        const rawData = SAILOR_RAW_CACHE[key]; // 素の発揮値データ
        const suffix = key; // ex: sailor_1
        const tabId = suffix.split('_')[1]; // タブIDを取得

        // ★ 1. 合計計算への含める/含めないをチェック (修正)
        const tabButton = document.querySelector(`.tab-button[data-type="sailor"][data-tab-id="${tabId}"]`);
        
        // 赤色 (excluded-from-summary) の場合は除外
        if (tabButton && tabButton.classList.contains('excluded-from-summary')) {
            return; // このSailorは合計計算から除外
        }

        // 重量計算
        const wElem = document.getElementById(`weight_${key}`);
        if (wElem) sailorTotalWeight += (parseInt(wElem.textContent) || 0);

        const ssElem = document.getElementById(`ss_weight_${key}`);
        if (ssElem) ssTotalWeight += (parseInt(ssElem.textContent) || 0);
        
        // 転職情報をDOMから取得
        const job2Select = document.getElementById(`crew_type_2_${suffix}`);
        const job3Select = document.getElementById(`crew_type_3_${suffix}`);
        const job2 = job2Select ? job2Select.value : "";
        const job3 = job3Select ? job3Select.value : "";

        // --- Seaman補正後の値計算関数 ---
        const getModifiedPerformance = (abilityKey) => {
            let val = rawData[abilityKey] ? rawData[abilityKey].performance : 0;
            if (seamanValues && seamanValues[abilityKey] !== undefined) {
                const multiplier = (seamanValues[abilityKey] / 100) + 1;
                val = Math.floor(val * multiplier);
            }
            return Math.max(0, val);
        };

        // 1. Guideline: 転職2で「BO」が含まれる場合、潜在の最大値を探す
        if (job2.includes("BO")) {
            const pot = getModifiedPerformance('pot');
            if (pot > maxCaptainPotential) maxCaptainPotential = pot;
        }

        // 2. Repair: 全てのSailorタブの合計
        totalRepair += getModifiedPerformance('rep');

        // 3. 機関: 転職3で「2ndEngine」が含まれる場合、合計
        if (job3.includes("2ndEngine")) {
            totalEngine += getModifiedPerformance('eng');
        }

        // 4. Sonar: 転職3で「2ndSonar」が含まれる場合、潜在の最大値を探す
        if (job3.includes("2ndSonar")) {
            const pot = getModifiedPerformance('pot');
            if (pot > maxSonarPotential) maxSonarPotential = pot;
        }

        // 5. AirCharge: 転職3で「2ndPlanes」が含まれる場合、潜在の計算結果の最大値を探す
        if (job3.includes("2ndPlanes")) {
            const pot = getModifiedPerformance('pot');
            // Nation判定 ("KM"が含まれるかどうか)
            const isGerman = job3.includes("KM"); 
            const cap = isGerman ? 4800000 : 5800000;
            
            // AirCharge%計算: (発揮値 / cap) * 100 -> 切り捨て
            // ただし cap を超える場合は 100% (通常ロジック同様)
            let pct = 0;
            if (pot >= cap) pct = 100;
            else pct = Math.floor((pot / cap) * 100);

            if (pct > maxHelmsmanPercent) maxHelmsmanPercent = pct;
        }
    });	

// --- 結果の表示更新と非表示ロジックの適用 ---
    const fcsW = parseInt(document.getElementById('res_fcs_weight')?.textContent) || 0;
    const engW = parseInt(document.getElementById('res_eng_weight')?.textContent) || 0;
    const equipTotalWeight = fcsW + engW; // 装備の合計重量

    // 1. Sailor重量 + 装備重量 (メインの総重量)
    const mainTotalWeight = sailorTotalWeight + equipTotalWeight;
    const ssEquipSum = ssTotalWeight + equipTotalWeight; // 全タブのSS重量合計 + 装備

    const weightDisplay = document.getElementById('summary_weight');
    if (weightDisplay) {
        weightDisplay.innerHTML = `TotalWeight：${mainTotalWeight.toLocaleString()} <span style="font-size: 0.85em; font-weight: normal; color: #666;">(${ssEquipSum.toLocaleString()})</span>`;
    }

    // 1. Guideline: floor(最大潜在 / 1111) - 1
    const fcsGuidelineBonus = parseInt(document.getElementById('res_fcs_guideline').textContent) || 0;
    const guidelineVal = Math.floor(maxCaptainPotential / 1111) - 1;
    const finalGuideline = Math.max(0, guidelineVal) + fcsGuidelineBonus; // 装備値を加算
    
    document.getElementById('summary_guideline').textContent = `Guideline：${finalGuideline}`;
    const guidelineRow = document.getElementById('row_guideline');
    if(guidelineRow) guidelineRow.style.display = (finalGuideline === 0) ? 'none' : '';

    // 2. Repair: round(合計 / 136550, 2) + 25 (最大280)
    const rawRepCalc = totalRepair / 136550;
    const roundedRep = Math.round(rawRepCalc * 100) / 100;
    const finalRep = Math.min(280, roundedRep + 25);
    document.getElementById('summary_repair').textContent = `Repair：${finalRep.toFixed(2)} /s`;

    // 3. 機関: floor(合計 / 111111 * 10) / 10 (小数点1桁切り捨て)
    const engineOHBonus = parseFloat(document.getElementById('res_eng_oh').textContent) || 0;
    const rawEngCalc = totalEngine / 111111;
    const sailorEng = Math.floor(rawEngCalc * 10) / 10;
    const finalEng = sailorEng + engineOHBonus; // 装備値を加算
    
    document.getElementById('summary_engine').textContent = `OH：${finalEng.toFixed(1)} /s`;

    // 4. Sonar: (最大潜在 / 3500000) * 100 (切り捨て)
    let sonarPct = 0;
    if (maxSonarPotential >= 3500000) sonarPct = 100;
    else sonarPct = Math.floor((maxSonarPotential / 3500000) * 100);
    document.getElementById('summary_sonar').textContent = `Sonar：${sonarPct}%`;
    // 0の場合非表示
    const sonarRow = document.getElementById('row_sonar');
    if(sonarRow) sonarRow.style.display = (sonarPct === 0) ? 'none' : '';

    // 5. AirCharge: 計算済み最大%を表示
    document.getElementById('summary_helmsman').textContent = `AirCharge：${maxHelmsmanPercent}%`;
    // 0の場合非表示
    const helmsmanRow = document.getElementById('row_helmsman');
    if(helmsmanRow) helmsmanRow.style.display = (maxHelmsmanPercent === 0) ? 'none' : '';
}
// ----------------------------------------------------
// 結果更新 (既存ロジックは変更なし)
// ----------------------------------------------------
function updateResults(data, type, tabId) {
    const suffix = `${type}_${tabId}`;
    const setVal = (baseId, val) => {
        const el = document.getElementById(`${baseId}_${suffix}`);
        if(el) el.textContent = val !== undefined ? val.toLocaleString() : 'N/A';
    };
    
    setVal('max_crew', data.max_crew);
    setVal('deficit_crew', data.deficit_crew); 
    setVal('veteran_limit', data.veteran_limit);
    setVal('weight', data.weight);
    setVal('ss_weight', data.ss_weight);

    const deficitCrew = data.deficit_crew || 0;
    const veteranLimit = data.veteran_limit || 0;

    const recruitInput = document.getElementById(`recruit_crew_${suffix}`);
    const expertInput = document.getElementById(`expert_crew_${suffix}`);
    const veteranInput = document.getElementById(`veteran_crew_${suffix}`);

    const veteranCount = parseInt(veteranInput?.value || 0);
    const isDeficitOver = deficitCrew < 0;
    const displayedDeficit = Math.abs(deficitCrew);
    const recruitHeader = document.getElementById(`recruit_header_${suffix}`);
    const expertHeader = document.getElementById(`expert_header_${suffix}`);
    
    let defaultDeficitText = '';
    if (isDeficitOver) {
        defaultDeficitText = `<br><span class="sub-label-deficit">(Over: ${displayedDeficit.toLocaleString()})</span>`;
        if (recruitInput) recruitInput.style.backgroundColor = '#ffcccc'; 
        if (expertInput) expertInput.style.backgroundColor = '#ffcccc'; 
    } else if (deficitCrew > 0) {
        defaultDeficitText = `<br><span class="sub-label-deficit">(${deficitCrew.toLocaleString()})</span>`;
        if (recruitInput) recruitInput.style.backgroundColor = 'white'; 
        if (expertInput) expertInput.style.backgroundColor = 'white'; 
    } else {
        if (recruitInput) recruitInput.style.backgroundColor = 'white'; 
        if (expertInput) expertInput.style.backgroundColor = 'white'; 
    }
    if (recruitHeader) recruitHeader.innerHTML = `Rec${defaultDeficitText}`;
    if (expertHeader) expertHeader.innerHTML = `Exp${defaultDeficitText}`;
    
    const isVeteranLimitOver = veteranCount > veteranLimit;
    let veteranDeficitText = '';
    if (isVeteranLimitOver) {
        const veteranOverage = veteranCount - veteranLimit;
        veteranDeficitText = `<br><span class="sub-label-deficit">(LimitOver: ${veteranOverage.toLocaleString()})</span>`;
    } else if (isDeficitOver) {
        veteranDeficitText = `<br><span class="sub-label-deficit">(Over: ${displayedDeficit.toLocaleString()})</span>`;
    } else if (deficitCrew > 0) {
        const veteranCalcDeficit = Math.max(veteranLimit - veteranCount, 0);
        const veteranDisplayedDeficit = Math.min(deficitCrew, veteranCalcDeficit);
        if (veteranDisplayedDeficit > 0) veteranDeficitText = `<br><span class="sub-label-deficit">(${veteranDisplayedDeficit.toLocaleString()})</span>`;
    }
    const veteranHeader = document.getElementById(`veteran_header_${suffix}`);
    if (veteranHeader) veteranHeader.innerHTML = `Vet(&le; ${veteranLimit.toLocaleString()})${veteranDeficitText}`;
    if (veteranInput) {
        if (isVeteranLimitOver || isDeficitOver) veteranInput.style.backgroundColor = '#ffcccc'; 
        else veteranInput.style.backgroundColor = 'white'; 
    }

    ABILITY_KEYS.forEach(key => {
        const incElem = document.getElementById(`${key}_increase_${suffix}`);
        if (incElem) {
            const val = data[`${key}_increase`] || 0;
            incElem.textContent = val >= 0 ? `+${val.toLocaleString()}` : val.toLocaleString();
        }
        setVal(`${key}_ability`, data[`${key}_ability`]);
    });

    if (type === 'sailor') {
        const rawData = {};
        ABILITY_KEYS.forEach(key => {
            rawData[key] = {
                performance: data[`${key}_performance`] || 0,
                detail: data[`${key}_detail`] || ''
            };
        });
        SAILOR_RAW_CACHE[`${type}_${tabId}`] = rawData;
        
        updateSailorDisplay(type, tabId);
        updateSummaryDisplay();

    }

    for (let i = 1; i <= 6; i++) {
        const reclassLvEl = document.getElementById(`reclass_lv_${i}_${suffix}`);
        const crewRow = document.getElementById(`reclass_row_${i}_${suffix}`); 
        if (reclassLvEl) reclassLvEl.style.backgroundColor = ''; 
        if (crewRow) crewRow.style.border = '';
    }
}

function updateSailorDisplay(type, tabId) {
    if (type !== 'sailor') return;
    
    const suffix = `${type}_${tabId}`;
    const rawData = SAILOR_RAW_CACHE[suffix];
    if (!rawData) return; 

    const seamanSelect = document.getElementById(`seaman_crew_${suffix}`);
    const selectedDeckId = seamanSelect ? seamanSelect.value : "NONE";
    
    let seamanValues = null;
    if (selectedDeckId !== "NONE" && SEAMAN_FINAL_CACHE[selectedDeckId]) {
        seamanValues = SEAMAN_FINAL_CACHE[selectedDeckId];
    }

    ABILITY_KEYS.forEach(key => {
        const perfElem = document.getElementById(`${key}_performance_${suffix}`);
        if (!perfElem) return;

        const basePerf = rawData[key].performance;
        const detailText = rawData[key].detail;
        
        let finalPerf = basePerf;

        if (seamanValues && seamanValues[key] !== undefined) {
            const seamanPerf = seamanValues[key];
            const multiplier = (seamanPerf / 100) + 1;
            finalPerf = Math.floor(basePerf * multiplier);
        }

        const safePerfVal = Math.max(0, finalPerf);

        // 詳細テキストを再生成（Seaman補正反映）
        const newDetailText = getRecalculatedDetail(key, safePerfVal, suffix);

        if (newDetailText) {
            perfElem.innerHTML = `${safePerfVal.toLocaleString()}<br><span class="sub-label">${newDetailText}</span>`;
        } else {
            perfElem.textContent = safePerfVal.toLocaleString();
        }
    });
}

// 詳細テキスト生成関数 (app.pyのロジックをJSに移植)
function getRecalculatedDetail(key, perfVal, suffix) {
    const crewNames = [];
    for(let i=1; i<=6; i++){
        const el = document.getElementById(`crew_type_${i}_${suffix}`);
        if(el && el.value !== 'NONE') crewNames.push(el.value);
    }
    const nationSelect = document.getElementById(`select_nation_${suffix}`);
    const nation = nationSelect ? nationSelect.value : 'N';

    const hasSonar = crewNames.some(n => n.includes('Sonar'));
    const hasHelmsman = crewNames.some(n => n.includes('Planes'));
    const hasWeapon = crewNames.some(n => n.includes('Armament'));
    const hasEngine = crewNames.some(n => n.includes('Engine'));
    
    const lastCrew = crewNames.length > 0 ? crewNames[crewNames.length - 1] : 'NONE';
    const basicClasses = ['Sailor', 'Special', 'Support', 'No selection', 'NONE'];
    const isBasic = basicClasses.some(bc => lastCrew.includes(bc)) || lastCrew === 'NONE';
    const isWeaponCondition = hasWeapon || isBasic;

    let details = [];

    if (key === 'pot') {
        let potLabels = [];
        if (hasSonar) {
            const cap = 3500000;
            const pct = perfVal >= cap ? 100 : Math.floor((perfVal / cap) * 100);
            potLabels.push(`Sonar：${pct}%`);
        }
        if (hasHelmsman) {
            const cap = (nation === 'KM') ? 4800000 : 5800000;
            const pct = perfVal >= cap ? 100 : Math.floor((perfVal / cap) * 100);
            potLabels.push(`AirCharge：${pct}%`);
        }
        if (potLabels.length > 0) details.push(potLabels.join(" / "));
        
        const guidelineVal = Math.floor((perfVal / 1111) - 1);
        const guideline = Math.max(0, guidelineVal);
        details.push(`Guideline：${guideline}`);
    } 
    else if (['acc', 'rel', 'tor'].includes(key)) {
        if (isWeaponCondition) {
            if (key === 'acc') {
                const cap = 1600000;
                const pct = perfVal >= cap ? 100 : Math.floor((perfVal / cap) * 100);
                details.push(`Acc：${pct}%`);
            }
            if (key === 'rel') {
                const cap = 2070000;
                const pct = perfVal >= cap ? 100 : Math.floor((perfVal / cap) * 100);
                details.push(`Rel：${pct}%`);
            }
            if (key === 'tor') {
                const cap = 845000;
                const pct = perfVal >= cap ? 100 : Math.floor((perfVal / cap) * 100);
                details.push(`Tor：${pct}%`);
            }
        }
    }
    else if (key === 'eng') {
        if (hasEngine) {
            const oh = Math.floor((perfVal / 111111) * 10) / 10;
            details.push(`OH：${oh.toFixed(1)} 秒`);
        }
    }
    else if (key === 'rep') {
        const val = (perfVal / 136550).toFixed(2);
        details.push(`Repair：${val} 秒`);
    }

    return details.join("<br>");
}

function applyLevelConstraintsAndCalculate(type, tabId) {
    const suffix = `${type}_${tabId}`;
    controlNationSelection(type, tabId); 

    let previousLevel = 1; 
    const settingLevelInput = document.getElementById(`setting_level_${suffix}`);
    const maxSettingLevel = parseInt(settingLevelInput?.value || 125); 

    for (let i = 1; i <= 6; i++) {
        const crewSelect = document.getElementById(`crew_type_${i}_${suffix}`);
        const lvInput = document.getElementById(`reclass_lv_${i}_${suffix}`);
        const crewRow = document.getElementById(`reclass_row_${i}_${suffix}`);
        
        let isSlotEnabled = true;
        
        if (crewSelect && lvInput && crewRow) {
            if (i > 1) {
                const prevSelect = document.getElementById(`crew_type_${i - 1}_${suffix}`);
                if (prevSelect && prevSelect.value === 'NONE') isSlotEnabled = false;
            }

            if (!isSlotEnabled) {
                crewRow.style.display = 'none';
                crewSelect.value = 'NONE';
                crewSelect.disabled = true;
            } else {
                crewRow.style.display = '';
                crewSelect.disabled = (type === 'seaman' && i === 1) ? false : false;
            }

            if (crewSelect.value !== 'NONE') {
                const requiredLevel = CREW_OPTIONS.required_level_map[crewSelect.value] || 1;
                const displayLevel = Math.max(requiredLevel, previousLevel);
                let currentInputValue = parseInt(lvInput.value);
                
                if (isNaN(currentInputValue) || currentInputValue < displayLevel) lvInput.value = displayLevel;
                else if (currentInputValue > maxSettingLevel) lvInput.value = maxSettingLevel;
                else if (currentInputValue < 1) lvInput.value = 1;
                
                previousLevel = parseInt(lvInput.value);
            } else {
                 lvInput.value = previousLevel;
            }
        }
    }
    
    let maxReclassLevel = 1;
    for (let i = 6; i >= 1; i--) {
        const crewSelect = document.getElementById(`crew_type_${i}_${suffix}`);
        const lvInput = document.getElementById(`reclass_lv_${i}_${suffix}`);
        if (crewSelect && crewSelect.value !== 'NONE' && lvInput) {
            maxReclassLevel = parseInt(lvInput.value) || 1;
            break; 
        }
    }

    // 設定レベルの下限を「最終転職レベル」そのものにする（+1を消去）
    const minSettingLevel = maxReclassLevel; 

    let currentSettingLevel = parseInt(settingLevelInput?.value || 1);
    
    // 1未満にならないようにガード
    if (currentSettingLevel < 1) {
        currentSettingLevel = 1;
        settingLevelInput.value = 1;
    }

    // 設定レベルが転職レベルを下回っている場合のみ補正する
    if (currentSettingLevel < minSettingLevel) {
        settingLevelInput.value = minSettingLevel;
    }
    
    sendDataToFlask(type, tabId);
}

function controlNationSelection(type, tabId) {
    const suffix = `${type}_${tabId}`;
    const crewSelect1 = document.getElementById(`crew_type_1_${suffix}`);
    const nationSelect = document.getElementById(`select_nation_${suffix}`); 
    if (crewSelect1 && nationSelect) {
        const selectedKey = crewSelect1.value;
        const match = selectedKey.match(/^(USN|RN|IJN|KM|MN|SN|RM|CN|N)/);
        nationSelect.value = match ? match[0] : 'N';
        nationSelect.disabled = true; 
    }
}

function populateCrewOptions(type, tabId) {
    const suffix = `${type}_${tabId}`;
    const crewSelect1 = document.getElementById(`crew_type_1_${suffix}`);
    const NATION_ORDER = ["USN", "RN", "IJN", "KM", "MN", "SN", "RM", "CN"]; 
    if (crewSelect1 && CREW_OPTIONS.initial_crew_list) {
        crewSelect1.innerHTML = '<option value="NONE" selected>No selection</option>';
        NATION_ORDER.forEach(nation => {
            let initialCrews = CREW_OPTIONS.initial_crew_list[nation];
            
            if (type === 'seaman') {
                initialCrews = initialCrews.filter(key => key.includes('Sailor'));
            }

            if (initialCrews && initialCrews.length > 0) {
                const optgroup = document.createElement('optgroup');
                optgroup.label = nation; 
                initialCrews.forEach(key => {
                    const option = document.createElement('option');
                    option.value = key;
                    const requiredLevel = CREW_OPTIONS.required_level_map[key] || 1;
                    const crewName = key.replace(nation, ''); 
                    option.textContent = `${crewName} (ReqLV: ${requiredLevel})`;
                    optgroup.appendChild(option);
                });
                crewSelect1.appendChild(optgroup);
            }
        });
    }
    for (let i = 2; i <= 6; i++) {
        const crewSelect = document.getElementById(`crew_type_${i}_${suffix}`);
        const crewRow = document.getElementById(`reclass_row_${i}_${suffix}`);
        if (crewSelect) {
            crewSelect.innerHTML = '<option value="NONE" selected>No selection</option>';
            crewSelect.disabled = true;
        }
        if (crewRow) crewRow.style.display = 'none';
    }
}

function filterNextCrewOptions(currentIndex, type, tabId) {
    if (currentIndex >= 6) return; 
    const suffix = `${type}_${tabId}`;
    const currentSelect = document.getElementById(`crew_type_${currentIndex}_${suffix}`);
    const nextSelect = document.getElementById(`crew_type_${currentIndex + 1}_${suffix}`);
    const nextReclassRow = document.getElementById(`reclass_row_${currentIndex + 1}_${suffix}`); 

    if (currentSelect && nextSelect && nextReclassRow) {
        const selectedKey = currentSelect.value;
        const previousValue = nextSelect.value; 
        nextSelect.innerHTML = '<option value="NONE" selected>No selection</option>';
        let nextCrewKeys = [];

        if (selectedKey !== 'NONE' && CREW_OPTIONS.predecessor_map) {
            nextCrewKeys = CREW_OPTIONS.predecessor_map[selectedKey] || [];
        }

        // Seamanタブのフィルタリングロジックを安全化
        if (type === 'seaman' && nextCrewKeys.length > 0) {
             const seamanOnly = nextCrewKeys.filter(key => key.includes('Seaman'));
             if (seamanOnly.length > 0) {
                 nextCrewKeys = seamanOnly;
             }
        }

        if (nextCrewKeys.length > 0) {
            nextReclassRow.style.display = ''; 
            nextSelect.disabled = false;
            const currentNation = selectedKey.match(/^(USN|RN|IJN|KM|MN|SN|RM|CN|N)/)?.[0] || '';
            const optgroup = document.createElement('optgroup');
            optgroup.label = `Nation: ${currentNation}`;
            nextCrewKeys.forEach(key => {
                const option = document.createElement('option');
                option.value = key;
                const requiredLevel = CREW_OPTIONS.required_level_map[key] || 1;
                const crewName = key.replace(currentNation, '');
                option.textContent = `${crewName} (ReqLV: ${requiredLevel})`;
                optgroup.appendChild(option);
            });
            nextSelect.appendChild(optgroup);
            if (previousValue !== 'NONE' && nextSelect.querySelector(`option[value="${previousValue}"]`)) {
                nextSelect.value = previousValue;
            } else {
                nextSelect.value = 'NONE';
            }
            filterNextCrewOptions(currentIndex + 1, type, tabId);
        } else {
            nextReclassRow.style.display = 'none'; 
            nextSelect.value = 'NONE'; 
            nextSelect.disabled = true; 
            filterNextCrewOptions(currentIndex + 1, type, tabId); 
        }
    }
}

function applyPreset(type, tabId) {
    const suffix = `${type}_${tabId}`;
    const presetSelect = document.getElementById(`preset_select_${suffix}`);
    if (!presetSelect) return;
    
    const presetKey = presetSelect.value;
    const preset = PRESETS[presetKey];
    if (!preset) return;

    const baseValue = preset.base || 0;
    const specificValues = preset.specific || {};

    ABILITY_KEYS.forEach(key => {
        const el = document.getElementById(`${key}_initial_${suffix}`);
        if (el) {
            el.value = specificValues[key] !== undefined ? specificValues[key] : baseValue;
        }
    });

    applyLevelConstraintsAndCalculate(type, tabId); 
}

function populatePresetOptions(type, tabId) {
    const suffix = `${type}_${tabId}`;
    const presetSelect = document.getElementById(`crew_preset_select_${suffix}`);
    if (!presetSelect) return;

    presetSelect.innerHTML = '<option value="NONE" selected>-- ClassPreset --</option>';
    
    Object.keys(COMMON_CREW_ROUTES).forEach(presetName => {
        const routeData = COMMON_CREW_ROUTES[presetName];
        if (!routeData || !routeData.Route) return; 
        
        const routeDisplay = routeData.Route.filter(c => c !== 'NONE').join(' → ');
        const option = document.createElement('option');
        option.value = presetName;
        option.textContent = presetName + ' (' + routeDisplay + ')';
        presetSelect.appendChild(option);
    });
}

function updatePresetButtonState(type, tabId) {
    const suffix = `${type}_${tabId}`;
    const nationSelect = document.getElementById(`auto_nation_select_${suffix}`);
    const presetSelect = document.getElementById(`crew_preset_select_${suffix}`);
    const applyButton = document.getElementById(`apply_autojob_button_${suffix}`); 
    
    if (!nationSelect || !presetSelect || !applyButton) return;
    applyButton.disabled = !(nationSelect.value !== 'NONE' && presetSelect.value !== 'NONE');
}

function applyPresetRoute(type, tabId) {
    const suffix = `${type}_${tabId}`;
    const nationSelect = document.getElementById(`auto_nation_select_${suffix}`);
    const presetSelect = document.getElementById(`crew_preset_select_${suffix}`);
    const statusEl = document.getElementById(`preset_status_${suffix}`);
    
    const nation = nationSelect.value;
    const presetKey = presetSelect.value;
    
    statusEl.textContent = ''; 
    if (nation === 'NONE' || presetKey === 'NONE') {
        statusEl.textContent = 'Need select Nation and ClassPreset';
        return;
    }
    
    const presetData = COMMON_CREW_ROUTES[presetKey];
    const baseRoute = [...presetData.Route]; 
    const overrides = presetData.Overrides[nation] || {}; 
    
    Object.entries(overrides).forEach(([indexStr, crewName]) => {
        const index = parseInt(indexStr); 
        if (index >= 0 && index < 6) baseRoute[index] = crewName;
    });

    let routeAppliedSuccessfully = true;
    const newReclassLevels = [12, 12, 12, 12, 12, 12];
    let previousReclassLevel = 1;

    for (let i = 0; i < 6; i++) {
        const commonCrewName = baseRoute[i]; 
        const selectEl = document.getElementById(`crew_type_${i + 1}_${suffix}`);
        const currentSlotIndex = i + 1; 
        
        if (!selectEl) continue;
        if (commonCrewName === 'NONE') {
            selectEl.value = 'NONE'; 
            if (currentSlotIndex <= 5) filterNextCrewOptions(currentSlotIndex, type, tabId);
            break; 
        }
        
        const targetValue = nation + commonCrewName; 
        const optionExists = Array.from(selectEl.options).some(option => option.value === targetValue);

        if (optionExists) {
            selectEl.value = targetValue;
            const requiredLevel = CREW_OPTIONS.required_level_map[targetValue] || 12;
            let reclassLevel = Math.max(requiredLevel, previousReclassLevel);
            newReclassLevels[i] = reclassLevel;
            previousReclassLevel = reclassLevel;
            if (currentSlotIndex <= 5) filterNextCrewOptions(currentSlotIndex, type, tabId); 
        } else {
            selectEl.value = 'NONE';
            if (i === 0) {
                 statusEl.textContent = `${nation} - (${commonCrewName}) is not found`;
                 routeAppliedSuccessfully = false;
                 for (let j = 1; j <= 6; j++) {
                    const nextEl = document.getElementById(`crew_type_${j}_${suffix}`);
                    if (nextEl) nextEl.value = 'NONE';
                 }
                 filterNextCrewOptions(currentSlotIndex, type, tabId); 
                 break;
            } else {
                 for (let j = i + 1; j < 6; j++) {
                    const nextEl = document.getElementById(`crew_type_${j + 1}_${suffix}`);
                    if (nextEl) nextEl.value = 'NONE';
                 }
                 filterNextCrewOptions(currentSlotIndex, type, tabId); 
                 break;
            }
        }
    }

    if (routeAppliedSuccessfully) {
        let lastAppliedLevel = 11; 
        for(let i = 1; i <= 6; i++) {
            const reclassLvEl = document.getElementById(`reclass_lv_${i}_${suffix}`);
            const crewTypeEl = document.getElementById(`crew_type_${i}_${suffix}`);
            
            if (crewTypeEl && crewTypeEl.value !== 'NONE') {
                const levelToSet = newReclassLevels[i - 1];
                if (reclassLvEl) {
                    reclassLvEl.value = levelToSet;
                    lastAppliedLevel = levelToSet;
                }
            } else if (reclassLvEl) {
                 reclassLvEl.value = lastAppliedLevel + 1;
            }
        }

        const settingLevelEl = document.getElementById(`setting_level_${suffix}`);
        if(settingLevelEl) {
             const minFinalLevel = Math.max(lastAppliedLevel + 1, 12);
             if (parseInt(settingLevelEl.value, 10) < minFinalLevel) settingLevelEl.value = minFinalLevel;
        }

        const existingNationSelect = document.getElementById(`select_nation_${suffix}`);
        if(existingNationSelect) existingNationSelect.value = nation; 
        
        applyLevelConstraintsAndCalculate(type, tabId); 
    } else {
        applyLevelConstraintsAndCalculate(type, tabId);
    }
}

function autoFillCrew(crewType, type, tabId) {
    const inputs = getInputs(type, tabId);
    const suffix = `${type}_${tabId}`;

    fetch('./calculate', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(inputs),
    })
    .then(response => response.json())
    .then(data => {
        const deficitCrew = Number(data.deficit_crew) || 0; 
        const veteranLimit = Number(data.veteran_limit) || 0;
        
        const recruitCrewEl = document.getElementById(`recruit_crew_${suffix}`);
        const expertCrewEl = document.getElementById(`expert_crew_${suffix}`);
        const veteranCrewEl = document.getElementById(`veteran_crew_${suffix}`);

        const currentRecruit = Number(recruitCrewEl?.value) || 0;
        const currentExpert = Number(expertCrewEl?.value) || 0;
        const currentVeteran = Number(veteranCrewEl?.value) || 0;
        const overageAmount = Math.abs(Math.min(0, deficitCrew)); 
        
        let valueToSet = 0;
        let targetEl = null;

        if (crewType === 'recruit') {
            if (deficitCrew > 0) valueToSet = currentRecruit + deficitCrew;
            else if (deficitCrew < 0) valueToSet = Math.max(0, currentRecruit - overageAmount);
            else valueToSet = currentRecruit;
            targetEl = recruitCrewEl;
        } else if (crewType === 'expert') {
            if (deficitCrew > 0) valueToSet = currentExpert + deficitCrew; 
            else if (deficitCrew < 0) valueToSet = Math.max(0, currentExpert - overageAmount);
            else valueToSet = currentExpert;
            targetEl = expertCrewEl;
        } else if (crewType === 'veteran') {
            if (currentVeteran > veteranLimit) valueToSet = veteranLimit;
            else if (deficitCrew > 0) valueToSet = veteranLimit;
            else if (deficitCrew < 0) valueToSet = Math.max(0, currentVeteran - overageAmount);
            else valueToSet = currentVeteran; 
            targetEl = veteranCrewEl;
        }

        if (targetEl) {
            const finalValue = Math.max(0, valueToSet).toString();
            if (targetEl.value !== finalValue) {
                targetEl.value = finalValue;
            }

            if (type === 'sailor') {
                updateSailorTabLabel(type, tabId);
            }

            // Flaskへの送信（再計算）
            sendDataToFlask(type, tabId);
        }
    })
    .catch(error => console.error(`Auto fill ${crewType} error:`, error));
}

/**
 * データをUIに反映させる補助関数
 */
function applyDataToTab(type, tabId, data) {
    const suffix = `${type}_${tabId}`;
    
    if(data.sailorName !== undefined) {
        const nameInput = document.getElementById(`sailor_name_${suffix}`);
        if(nameInput) {
            nameInput.value = data.sailorName;
            updateSailorTabLabel(type, tabId);
        }
    }
    
    document.getElementById(`setting_level_${suffix}`).value = data.setting_level;
    document.getElementById(`recruit_crew_${suffix}`).value = data.recruit_crew;
    document.getElementById(`expert_crew_${suffix}`).value = data.expert_crew;
    document.getElementById(`veteran_crew_${suffix}`).value = data.veteran_crew;
    
    if (type === 'sailor' && data.seaman_crew) {
        document.getElementById(`seaman_crew_${suffix}`).value = data.seaman_crew;
    }

    ABILITY_KEYS.forEach(key => {
        const el = document.getElementById(`${key}_initial_${suffix}`);
        if(el) el.value = data[`${key}_initial`];
    });

    // 転職情報を1段ずつセット
    for (let i = 1; i <= 6; i++) {
        const crewSelect = document.getElementById(`crew_type_${i}_${suffix}`);
        const lvInput = document.getElementById(`reclass_lv_${i}_${suffix}`);
        
        if (crewSelect && data[`crew_type_${i}`]) {
            crewSelect.value = data[`crew_type_${i}`];
            // 選択肢を更新して連鎖させる
            filterNextCrewOptions(i, type, tabId);
        }
        if (lvInput && data[`reclass_lv_${i}`]) {
            lvInput.value = data[`reclass_lv_${i}`];
        }
    }

    if (type === 'sailor') {
        updateSailorTabLabel(type, tabId);
    }

    applyLevelConstraintsAndCalculate(type, tabId);
}

function restrictToNumbersOnly(el, type, tabId) {
    if (!el) return;

    el.addEventListener('keydown', (e) => {
        const allowedKeys = ['Backspace', 'Delete', 'Tab', 'ArrowLeft', 'ArrowRight', 'ArrowUp', 'ArrowDown', 'Enter'];
        if (!/[0-9]/.test(e.key) && !allowedKeys.includes(e.key)) {
            e.preventDefault();
        }
    });

    el.addEventListener('input', () => {
        let val = el.value.replace(/[^0-9]/g, '');
        if (val !== "") {
            let num = parseInt(val);
            if (el.id.includes('setting_level')) {
                if (num < 1) num = 1;
                if (num > 125) num = 125;
            } else {
                if (num < 0) num = 0;
            }
            el.value = num;
        }

        // ★ここが重要：Veteranの人数入力欄だった場合、タブのラベルを更新する
        if (el.id.includes('veteran_crew')) {
            updateSailorTabLabel(type, tabId);
        }

        if (typeof applyLevelConstraintsAndCalculate === 'function') {
            applyLevelConstraintsAndCalculate(type, tabId);
        }
    });
}

function syncSeamanAutoNation(sourceTabId, newValue) {
    for (let i = 1; i <= SEAMAN_FIXED_COUNT; i++) {
        if (i === sourceTabId) continue; // 変更元はスキップ
        
        const targetSuffix = `seaman_${i}`;
        const targetSelect = document.getElementById(`auto_nation_select_${targetSuffix}`);
        
        if (targetSelect && targetSelect.value !== newValue) {
            targetSelect.value = newValue; // Nationを合わせる
            
            // プリセットを「Seaman：」にしてルートを再適用
            const targetPreset = document.getElementById(`crew_preset_select_${targetSuffix}`);
            if (targetPreset) {
                targetPreset.value = "Seaman：";
                updatePresetButtonState('seaman', i);
                applyPresetRoute('seaman', i);
            }
        }
    }
}

/**
 * 現在の状態を収集してJSONファイルとしてダウンロードさせる
 */
function exportToJsonFile() {
    const sidebarData = {
        equip_nation: document.getElementById('equip_nation')?.value || "",
        select_fcs: document.getElementById('select_fcs')?.value || "",
        select_gun: document.getElementById('select_gun')?.value || "",
        select_engine: document.getElementById('select_engine')?.value || "",
        summary_seaman_crew: document.getElementById('summary_seaman_crew')?.value || "NONE"
    };

    const saveData = {
        sailors: [],
        seamans: [],
        sidebar: sidebarData // ここで確実に代入
    };

    // データの収集
    const sailorTabs = document.querySelectorAll('.tab-button[data-type="sailor"]');
    sailorTabs.forEach(tab => {
        const tabId = tab.dataset.tabId;
        const inputs = getInputs('sailor', tabId);
        inputs.sailorName = document.getElementById(`sailor_name_sailor_${tabId}`)?.value || "";
        inputs.isExcluded = tab.classList.contains('excluded-from-summary');
        saveData.sailors.push(inputs);
    });

    for (let i = 1; i <= SEAMAN_FIXED_COUNT; i++) {
        const inputs = getInputs('seaman', i);
        saveData.seamans.push(inputs);
    }

    // --- ファイル名の決定 ---
    const filenameInput = document.getElementById('export_filename');
    let filename = filenameInput ? filenameInput.value.trim() : "";
    
    if (filename === "") {
        // 未入力の場合は現在の仕様（タイムスタンプ付き）
        const timestamp = new Date().toISOString().replace(/[:.]/g, '-').slice(0, 19);
        filename = `nf_simulator_data_${timestamp}`;
    }

    const jsonString = JSON.stringify(saveData, null, 2);
    const blob = new Blob([jsonString], { type: "application/json" });
    const url = URL.createObjectURL(blob);

    const link = document.createElement("a");
    link.href = url;
    link.download = `${filename}.json`; // 決定したファイル名でダウンロード
    link.click();

    URL.revokeObjectURL(url);
    const msg = document.getElementById('save-message');
    msg.textContent = 'ファイルを出力しました。';
    setTimeout(() => msg.textContent = '', 2000);
}

// =========================================================
// 言語共通化モジュール (Japanese/English Unification Logic)
// =========================================================

// 言語判定: 日本語版かどうかを判定 (Check if current mode is JP)
const IS_JP_MODE = !!(COMMON_CREW_ROUTES['艦長：']);

// 翻訳辞書定義 (Dictionary Definition)
const TRANSLATION_MAP = {
    // 国籍 (Nation)
    nations: {
        '米': 'USN', '英': 'RN', '日': 'IJN', '独': 'KM', 
        '仏': 'MN', '蘇': 'SN', '伊': 'RM', '中': 'CN', '無': 'N'
    },
    // 特水 (Special Water)
    sw: { 'あり': 'yes', 'なし': 'no', 'Available': 'yes', 'None': 'no' },
    
    // 兵種サフィックス (Crew Job Suffixes)
    // 日本語名と英語名(共通ID)の対応
    jobs: {
        '一般兵': 'Sailor',
        '兵器兵': 'Armament',
        '技術兵': 'Support',
        '特別兵': 'Special',
        '艦長': 'BO',
        '連射砲兵': 'RelGunner', '連射重砲兵': 'RelHvyGun', '連射巨砲兵': 'RelHugeGun',
        '砲兵': 'Gunner', '重砲兵': 'HvyGun', '巨砲兵': 'HugeGun', '砲兵長': 'ChfGun',
        '命中砲兵': 'AccGunner', '命中重砲兵': 'AccHvyGun', '命中巨砲兵': 'AccHugeGun',
        '2等対空兵': '2ndAAGun', '1等対空兵': '1stAAGun', '対空兵長': 'ChfAAGun',
        '対空兵': 'AAGun', '連射対空兵': 'RpdAAGun', '連射対空兵長': 'ChfRelAAGun',
        '魚雷兵': 'Torpedo', '重魚雷兵': 'HvyTorpedo', 
        '特殊魚雷兵': 'SpcTorpedo', '特殊魚雷兵改': 'SpcTorpedoKai',
        '2等修理兵': '2ndRepair', '1等修理兵': '1stRepair', '修理兵長': 'ChfRepair',
        '2等機関兵': '2ndEngine', '1等機関兵': '1stEngine', '機関兵長': 'ChfEngine',
        '2等水測兵': '2ndSonar', '1等水測兵': '1stSonar', '水測兵長': 'ChfSonar',
        // 英語版の歴史的経緯により「操舵」は"Planes"、「甲板」は"Seaman"としてマッピング
        '2等操舵兵': '2ndPlanes', '1等操舵兵': '1stPlanes', '操舵兵長': 'ChfPlanes',
        'ルーキーP': 'RookiePilot', '偵察P': 'ReconPilot', 'エース偵察': 'AceRecon',
        '戦闘P': 'FighterPilot', 'エース戦闘': 'AceFighter', '戦闘SQ': 'FighterSQLdr',
        '爆撃P': 'DiveBomber', 'エース爆撃': 'AceDB', '爆撃SQ': 'DBSQLdr',
        '雷撃P': 'TorpedoBomber', 'エース雷撃': 'AceTB', '雷撃SQ': 'TBSQLdr',
        '2等甲板兵': '2ndSeaman', '1等甲板兵': '1stSeaman', '甲板兵長': 'ChfSeaman'
    }
};

// --- ヘルパー関数: データを共通形式(英語ID)に変換 ---
function toCommonFormat(localVal, type) {
    if (!localVal || localVal === 'NONE' || localVal === 'No selection' || localVal === '選択なし') return 'NONE';

    if (type === 'nation') {
        // 日本語環境なら辞書で変換、英語環境ならそのまま
        return IS_JP_MODE ? (TRANSLATION_MAP.nations[localVal] || localVal) : localVal;
    }
    if (type === 'sw') {
        return TRANSLATION_MAP.sw[localVal] || 'no';
    }
    if (type === 'crew') {
        // "独一般兵" -> Nation:"独", Job:"一般兵" -> ID:"KM Sailor"
        // 1. 国籍部分を抽出
        let nationKey = "";
        let jobPart = localVal;
        
        if (IS_JP_MODE) {
            // 日本語: "独" + "一般兵"
            const jpNationKeys = Object.keys(TRANSLATION_MAP.nations);
            const match = jpNationKeys.find(n => localVal.startsWith(n));
            if (match) {
                nationKey = TRANSLATION_MAP.nations[match]; // "KM"
                jobPart = localVal.substring(match.length);   // "一般兵"
            }
            const commonJob = TRANSLATION_MAP.jobs[jobPart] || jobPart;
            return nationKey + commonJob; // "KMSailor" (Backend key format)
        } else {
            // 英語環境はすでに共通キーに近いが、念のため
            return localVal; 
        }
    }
    return localVal;
}

// --- ヘルパー関数: 共通形式から現在の言語に変換 ---
function toLocalFormat(commonVal, type) {
    if (!commonVal || commonVal === 'NONE') return 'NONE';

    if (type === 'nation') {
        if (IS_JP_MODE) {
            // Value("USN") -> Key("米") を探す
            return Object.keys(TRANSLATION_MAP.nations).find(k => TRANSLATION_MAP.nations[k] === commonVal) || commonVal;
        }
        return commonVal;
    }
    if (type === 'sw') {
        if (IS_JP_MODE) return (commonVal === 'yes') ? 'あり' : 'なし';
        return (commonVal === 'yes') ? 'Available' : 'None'; // Or specific EN value
    }
    if (type === 'crew') {
        // "KMSailor" -> Find Nation "KM", Job "Sailor" -> Convert to Local
        // 国籍コード(USN, RN...)で始まるかチェック
        const enNationCodes = Object.values(TRANSLATION_MAP.nations); // ['USN', 'RN', ...]
        // 長い順にソートしてマッチング（NとUSNの誤爆防止）
        enNationCodes.sort((a,b) => b.length - a.length);
        
        const code = enNationCodes.find(c => commonVal.startsWith(c));
        if (code) {
            const jobCommon = commonVal.substring(code.length); // "Sailor"
            
            if (IS_JP_MODE) {
                // "KM" -> "独", "Sailor" -> "一般兵"
                const jpNation = Object.keys(TRANSLATION_MAP.nations).find(k => TRANSLATION_MAP.nations[k] === code) || code;
                const jpJob = Object.keys(TRANSLATION_MAP.jobs).find(k => TRANSLATION_MAP.jobs[k] === jobCommon) || jobCommon;
                return jpNation + jpJob;
            } else {
                // 英語版: そのまま "USNSailor" 等でOK
                return commonVal;
            }
        }
        return commonVal;
    }
    return commonVal;
}

// =========================================================
// データ保存・読込 機能拡張
// =========================================================

/**
 * ランダムな文字列を生成 (ID用)
 */
function generateRandomString(length) {
    const chars = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789';
    let result = '';
    for (let i = 0; i < length; i++) {
        result += chars.charAt(Math.floor(Math.random() * chars.length));
    }
    return result;
}

/**
 * 保存処理 (ローカルDL + サーバー保存)
 */
function exportToJsonFile() {
    const sidebarData = {
        equip_nation: toCommonFormat(document.getElementById('equip_nation')?.value || "", 'nation'),
        select_fcs: document.getElementById('select_fcs')?.value || "",
        select_gun: document.getElementById('select_gun')?.value || "",
        select_engine: document.getElementById('select_engine')?.value || "",
        summary_seaman_crew: document.getElementById('summary_seaman_crew')?.value || "NONE"
    };

    const saveData = {
        version: "2.1",
        instance_name: document.getElementById('calculator_instance_name')?.value || "",
        sailors: [],
        seamans: [],
        sidebar: sidebarData
    };

    // データの収集 (既存ロジック)
    const sailorTabs = document.querySelectorAll('.tab-button[data-type="sailor"]');
    sailorTabs.forEach(tab => {
        const tabId = tab.dataset.tabId;
        const inputs = getInputs('sailor', tabId);
        inputs.select_nation = toCommonFormat(inputs.select_nation, 'nation');
        inputs.special_water = toCommonFormat(inputs.special_water, 'sw');
        for(let i=1; i<=6; i++) {
            inputs[`crew_type_${i}`] = toCommonFormat(inputs[`crew_type_${i}`], 'crew');
        }
        inputs.sailorName = document.getElementById(`sailor_name_sailor_${tabId}`)?.value || "";
        inputs.isExcluded = tab.classList.contains('excluded-from-summary');
        saveData.sailors.push(inputs);
    });

    for (let i = 1; i <= SEAMAN_FIXED_COUNT; i++) {
        const inputs = getInputs('seaman', i);
        inputs.select_nation = toCommonFormat(inputs.select_nation, 'nation');
        for(let i=1; i<=6; i++) {
            inputs[`crew_type_${i}`] = toCommonFormat(inputs[`crew_type_${i}`], 'crew');
        }
        saveData.seamans.push(inputs);
    }

    // --- ファイル名の生成 ---
    const filenameInput = document.getElementById('export_filename');
    let baseName = filenameInput ? filenameInput.value.trim() : "";
    if (baseName === "") {
        baseName = "nf_data";
    }

    // ランダムな文字列(ID)を生成して付与
    const randomId = generateRandomString(8); // 8文字のランダムID
    const finalFilename = `${baseName}_${randomId}.json`;

    // 1. ローカルダウンロード
    const jsonString = JSON.stringify(saveData, null, 2);
    const blob = new Blob([jsonString], { type: "application/json" });
    const url = URL.createObjectURL(blob);
    const link = document.createElement("a");
    link.href = url;
    link.download = finalFilename;
    link.click();
    URL.revokeObjectURL(url);

    // 2. サーバーへ保存
    fetch('./save_json', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ 
            filename: finalFilename, 
            content: saveData 
        })
    })
    .then(response => response.json())
    .then(data => {
        const msg = document.getElementById('save-message');
        if (msg) {
            // IDをユーザーに通知
            const successText = IS_JP_MODE ? 
                `保存完了 ID: ${randomId}` : 
                `Saved. ID: ${randomId}`;
            msg.textContent = successText;
            msg.style.color = "blue";
            
            // ID入力欄にも自動で入れておく（利便性のため）
            document.getElementById('import_id').value = randomId;
        }
    })
    .catch(err => {
        console.error('Server save error:', err);
        const msg = document.getElementById('save-message');
        if (msg) {
            msg.textContent = IS_JP_MODE ? 'サーバー保存失敗(ローカルのみ)' : 'Server save failed';
            msg.style.color = "red";
        }
    });
}

/**
 * 読込ボタンクリック時の分岐処理
 */
function handleImportClick() {
    const id = document.getElementById('import_id')?.value.trim();
    if (id) {
        fetch(`./load_json?id=${id}`)
            .then(res => res.ok ? res.json() : Promise.reject())
            .then(data => processImportData(data)) // Handle async promise
            .catch(() => alert(IS_JP_MODE ? 'IDが見つかりません' : 'ID not found'));
    } else {
        document.getElementById('import_file').click();
    }
}

/**
 * サーバーからのJSON読み込み
 */
function importFromServer(targetId) {
    fetch(`./load_json?id=${targetId}`)
    .then(response => {
        if (!response.ok) {
            throw new Error('File not found or server error');
        }
        return response.json();
    })
    .then(data => {
        // 既存のデータ復元ロジックを再利用
        // importFromJsonFile 内の処理と共通化するため、疑似イベントオブジェクトを作成するか
        // ロジック部分を関数に切り出すのがベストですが、ここでは直接データ処理を呼びます
        processImportData(data); 
    })
    .catch(err => {
        alert(IS_JP_MODE ? `ID "${targetId}" が見つかりませんでした。` : `ID "${targetId}" not found.`);
        console.error(err);
    });
}

/**
 * 共通データ復元処理 (importFromJsonFile からロジックを分離)
 */
async function processImportData(data) {
    if (!confirm(IS_JP_MODE ? '上書きしますか？' : 'Overwrite?')) return;

    // --- 修正1: 画面全体を覆うローディング表示を作成 ---
    const overlay = document.createElement('div');
    overlay.id = 'loading-overlay';
    // スタイルを直接指定（HTML/CSSファイルの変更を不要にするため）
    overlay.style.cssText = `
        position: fixed;
        top: 0;
        left: 0;
        width: 100%;
        height: 100%;
        background-color: rgba(255, 255, 255, 0.95);
        z-index: 99999;
        display: flex;
        flex-direction: column;
        align-items: center;
        justify-content: center;
        font-size: 20px;
        font-weight: bold;
        color: #333;
    `;
    overlay.innerHTML = `<div>${IS_JP_MODE ? 'データを読み込んでいます...' : 'Loading data...'}</div><div style="font-size:14px; margin-top:10px; color:#666;">Please wait...</div>`;
    document.body.appendChild(overlay);

    // オーバーレイの描画を確実に行わせるための極短い待機
    await new Promise(resolve => requestAnimationFrame(() => setTimeout(resolve, 10)));

    const nameInput = document.getElementById('calculator_instance_name');
    if (nameInput) {
        nameInput.value = data.instance_name || "";
    }

    try {
        // --- 既存のリセット処理 ---
        const header = document.getElementById('header-sailor');
        const container = document.getElementById('container-sailor');
        
        if (header) header.querySelectorAll('.tab-button').forEach(b => b.remove());
        if (container) container.innerHTML = '';
        
        tabCounters.sailor = 0;
        Object.keys(SAILOR_RAW_CACHE).forEach(k => delete SAILOR_RAW_CACHE[k]);

        // --- サイドバー設定のロード ---
        if (data.sidebar) {
            const s = data.sidebar;
            const set = (id, v) => { const el = document.getElementById(id); if (el) el.value = v; };
            set('equip_nation', toLocalFormat(s.equip_nation, 'nation'));
            if (typeof filterAllEquipment === "function") filterAllEquipment();
            set('select_fcs', s.select_fcs);
            set('select_gun', s.select_gun);
            set('select_engine', s.select_engine);
            set('summary_seaman_crew', s.summary_seaman_crew);
            if (typeof updateEquipDisplay === "function") updateEquipDisplay();
        }

        // --- 水兵タブのロード（非同期ループ） ---
        if (data.sailors && Array.isArray(data.sailors)) {
            for (const d of data.sailors) {
                createNewTab('sailor');
                const id = tabCounters.sailor;
                
                // DOM生成待ち (ここでのチラつきはオーバーレイの下で行われるため見えなくなります)
                await new Promise(resolve => setTimeout(resolve, 50));

                d.select_nation = toLocalFormat(d.select_nation, 'nation');
                d.special_water = toLocalFormat(d.special_water, 'sw');
                for (let i = 1; i <= 6; i++) {
                    d[`crew_type_${i}`] = toLocalFormat(d[`crew_type_${i}`], 'crew');
                }

                applyDataToTab('sailor', id, d);

                if (d.isExcluded) {
                    const btn = document.querySelector(`.tab-button[data-tab-id="${id}"]`);
                    if (btn) btn.classList.add('excluded-from-summary');
                }
            }
        }

        // --- 甲板兵のロード ---
        if (data.seamans && Array.isArray(data.seamans)) {
            for (const [index, d] of data.seamans.entries()) {
                d.select_nation = toLocalFormat(d.select_nation, 'nation');
                for (let k = 1; k <= 6; k++) {
                    d[`crew_type_${k}`] = toLocalFormat(d[`crew_type_${k}`], 'crew');
                }
                applyDataToTab('seaman', index + 1, d);
            }
        }

        updateSummaryDisplay();
        
        const msg = document.getElementById('save-message');
        if (msg) {
            msg.textContent = IS_JP_MODE ? '読み込み完了' : 'Loaded';
            msg.style.color = "green";
            setTimeout(() => msg.textContent = '', 3000);
        }

    } catch (e) {
        console.error("Import Error:", e);
        alert(IS_JP_MODE ? '読み込み中にエラーが発生しました' : 'Error during import');
    } finally {
        // --- 修正2: 処理完了（またはエラー）時にオーバーレイを削除 ---
        if (document.body.contains(overlay)) {
            document.body.removeChild(overlay);
        }
    }
}

/**
 * 既存の importFromJsonFile を修正して processImportData を使うように変更
 */
function importFromJsonFile(e) {
    const file = e.target.files[0];
    if (!file) return;
    const r = new FileReader();
    r.onload = (ev) => {
        try { 
            const json = JSON.parse(ev.target.result);
            processImportData(json); // Call async function
        }
        catch (err) { 
            console.error(err);
            alert('File Error'); 
        }
        e.target.value = '';
    };
    r.readAsText(file);
}