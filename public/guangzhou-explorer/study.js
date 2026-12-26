const url = new URL(location.href);
const params = url.searchParams;
// Bookmarks from the guided story and dials include the selected run or step.
const archivedQuery = ['mode', 'tab', 'topic', 'case', 'step', 'assumption'].some(key => params.has(key));
const archivedSection = /^#(?:dials(?:=.*)?|storyboard-shell|explorer-shell|findings|assumptions|story-chart|research-update)$/.test(url.hash);
if (archivedQuery || archivedSection) {
  location.replace('explorer-2026-12-03.html' + url.search + url.hash);
} else {
  let preference;
  try { preference = localStorage.getItem('gz_lang'); } catch {}
  const chinese = ['zh', 'zh-Hans'].includes(params.get('lang') ?? preference);
  document.documentElement.lang = chinese ? 'zh-Hans' : 'en';
  const toggle = document.getElementById('language');
  const next = chinese ? 'en' : 'zh';
  url.searchParams.set('lang', next);
  toggle.href = url.href;
  toggle.hreflang = chinese ? 'en' : 'zh-Hans';
  toggle.textContent = chinese ? 'English' : '中文';
  if (chinese) document.title = '广州教育机会研究 · Atlas Worlds';
  if (params.has('lang')) {
    try { localStorage.setItem('gz_lang', chinese ? 'zh' : 'en'); } catch {}
  }
}
