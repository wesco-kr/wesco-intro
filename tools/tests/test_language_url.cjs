// node tools/tests/test_language_url.cjs i18n.js
// Each language has its own static home (/, /en/, /zh-cn/, /ja/, /vi/). The page language comes
// from <html data-lang> only (never from saved/browser preferences), and language buttons go to the
// static home while keeping attribution parameters and the slide hash. Old ?lang=xx links are
// redirected by the inline script in index.html <head>, tested at the bottom.
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const assert = require('node:assert/strict');
const source = fs.readFileSync(process.argv[2] || path.join(__dirname, '../../i18n.js'), 'utf8');
const slice = (from, to) => source.slice(source.indexOf(from), source.indexOf(to));
const getInitial = slice('  function getInitialLang()', '  // Static home of a language');
const homeUrl = slice('  // Static home of a language', '  // 261003');
const HOMES = {ko: '/', en: '/en/', cn: '/zh-cn/', jp: '/ja/', vn: '/vi/'};
let cases = 0;

function run(code, {dataLang = null, scriptSrc = 'https://intro.wesco.works/i18n.js?v=3', search = '', saved = null} = {}) {
  const context = {URL, URLSearchParams, location: {href: 'https://intro.wesco.works/', search},
    navigator: {language: 'en-US'}, localStorage: {getItem() { return saved; }},
    document: {currentScript: scriptSrc ? {src: scriptSrc} : null,
      documentElement: {getAttribute: k => (k === 'data-lang' ? dataLang : null)}}};
  const prelude = "const SUPPORTED=['ko','en','cn','jp','vn']; const DEFAULT_LANG='ko';"
    + "const HOME_DIR={ko:'',en:'en/',cn:'zh-cn/',jp:'ja/',vn:'vi/'};"
    + "const SITE_ROOT=new URL('./', document.currentScript.src).href;";
  return vm.runInNewContext(prelude + getInitial + homeUrl + code, context);
}

// Page language is fixed by the page, regardless of query, saved choice or browser language.
for (const dataLang of [null, 'en', 'cn', 'jp', 'vn', 'xx']) {
  for (const search of ['', '?lang=en', '?lang=jp', '?lang=invalid']) {
    for (const saved of ['ko', 'en', 'cn', null]) {
      const expected = ['en', 'cn', 'jp', 'vn'].includes(dataLang) ? dataLang : 'ko';
      assert.equal(run('getInitialLang();', {dataLang, search, saved}), expected);
      cases++;
    }
  }
}

// Language buttons: same target from the root and from a language directory; s= and #slide survive, lang= is dropped.
for (const from of ['https://intro.wesco.works/', 'https://intro.wesco.works/en/', 'https://intro.wesco.works/zh-cn/']) {
  for (const [lang, home] of Object.entries(HOMES)) {
    const src = new URL('../i18n.js?v=3', from.endsWith('works/') ? from + 'x/' : from).href;
    const out = new URL(run(`homeUrl(${JSON.stringify(lang)}, ${JSON.stringify(from + '?s=blog&lang=en#p9')});`, {scriptSrc: src}));
    assert.equal(out.origin + out.pathname, 'https://intro.wesco.works' + home);
    assert.equal(out.searchParams.get('s'), 'blog');
    assert.equal(out.searchParams.get('lang'), null);
    assert.equal(out.hash, '#p9');
    cases++;
  }
}

// Old ?lang=xx links: the inline redirect in index.html (R='') and generated pages (R='../').
const root = path.join(__dirname, '../..');
for (const [file, pageLang, base] of [['index.html', 'ko', 'https://intro.wesco.works/'],
  ['en/index.html', 'en', 'https://intro.wesco.works/en/'], ['ja/index.html', 'jp', 'https://intro.wesco.works/ja/']]) {
  const html = fs.readFileSync(path.join(root, file), 'utf8');
  const script = html.match(/<script>(\/\* old \?lang=xx links[\s\S]*?)<\/script>/)[1];
  for (const [query, expected] of [['?lang=en', '/en/'], ['?s=blog&lang=cn#p9', '/zh-cn/?s=blog#p9'],
    ['?lang=jp', '/ja/'], ['?lang=vn&s=x', '/vi/?s=x'], ['?lang=ko', '/'], ['?lang=xx', null], ['', null]]) {
    const url = new URL(query, base);
    let target = null;
    vm.runInNewContext(script, {URLSearchParams, location: {search: url.search, hash: url.hash,
      replace(u) { target = new URL(u, url).href.replace('https://intro.wesco.works', ''); }},
      document: {documentElement: {getAttribute: k => (k === 'data-lang' && pageLang !== 'ko' ? pageLang : null)}}});
    const own = HOMES[new URLSearchParams(url.search).get('lang')] === new URL(base).pathname;
    assert.equal(target, own ? null : expected, `${file} ${query}`);
    cases++;
  }
}
console.log(`PASS: page language, language buttons and old ?lang= redirects (${cases} cases)`);
