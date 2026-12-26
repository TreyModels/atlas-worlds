const url = new URL(location.href);
let preference;
try { preference = localStorage.getItem('gz_lang'); } catch {}
const chinese = ['zh', 'zh-Hans'].includes(url.searchParams.get('lang') ?? preference);
const lang = chinese ? 'zh' : 'en';
document.documentElement.lang = chinese ? 'zh-Hans' : 'en';
if (url.searchParams.has('lang')) {
  try { localStorage.setItem('gz_lang', lang); } catch {}
}
const language = document.getElementById('language');
language.textContent = chinese ? 'English' : '中文';
language.hreflang = chinese ? 'en' : 'zh-Hans';
function updateLanguageLink() {
  const next = new URL(location.href);
  next.searchParams.set('lang', chinese ? 'en' : 'zh');
  language.href = next.href;
}
updateLanguageLink();
if (chinese) {
  const title = '调整模型参数';
  document.getElementById('title').textContent = title;
  document.title = title + ' · Atlas Worlds';
  document.getElementById('home').textContent = '广州教育机会研究';
  document.getElementById('papers').textContent = '研究论文与数据';
  document.getElementById('intro').textContent = '调整家庭、学校或补习参数，查看不同假设下的升学结果。这里使用已保存的广州模拟数据，默认选择符合四项实证基准及本地学位约束的 342 组设定。';
}
const copy = window.GZ_I18N[lang].dials;
copy.how.body[3] = chinese
  ? '勾选筛选条件后使用符合研究要求的 342 组设定。取消勾选后使用全部 20,480 组。'
  : 'With the survey filter on, the calculation uses the 342 settings that meet the study criteria. Turning it off includes all 20,480 settings.';
copy.rows.rich.label = chinese ? '家庭资源最高 40% 的高起点学生进入选拔层次的比例' : 'Pupils in the same starting band from richer families who reach the selective tier';
window.GZ_DIALS.init({ lang, onChange() {
  history.replaceState(null, '', location.pathname + location.search + window.GZ_DIALS.hash());
  updateLanguageLink();
} });
