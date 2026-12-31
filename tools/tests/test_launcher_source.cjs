const {test} = require('node:test');
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const code = fs.readFileSync(path.join(__dirname, '../../launcher.js'), 'utf8');
const sites = JSON.parse(fs.readFileSync(path.join(__dirname, '../../sites.json'), 'utf8'));
const contacts = sites.groups.flatMap(g => g.items).filter(i => ['inquiry','catalog'].includes(i.id));
function launcher(url, lang='ko') {
  const window = {};
  const context = {window, URL, location:new URL(url), document:{currentScript:null, documentElement:{lang}, body:null, addEventListener(){}},
    fetch:async()=>({ok:true,json:async()=>sites})};
  vm.runInNewContext(code,context);
  return window.WescoLauncher;
}
test('actual inquiry/catalogue routes identify their source section in each language',()=>{
  assert.equal(contacts.length,2);
  for (const [url, source] of [
    ['https://intro.wesco.works/?lang=en#p9','launcher_intro'],
    ['https://intro.wesco.works/blog/semiconductor-fab-voltage-sag/','launcher_blog'],
    ['https://intro.wesco.works/blog/en/','launcher_blog'],
    ['https://intro.wesco.works/videos/single-phase-installation/','launcher_videos'],
    ['https://intro.wesco.works/en/videos/tsp-demo/','launcher_videos'],
    ...['zh-cn','zh-tw','ja','vi'].map(l => [`https://intro.wesco.works/${l}/videos/single-phase-installation/`, 'launcher_videos']),
    ['https://intro.wesco.works/videos/#zh-TW','launcher_videos'],
    ['https://other.example/','site_launcher']]) {
    for (const [lang, destination] of [['ko','ko'],['en','en'],['zh-CN','cn'],['ja','jp'],['vi','vn']]) {
      for(const item of contacts) {
        const out=new URL(launcher(url,lang).href(item.href));
        assert.equal(out.origin,'https://tsp.wesco.works');
        assert.equal(out.pathname,`/${destination}/`);
        assert.equal(out.searchParams.get('s'),source);
        assert.equal(out.hash,new URL(item.href.replace('{tsp}','ko')).hash);
      }
    }
  }
});
test('TSP source survives launcher navigation; invalid or absent source identifies only the menu',()=>{
  for(const source of ['video_single_phase_ko','A'.repeat(40),'nav_blog','', 'bad value', 'a'.repeat(41)]) {
    for(const item of contacts) {
      const out=new URL(launcher('https://tsp.wesco.works/en/?s='+encodeURIComponent(source),'zh-CN').href(item.href));
      assert.equal(out.searchParams.get('s'),/^[a-z0-9_-]{1,40}$/i.test(source)?source:'launcher_tsp');
      assert.equal(out.pathname,'/cn/');
    }
  }
});
test('only contact destinations change; explicit attribution and query/hash survive',()=>{
  const L=launcher('https://intro.wesco.works/videos/');
  for(const input of ['/blog/', 'https://example.com/ko/#contact', 'https://tsp.wesco.works.evil.example/ko/#contact',
    'http://tsp.wesco.works/ko/#contact','https://tsp.wesco.works/ko/','https://tsp.wesco.works/ko/#other']) assert.equal(L.href(input),input);
  const explicit='https://tsp.wesco.works/en/?s=video_single_phase_en&view=compact#contact';
  assert.equal(L.href(explicit),explicit);
  const added=new URL(L.href('https://tsp.wesco.works/en/?view=compact#catalog'));
  assert.equal(added.searchParams.get('view'),'compact');
  assert.equal(added.searchParams.get('s'),'launcher_videos');
  assert.equal(added.hash,'#catalog');
  assert.equal(new URL(launcher('https://tsp.wesco.works.evil.example/?s=spoof').href(contacts[0].href)).searchParams.get('s'),'site_launcher');
});
test('company profile entry opens the static home of the current language',()=>{
  const intro=sites.groups.flatMap(g=>g.items).find(i=>i.id==='intro');
  for (const [lang, home] of [['ko','/'],['en','/en/'],['zh','/zh-cn/'],['ja','/ja/'],['vi','/vi/']]) {
    for (const url of ['https://intro.wesco.works/blog/en/','https://tsp.wesco.works/en/','https://intro.wesco.works'+home]) {
      assert.equal(launcher(url,lang).href(intro.href),'https://intro.wesco.works'+home);
    }
  }
  assert.equal(launcher('https://intro.wesco.works/','en').href('https://intro.wesco.works/blog/'),'https://intro.wesco.works/blog/');
});
// 261227: tsp.wesco.works/ now redirects to the profile with the QR tag, so the profile must hand it on.
test('a valid entry tag on the profile wins over the menu label; invalid tags fall back',()=>{
  for (const [url, expected] of [
    ['https://intro.wesco.works/?s=banner','banner'],
    ['https://intro.wesco.works/en/?s=Video_TSP-Demo_ko#p9','Video_TSP-Demo_ko'],
    ['https://intro.wesco.works/blog/?s=newsletter_2612','newsletter_2612'],
    ['https://intro.wesco.works/?s=bad%20tag','launcher_intro'],
    ['https://intro.wesco.works/?s=','launcher_intro'],
    ['https://intro.wesco.works/?s='+'a'.repeat(41),'launcher_intro'],
    ['https://other.example/?s=banner','site_launcher']]) {
    for (const item of contacts) {
      assert.equal(new URL(launcher(url,'en').href(item.href)).searchParams.get('s'),expected,url);
    }
  }
});
test('Japanese readers go to the Japanese form; no language needs a back parameter from the profile',()=>{
  for (const item of contacts) {
    const ja=new URL(launcher('https://intro.wesco.works/ja/?s=card','ja').href(item.href));
    assert.equal(ja.pathname,'/jp/');
    assert.equal(ja.searchParams.has('back'),false);
    assert.equal(ja.searchParams.get('s'),'card');
    for (const lang of ['ko','en','zh-CN','vi']) {
      assert.equal(new URL(launcher('https://intro.wesco.works/',lang).href(item.href)).searchParams.has('back'),false);
    }
  }
});
test('profile buttons: the entry tag replaces nav_intro/intro_catalog in every language home, and survives i18n re-apply',()=>{
  const root=path.join(__dirname,'../..');
  for (const file of ['index.html','en/index.html','zh-cn/index.html','ja/index.html','vi/index.html']) {
    const html=fs.readFileSync(path.join(root,file),'utf8');
    const script=html.match(/<script>(\/\* entry tag:[\s\S]*?)<\/script>/)[1];
    const authored=[...html.matchAll(/<a\b[^>]*href="(https:\/\/tsp\.wesco\.works\/[^"]*)"[^>]*data-i18n-href=/g)].map(m=>m[1].replace(/&amp;/g,'&'));
    assert.equal(authored.length,3,file);
    const run=(search)=>{
      const anchors=[...authored,'https://tsp.wesco.works/ko/privacy/','https://tsp.wesco.works.evil.example/ko/'].map(href=>{
        const a={href,getAttribute:()=>a.href,setAttribute:(k,v)=>{a.href=v}}; return a;});
      const listeners={};
      vm.runInNewContext(script,{URL,URLSearchParams,location:{search},
        document:{querySelectorAll:()=>anchors,addEventListener:(e,h)=>{listeners[e]=h}}});
      return {anchors,listeners};
    };
    const tagged=run('?s=banner');
    for (const [i,a] of tagged.anchors.slice(0,3).entries()) {
      const u=new URL(a.href), before=new URL(authored[i]);
      assert.equal(u.searchParams.get('s'),'banner',file);
      assert.equal(u.pathname,before.pathname); assert.equal(u.hash,before.hash);
      assert.equal(u.searchParams.get('back'),before.searchParams.get('back'));
    }
    assert.equal(tagged.anchors[3].href,'https://tsp.wesco.works/ko/privacy/');
    assert.equal(tagged.anchors[4].href,'https://tsp.wesco.works.evil.example/ko/');
    // i18n.js rewrites the hrefs from the dictionary, then announces it: the tag must be put back
    tagged.anchors[0].href=authored[0];
    tagged.listeners['wesco:i18n']();
    assert.equal(new URL(tagged.anchors[0].href).searchParams.get('s'),'banner');
    for (const search of ['','?s=','?s=bad%20tag','?s='+'a'.repeat(41),'?lang=en']) {
      const plain=run(search);
      assert.deepEqual(plain.anchors.slice(0,3).map(a=>a.href),authored,file+search);
      assert.deepEqual(Object.keys(plain.listeners),[]);
    }
  }
  assert.match(fs.readFileSync(path.join(root,'ja/index.html'),'utf8'),/tsp\.wesco\.works\/jp\/\?s=nav_intro#contact/);
});
test('back to the profile from the form keeps the entry tag and the Japanese home; default tags are dropped',()=>{
  const intro=sites.groups.flatMap(g=>g.items).find(i=>i.id==='intro');
  for (const tag of ['banner','intro_campaign','launcher_print','nav_intro_banner','ref_google-com']) {
    assert.equal(launcher('https://tsp.wesco.works/ko/?s='+tag+'#contact','ko').href(intro.href),'https://intro.wesco.works/?s='+tag);
    assert.equal(launcher('https://tsp.wesco.works/vn/?s='+tag,'vi').href(intro.href),'https://intro.wesco.works/vi/?s='+tag);
  }
  for (const tag of ['nav_intro','intro_catalog','intro_review','launcher_intro','launcher_blog','launcher_videos','launcher_tsp','site_launcher','NAV_INTRO','bad tag','']) {
    assert.equal(launcher('https://tsp.wesco.works/en/?s='+encodeURIComponent(tag)+'#catalog','en').href(intro.href),'https://intro.wesco.works/en/');
  }
  // the tag is only carried from the form site, never invented on other pages
  assert.equal(launcher('https://intro.wesco.works/blog/?s=banner','ko').href(intro.href),'https://intro.wesco.works/');
  assert.equal(launcher('https://tsp.wesco.works/en/?s=banner&back=ja#catalog','en').href(intro.href),'https://intro.wesco.works/ja/?s=banner');
  assert.equal(launcher('https://tsp.wesco.works/en/?s=banner&back=evil#catalog','en').href(intro.href),'https://intro.wesco.works/en/?s=banner');
  for (const item of contacts) {
    const moved=new URL(launcher('https://tsp.wesco.works/en/?s=banner&back=ja#catalog','en').href(item.href));
    assert.equal(moved.searchParams.get('back'),'ja');
    assert.equal(moved.searchParams.get('s'),'banner');
    assert.equal(new URL(launcher('https://tsp.wesco.works/en/?s=banner&back=evil','en').href(item.href)).searchParams.has('back'),false);
    assert.equal(new URL(launcher('https://intro.wesco.works/en/?back=ja','en').href(item.href)).searchParams.has('back'),false);
  }
});
test('whole round trip: QR tag -> profile -> form -> back to profile -> form again',()=>{
  const intro=sites.groups.flatMap(g=>g.items).find(i=>i.id==='intro');
  let at='https://intro.wesco.works/?s=banner';            // where tsp.wesco.works/?s=banner redirects
  for (let lap=0; lap<2; lap++) {
    const form=launcher(at,'ko').href(contacts[lap].href);
    assert.equal(new URL(form).searchParams.get('s'),'banner');
    at=launcher(form,'ko').href(intro.href);
    assert.equal(at,'https://intro.wesco.works/?s=banner');
  }
});
