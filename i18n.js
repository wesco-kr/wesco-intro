/**
 * WESCO 사업소개 i18n
 * - Loads i18n/<lang>.json
 * - Replaces text in elements with [data-i18n="key"]
 * - For elements with [data-i18n-attr="content"|"placeholder"|"alt"|...],
 *   updates that attribute instead of textContent
 * - Persists choice in localStorage
 * - Updates <html lang> + <meta name="description">
 * - Each language has its own static home (/, /en/, /zh-cn/, /ja/, /vi/) pre-rendered by
 *   tools/build_home_pages.py; language buttons navigate there (old ?lang=xx links are
 *   redirected by the small script in index.html <head>).
 */
(function () {
  const SUPPORTED = ['ko', 'en', 'cn', 'jp', 'vn'];
  const DEFAULT_LANG = 'ko';
  const STORAGE_KEY = 'wesco-intro-lang';
  const dicts = {}; // cache: { ko: {...}, en: {...}, ... }
  const HOME_DIR = { ko: '', en: 'en/', cn: 'zh-cn/', jp: 'ja/', vn: 'vi/' };
  // Site root = folder of this script, so dictionaries and homes resolve from / and /en/ alike.
  const SITE_ROOT = (document.currentScript && document.currentScript.src)
    ? new URL('./', document.currentScript.src).href : new URL('./', location.href).href;

  // Generated homes embed their dictionary (window.__dict) before this script runs.
  const embedded = document.documentElement.getAttribute('data-lang');
  if (embedded && window.__dict) dicts[embedded] = window.__dict;

  function getInitialLang() {
    // Each URL has a stable language: generated homes carry <html data-lang>, the root is Korean.
    const pageLang = document.documentElement.getAttribute('data-lang');
    if (pageLang && SUPPORTED.includes(pageLang)) return pageLang;
    return DEFAULT_LANG;
  }

  // Static home of a language, keeping attribution parameters (minus lang) and the slide hash.
  function homeUrl(lang, currentHref) {
    const cur = new URL(currentHref);
    const target = new URL(HOME_DIR[lang], SITE_ROOT);
    cur.searchParams.delete('lang');
    target.search = cur.search;
    target.hash = cur.hash;
    return target.href;
  }

  // 261003: Noto Sans KR 에 없는 간체자·일본 한자는 기기 글꼴(아이폰 PingFang 등)로 대체돼 글자가 커지고
  // 판형(1120×720) 밖으로 넘쳤다. 중·일문은 전용 글꼴을 받아 기기와 무관하게 같은 폭으로 그린다.
  const CJK_FONT = { cn: 'Noto+Sans+SC', jp: 'Noto+Sans+JP' };
  function loadCjkFont(lang) {
    const fam = CJK_FONT[lang];
    if (!fam || document.getElementById('font-' + lang)) return;
    const l = document.createElement('link');
    l.id = 'font-' + lang;
    l.rel = 'stylesheet';
    l.href = `https://fonts.googleapis.com/css2?family=${fam}:wght@400;500;700;900&display=swap`;
    document.head.appendChild(l);
  }

  async function loadDict(lang) {
    if (dicts[lang]) return dicts[lang];
    try {
      const res = await fetch(`${SITE_ROOT}i18n/${lang}.json?v=${Date.now()}`);
      if (!res.ok) throw new Error(`HTTP ${res.status}`);
      const data = await res.json();
      dicts[lang] = data;
      return data;
    } catch (e) {
      console.warn(`[i18n] Failed to load ${lang}.json:`, e);
      return null;
    }
  }

  // Void elements that cannot have text content
  const VOID_TAGS = new Set(['br', 'hr', 'img', 'input', 'meta', 'link', 'area', 'base', 'col', 'embed', 'param', 'source', 'track', 'wbr']);

  function applyDict(dict, lang) {
    if (!dict) return;
    // Element text + attribute replacement
    document.querySelectorAll('[data-i18n]').forEach((el) => {
      const key = el.getAttribute('data-i18n');
      const val = dict[key];
      if (val == null) return; // missing translation: keep current text
      const attrName = el.getAttribute('data-i18n-attr');
      if (attrName) {
        el.setAttribute(attrName, val);
      } else if (el.hasAttribute('data-i18n-html')) {
        // 표지 h1 처럼 <br>/<em> 이 섞인 문장 — 사전 값을 HTML 로 그대로 넣는다 (사전은 우리 파일뿐이므로 안전)
        el.innerHTML = val;
      } else if (VOID_TAGS.has(el.tagName.toLowerCase())) {
        // Skip void elements (br, hr, etc.) — they cannot hold text
        return;
      } else {
        // Preserve child nodes that aren't text? Most data-i18n elements are leaf-like.
        // If element has child elements, only replace the first/last text node.
        if (el.children.length === 0) {
          el.textContent = val;
        } else {
          // Replace ONLY the first non-empty direct text-node child.
          // Other text nodes (tails after inline children) are handled by their own data-i18n keys.
          let replaced = false;
          for (const node of Array.from(el.childNodes)) {
            if (node.nodeType === Node.TEXT_NODE && node.textContent.trim()) {
              node.textContent = val;
              replaced = true;
              break;
            }
          }
          if (!replaced) {
            // Fallback: prepend text node
            el.insertBefore(document.createTextNode(val), el.firstChild);
          }
        }
      }
    });

    // 링크 주소가 언어마다 다른 항목(상단 메뉴 등)
    document.querySelectorAll('[data-i18n-href]').forEach((el) => {
      const val = dict[el.getAttribute('data-i18n-href')];
      if (val) el.setAttribute('href', val);
    });

    // Update <html lang>
    document.documentElement.lang = lang === 'cn' ? 'zh' : (lang === 'jp' ? 'ja' : (lang === 'vn' ? 'vi' : lang));
    loadCjkFont(lang);

    // Toggle UI state
    document.querySelectorAll('[data-lang-btn]').forEach((btn) => {
      btn.classList.toggle('active', btn.getAttribute('data-lang-btn') === lang);
    });

    // 스크립트가 동적으로 만드는 문구(이펙트 버튼 등)를 위해 사전을 공개하고 알린다
    window.__dict = dict;
    document.dispatchEvent(new CustomEvent('wesco:i18n', { detail: { lang } }));
  }

  async function setLang(lang) {
    if (!SUPPORTED.includes(lang)) return;
    const dict = await loadDict(lang);
    if (!dict) return;
    applyDict(dict, lang);
    try { localStorage.setItem(STORAGE_KEY, lang); } catch (_) {}
  }

  // Expose for buttons / debugging
  window.WescoI18n = { setLang, getInitialLang, homeUrl, SUPPORTED };

  // Init on DOM ready
  function init() {
    // Wire up language toggle buttons
    document.querySelectorAll('[data-lang-btn]').forEach((btn) => {
      btn.addEventListener('click', (e) => {
        e.preventDefault();
        const lang = btn.getAttribute('data-lang-btn');
        if (!SUPPORTED.includes(lang) || lang === getInitialLang()) return;
        try { localStorage.setItem(STORAGE_KEY, lang); } catch (_) {}
        location.href = homeUrl(lang, location.href);
      });
    });

    // Page text is pre-rendered; non-ko pages still load their dictionary for script-made labels (window.__dict)
    const initial = getInitialLang();
    if (initial !== 'ko') {
      setLang(initial);
    } else {
      // Mark KO active
      document.querySelectorAll('[data-lang-btn="ko"]').forEach((b) => b.classList.add('active'));
    }
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
