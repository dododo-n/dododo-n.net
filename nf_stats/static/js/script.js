/**
 * ID検索と部分一致サジェスト機能のための共通JavaScript
 * ----------------------------------------------------
 */

// 既存のリクエストをキャンセルするためのコントローラー
let currentAbortController; 

/**
 * ID検索を実行し、詳細ページへ遷移する
 * @param {string} accountName - 検索するアカウント名 (省略時は入力フィールドの値を使用)
 */
function searchId(accountName = null) {
    const searchInput = document.getElementById('id-search-input');
    const errorMessage = document.getElementById('search-error-message');
    // 引数が優先。なければ入力フィールドの値を使用。
    const accountToSearch = accountName || searchInput.value.trim(); 
    
    errorMessage.textContent = '';
    
    if (!accountToSearch) {
        errorMessage.textContent = 'アカウント名を入力してください。';
        return;
    }

    // 候補リストを閉じる
    const suggestionsContainer = document.getElementById('suggestions-container');
    if (suggestionsContainer) {
        suggestionsContainer.innerHTML = '';
    }

    // 現在のページが /id_detail/... の形式かどうかをチェック
    const pathSegments = window.location.pathname.split('/').filter(segment => segment.length > 0);
    const isDetailPage = pathSegments.includes('id_detail');

    let targetUrl;
    if (isDetailPage) {
        // ID詳細ページからの遷移の場合、相対パスは './account_name' または '../id_detail/account_name'
        // 現在の URL 構造を考慮し、ID詳細ページでは ID の部分を置き換えるために直接遷移させる
        // ただし、/nf_stats/ の階層を考慮すると、'/id_detail/...' の形式が最も安全。
        // ここでは、現在のパスの直下の相対パスで遷移させることを想定します。
        // Flask のルートは '/id_detail/<account_name>' なので、'./' で現在の ID の部分が置き換えられる。
        targetUrl = `./${encodeURIComponent(accountToSearch)}`;
    } else {
        // ranking_viewer や weekly_stats からの遷移の場合
        // パスを正しく設定するため、ルートからの相対パスまたは現在の場所からの相対パスを使用
        // HTMLファイルのリンクが `./id_detail/` を想定しているため、それを使用
        targetUrl = `./id_detail/${encodeURIComponent(accountToSearch)}`;
    }
    
    // ウィンドウを新しいURLに遷移させる
    window.location.href = targetUrl;
}

/**
 * 部分一致検索のサジェストリストを表示する
 */
function showSuggestions() {
    const input = document.getElementById('id-search-input');
    const query = input.value.trim();
    const suggestionsContainer = document.getElementById('suggestions-container');
    
    if (!suggestionsContainer) return; // コンテナがない場合は何もしない
    
    if (!query || query.length < 2) { // 2文字以上で検索開始
        suggestionsContainer.innerHTML = '';
        return;
    }
    
    // 既存のリクエストをキャンセル
    if (currentAbortController) {
        currentAbortController.abort();
    }
    currentAbortController = new AbortController();
    const signal = currentAbortController.signal;

    // 現在のページが /id_detail/ の階層にある場合、エンドポイントへのパスは '../search_ids'
    const isDetailPage = window.location.pathname.split('/').filter(segment => segment.length > 0).includes('id_detail');
    const apiPath = isDetailPage ? `../search_ids?q=${encodeURIComponent(query)}` : `./search_ids?q=${encodeURIComponent(query)}`;

    fetch(apiPath, { signal })
        .then(response => {
            if (!response.ok) {
                throw new Error('Failed to fetch suggestions');
            }
            return response.json();
        })
        .then(ids => {
            suggestionsContainer.innerHTML = '';
            if (ids.length > 0) {
                const ul = document.createElement('ul');
                ul.classList.add('suggestions-list');
                
                ids.forEach(id => {
                    const li = document.createElement('li');
                    li.textContent = id;
                    // クリックで入力フィールドを更新し、詳細ページへ遷移
                    li.onclick = () => {
                        input.value = id;
                        searchId(id); 
                    };
                    ul.appendChild(li);
                });
                suggestionsContainer.appendChild(ul);
            }
        })
        .catch(error => {
            // AbortErrorは意図的なキャンセルなので無視する
            if (error.name !== 'AbortError') {
                console.error('Error fetching suggestions:', error);
                suggestionsContainer.innerHTML = '';
            }
        });
}

/**
 * 検索入力以外をクリックしたときに候補リストを閉じるイベントリスナーを設定する
 */
document.addEventListener('DOMContentLoaded', function() {
    document.addEventListener('click', function(event) {
        const searchContainer = document.querySelector('.search-container');
        const suggestionsContainer = document.getElementById('suggestions-container');
        if (searchContainer && suggestionsContainer && !searchContainer.contains(event.target)) {
             suggestionsContainer.innerHTML = '';
        }
    });
});