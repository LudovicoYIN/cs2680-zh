// Run with Node.js from any directory. The repository already includes markdown-it.
const fs = require('node:fs');
const path = require('node:path');
const MarkdownIt = require('../coursework/assignments/01-mads-lens/vendor/markdown-it-15.0.3.min.js');

const evidence = require('./reader/evidence.cjs');
const evidenceScript = fs.readFileSync(path.join(__dirname, 'reader/evidence.js'), 'utf8');
const root = path.resolve(__dirname, '..');
const revision = process.env.COURSEBOOK_REVISION || 'main';
const repository = process.env.GITHUB_REPOSITORY || 'LudovicoYIN/cs2680-zh';
const publicFiles = `https://github.com/${repository}/blob/${revision}/`;
const css = fs.readFileSync(path.join(__dirname, 'reader/reader.css'), 'utf8');
const chapterDirs = fs.readdirSync(__dirname, {withFileTypes: true})
  .filter(entry => entry.isDirectory() && entry.name.startsWith('chapter-'))
  .map(entry => entry.name).sort();

const courseLinks = new Map();
const pdfName = 'CS2680-coursebook-zh.pdf';
const hasPdf = fs.existsSync(path.join(root, pdfName));

const printLinks = `for (const a of document.querySelectorAll('[data-print-url], [data-print-path]')) {
  const local = a.getAttribute('href');
  const label = a.textContent;
  const separator = a.nextSibling;
  const redundant = a.dataset.printUrl && a.nextElementSibling?.getAttribute('href') === a.dataset.printUrl &&
    separator?.nodeType === Node.TEXT_NODE && separator.textContent.trim() === '·';
  const punctuation = redundant ? separator.textContent : '';
  window.addEventListener('beforeprint', () => {
    if (a.matches('.slide-reference')) a.textContent = label.replace('中文', '原课');
    if (redundant) {
      a.hidden = true;
      separator.textContent = '';
    }
    if (a.dataset.printUrl) a.setAttribute('href', a.dataset.printUrl);
    else a.removeAttribute('href');
  });
  window.addEventListener('afterprint', () => {
    a.setAttribute('href', local);
    if (a.matches('.slide-reference')) a.textContent = label;
    if (redundant) {
      a.hidden = false;
      separator.textContent = punctuation;
    }
  });
}`;

const equations = require('./reader/equations.json');
const findScript = fs.readFileSync(path.join(__dirname,'reader/search.js'),'utf8');
const catalog = [...chapterDirs, 'study', 'atlas'].flatMap(name => {
  const source = fs.readFileSync(path.join(__dirname, name, 'README.md'), 'utf8');
  const [opening, ...sections] = source.split(/^## /m);
  return [opening, ...sections].map((section,i) => {
    const [head,...lines] = section.split('\n');
    return [head.replace(/^# /,''), lines.join(' ').replace(/\]\([^)]+\)/g,']').replace(/[*#`|]/g,'').replace(/\s+/g,' '),
      name + '/index.html' + (i ? '#section-' + i : '#main')];
  });
});
function render(directory) {
  const md = new MarkdownIt();
  const escape = md.utils.escapeHtml;
  const defaultFence = md.renderer.rules.fence;
  md.renderer.rules.fence = (tokens,i,...args) => {
    if (tokens[i].info.trim() !== 'math') return defaultFence(tokens,i,...args);
    const tex = tokens[i].content.trim();
    if (!Object.hasOwn(equations,tex)) throw Error('Run book/equations.py for '+tex);
    return '<div class="formula">'+equations[tex]+'</div>';
  };
  let sectionNumber = 0;
  const source = fs.readFileSync(path.join(directory, 'README.md'), 'utf8');
  const tokens = md.parse(source, {});
  // Bind each numbered caption to its image before rendering either edition.
  for (const [i, token] of tokens.entries()) {
    if (token.type !== 'inline' || !/^\*\*图 \d+\.\d+/.test(token.content)) continue;
    const image = tokens[i - 3];
    if (image?.children?.[0]?.type !== 'image') throw Error('Missing figure in ' + directory);
    tokens[i - 4].tag = 'figure';
    tokens[i - 2].hidden = true;
    tokens[i - 1].tag = 'figcaption';
    tokens[i + 1].type = 'caption_close';
  }
  md.renderer.rules.caption_close = () => '</figcaption></figure>\n';
  const headings = [];
  const guide = path.basename(directory) === 'guide';
  const prefix = directory === __dirname ? '' : '../';
  let row;
  md.renderer.rules.answer_open = () => '<details class="answer"><summary>参考解答</summary><p>';
  md.renderer.rules.answer_close = () => '</p></details>\n';
  let title;
  let hasEvidence = false;
  md.renderer.rules.evidence = () => {
    const record = JSON.stringify(evidence(path.basename(directory))).replace(/</g, '\\u003c');
    return '<section class="evidence-lab" aria-label="用原始记录练习" hidden><script type="application/json">' + record + '</script></section>\n';
  };
  for (const [i, token] of tokens.entries()) {
    if (guide && token.type === 'tr_open') row = token;
    if (guide && token.type === 'inline') {
      if (token.content.startsWith('[') && token.content.includes('](../chapter-')) {
        const end = token.children.findIndex(child => child.type === 'link_close');
        const task = token.children[end + 1];
        if (task?.type === 'text') task.content = task.content.replace(/^ · /, ' ');
      }
      const anchor = token.content.match(/^<a id="(lesson-\d+|project-\d+)"><\/a>/);
      if (anchor) {
        const lesson = anchor[1].startsWith('lesson-');
        const target = lesson ? row : tokens[i + 2];
        target.attrSet('id', anchor[1]);
        if (!lesson) {
          tokens[i - 1].hidden = tokens[i + 1].hidden = true;
          headings.push({id: anchor[1], label: tokens[i + 3].content.split('　')[0]});
        }
        token.children = md.parseInline(token.content.slice(anchor[0].length), {})[0].children;
      }
    }
    // Markdown readers use these explicit fragments; the HTML heading already owns the ID.
    if (token.type === 'inline' && /^<a id="section-\d+"><\/a>$/.test(token.content)) {
      tokens[i - 1].hidden = true;
      tokens[i + 1].hidden = true;
      token.children = [];
    }
    if (token.type === 'inline' && token.content === '<!-- reading-experiment -->') {
      tokens[i - 1].hidden = true;
      tokens[i + 1].hidden = true;
      token.type = 'evidence';
      hasEvidence = true;
    }
    if (token.type === 'inline' && token.content.startsWith('**本章小结')) {
      tokens[i-1].attrSet('class','review-note');
    }
    if (token.type === 'inline' && token.content.startsWith('**参考解答**　')) {
      tokens[i - 1].type = 'answer_open';
      tokens[i + 1].type = 'answer_close';
      token.children = md.parseInline(token.content.slice('**参考解答**　'.length), {})[0].children;
    }
    if (token.type === 'table_open' && path.basename(directory) === 'tryout' &&
        tokens[i + 4]?.content === '题目') token.attrSet('class', 'tryout-notes');
    if (token.type !== 'heading_open') continue;
    const label = tokens[i + 1].content;
    if (token.tag === 'h1') title = label;
    if (token.tag === 'h3' && label.startsWith('从零实现 ')) {
      token.attrSet('id', 'studio');
      headings.push({id: 'studio', label: label.split('　')[0]});
    }
    if (token.tag === 'h3' && label.startsWith('章末练习')) {
      token.attrSet('id', 'practice');
      headings.push({id: 'practice', label: '章末练习'});
    }
    if (token.tag === 'h2') {
      const id = 'section-' + (++sectionNumber);
      token.attrSet('id', id);
      if (path.basename(directory) === 'tryout' && label === '核对自己的依据') token.attrSet('class', 'tryout-key');
      headings.push({id, label});
    }
  }
  for (const token of tokens.flatMap(token => token.children || [])) {
    if (token.type !== 'link_open') continue;
    const href = token.attrGet('href');
    if (/^(https?:|#)/.test(href)) continue;
    const target = path.resolve(directory, href.split('#')[0]);
    if (!fs.existsSync(target)) throw Error('Missing file: ' + target);
    const repoPath = path.relative(root, target).split(path.sep).join('/');
    if (repoPath.startsWith('book/') && path.basename(target) === 'README.md') {
      token.attrSet('href', href.replace(/README\.md(?=#|$)/, 'index.html'));
    } else if (/^coursework\/lectures\/\d+/.test(repoPath)) {
      token.attrSet('href', prefix + 'guide/index.html#lesson-' + repoPath.split('/')[2].slice(0, 2));
    } else if (/^coursework\/assignments\/[^/]+\/README\.md$/.test(repoPath)) {
      token.attrSet('href', publicFiles + repoPath);
    } else if (repoPath.startsWith('book/chapter-01/workshop/') || repoPath.startsWith('book/studio/')) {
      token.attrSet('data-print-path', repoPath);
    } else if (repoPath.startsWith('doc/')) {
      // The archived scheduling reading moved to Dec 2 on the final syllabus.
      const original = repoPath.slice(4)
        .replace('readings/nov-30.html', 'readings/dec-02.html')
        .replace(/\.html$/, repoPath.startsWith('doc/slides/') ? '.pdf' : '');
      token.attrSet('data-print-url', 'https://cs2680.seas.harvard.edu/' + original + (href.includes('#') ? '#' + href.split('#')[1] : ''));
      if (repoPath.startsWith('doc/slides/')) token.attrSet('class', 'slide-reference');
    } else if (repoPath.startsWith('coursework/assignments/') && /\/(results|latency-exercise)\//.test(repoPath)) {
      token.attrSet('data-print-url', publicFiles + repoPath + (href.includes('#') ? href.slice(href.indexOf('#')) : ''));
    } else {
      token.attrSet('href', publicFiles + repoPath + (href.includes('#') ? href.slice(href.indexOf('#')) : ''));
    }
  }
  // The final cell of each map row is also the chapter's resource menu.
  if (guide) {
    let lesson;
    let cell;
    for (const token of tokens) {
      if (token.type === 'tr_open') {
        lesson = token.attrGet('id');
        cell = 0;
      }
      if (token.type === 'td_open') cell++;
      if (token.type === 'tr_close') lesson = null;
      if (lesson && cell === 3 && token.type === 'inline') {
        courseLinks.set(lesson, md.renderer.renderInline(token.children, md.options, {}));
      }
    }
  }
  const scheduler = path.basename(directory) === 'chapter-17'
    ? '<script>' + fs.readFileSync(path.join(__dirname, 'reader/scheduler.js'), 'utf8') + '</script>' : '';
  const chapter = chapterDirs.includes(path.basename(directory));
  const index = chapterDirs.indexOf(path.basename(directory));
  const neighbors = chapter ? [
    [chapterDirs[index - 1], '上一章'],
    [chapterDirs[index + 1], '下一章'],
  ].filter(([name]) => name).map(([name, label]) =>
    `<a href="../${name}/index.html">${label} · ${name.slice(-2)}</a>`).join('') : '';
  const menu = headings.map(({id, label}) =>
    '<a href="#' + id + '">' + escape(label) + '</a>').join('\n');
  const guideLink = guide ? '#main' : prefix + 'guide/index.html' + (chapter ? '#lesson-' + path.basename(directory).slice(-2) : '');
  const resourceLinks = courseLinks.get('lesson-' + path.basename(directory).slice(-2));
  if (chapter && !resourceLinks) throw Error('Missing course map entry for ' + directory);
  const resources = chapter ? '<div class="resources"><strong>本讲资料</strong>' + resourceLinks + '</div>' : '';
  const pdfLink = hasPdf ? '<a href="' + prefix + '../' + pdfName + '">全书 PDF</a>' : '';
  const schedule = guide && fs.existsSync(path.join(root, 'doc/index.html'))
    ? '<a href="../../doc/index.html#schedule">中文课表</a>' : '';
  const find = `<div class="find" data-prefix="${prefix}"><input type="search" placeholder="搜索全书" aria-label="搜索全书"><ol aria-live="polite"></ol></div>`;
  const html = `<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>${escape(title)}</title><style>${css}</style></head>
<body class="${chapter ? 'chapter' : guide ? 'guide' : 'contents'}">
<header><div class="bar"><a href="${directory === __dirname ? '#main' : '../index.html'}">CS2680 · 教材目录</a><a href="${guideLink}">课程地图</a><a href="${prefix}tryout/index.html">自测</a><a href="${prefix}study/index.html">21 天计划</a><a href="${prefix}atlas/index.html">术语</a><a href="https://github.com/LudovicoYIN/cs2680-zh/blob/main/CONTRIBUTING.md">参与共建 ↗</a>${schedule}${pdfLink}${find}${directory === __dirname ? '<a href="print.html">整本打印 / 存为 PDF</a>' : '<button type="button" onclick="window.print()">打印本页</button>'}</div></header>
<div class="layout"><nav aria-label="本页目录"><strong>本页目录</strong>${menu}${resources}</nav>
<main id="main">${md.renderer.render(tokens,md.options,{})}${neighbors ? `<footer aria-label="章节翻页">${neighbors}</footer>` : ''}</main></div>
<script>
const closedAnswers = new Set();
window.addEventListener('beforeprint', () => {
  for (const answer of document.querySelectorAll('details.answer:not([open])')) {
    closedAnswers.add(answer);
    answer.open = true;
  }
});
window.addEventListener('afterprint', () => {
  for (const answer of closedAnswers) answer.open = false;
  closedAnswers.clear();
});
${printLinks}
</script><script id="catalog" type="application/json">${JSON.stringify(catalog).replace(/</g,'\\u003c')}</script><script>${findScript}</script>${scheduler}${hasEvidence ? '<script>' + evidenceScript + '</script>' : ''}</body></html>\n`;
  fs.writeFileSync(path.join(directory, 'index.html'), html.replace(/\r\n/g,'\n'));
  return printArticle(directory, md, tokens);
}

function printArticle(directory, md, tokens) {
  const id = directory === __dirname ? 'contents' : path.basename(directory);
  for (const token of tokens) {
    if (token.attrGet('id')) token.attrSet('id', id + '-' + token.attrGet('id'));
    for (const child of token.children || []) {
      const image = child.type === 'image';
      if (!image && child.type !== 'link_open') continue;
      const attr = image ? 'src' : 'href';
      const href = child.attrGet(attr);
      if (/^(?:[a-z]+:|\/\/)/i.test(href)) continue;
      const [file, fragment] = href.split('#');
      if (!file) {
        child.attrSet(attr, '#' + id + '-' + fragment);
        continue;
      }
      const relative = path.relative(__dirname, path.resolve(directory, file)).split(path.sep).join('/');
      const page = relative.match(/^(chapter-\d+|tryout|guide|study|atlas)\/index\.html$/);
      if (page || relative === 'index.html') {
        const target = page ? page[1] : 'contents';
        child.attrSet(attr, '#' + target + (fragment ? '-' + fragment : ''));
      } else {
        child.attrSet(attr, relative + (fragment ? '#' + fragment : ''));
      }
    }
  }
  // Paper readers use the exercises printed alongside each interactive activity.
  md.renderer.rules.evidence = () => '';
  md.renderer.rules.answer_open = () => '<div class="answer"><strong>参考解答</strong><p>';
  md.renderer.rules.answer_close = () => '</p></div>\n';
  return '<article id="' + id + '">' + md.renderer.render(tokens, md.options, {}) + '</article>';
}

const directories = [__dirname, ...['guide', ...chapterDirs, 'tryout', 'study', 'atlas'].map(name => path.join(__dirname, name))];
const articles = directories.map(render);
const titlePage = `<section class="title-page">
  <div class="edition">CS 2680　　 /　　 SYSTEMS　　 ·　　 0.1.1</div>
  <div class="book-title">从零构建现代 AI 系统</div>
  <div class="subtitle">从智能体到大模型推理优化</div>
  <svg viewBox="0 0 680 300" aria-hidden="true">${Array.from({length:12},(_,i)=>
    `<path d="M0 ${16+22*i} C220 ${16+22*i} 160 ${270-i*21} 340 ${270-i*21} S520 ${20+i*20} 680 ${20+i*20}" fill="none" stroke="${i===4?'#ad501e':i%3===0?'#16365c':'#7892b1'}" stroke-width="${i===4?3:1.4}"/>`).join('')}</svg>
  <div class="credit">基于哈佛 CS2680 的中文实践教程<br>社区共建　·　v0.1.1</div>
  <a href="#contents">阅读指南</a>　 /　 <a href="#guide">课程地图</a>　 /　 <a href="#chapter-24-section-5">综合项目</a>　 /　 <a href="#study">学习计划</a>　 /　 <a href="#atlas">术语与论文</a>
</section>`;
const toc = '<section class="paper-toc"><h1>全书目录</h1>' +
  chapterDirs.map((name,i) => {
    const label = catalog.find(([, , url])=>url===name+'/index.html#main')[0].split('　').slice(1).join('　');
    return `<a href="#${name}"><b>${name.slice(-2)}</b> ${escapeHeading(label)}</a>`;
  }).join('')+'</section>';
function escapeHeading(text) {return text.replaceAll('&','&amp;').replaceAll('<','&lt;');}
const volumeStyle = `
.volume main{max-width:790px;margin:auto;padding:25px 20px}
.volume article + article{margin-top:3rem}
@media print{
  .volume{font-size:10.5pt}
  #contents-section-3, #contents-section-3 ~ * {display:none}
  .volume main{max-width:none;margin:0;padding:0}
  .volume article + article{margin:0}
  .volume article#guide,.volume article#chapter-01,.volume article#tryout{break-before:page}
  .volume article + article > h1{margin-top:6mm;border-top:1.5pt solid var(--accent);padding-top:3mm;break-after:avoid}
}`;
const wholeBook = `<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>CS2680 现代 AI 系统中文实践教程 · 全书</title><style>${css}
${volumeStyle}</style></head>
<body class="volume"><header><div class="bar"><a href="index.html">返回教材目录</a><button type="button" onclick="window.print()">整本打印 / 存为 PDF</button></div></header>
<main>${titlePage}${toc}${articles.join('\n')}</main><script>${printLinks}</script></body></html>\n`;
fs.writeFileSync(path.join(__dirname, 'print.html'), wholeBook.replace(/\r\n/g,'\n'));

const start = `<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><title>CS2680 中文实践教程</title>
<meta http-equiv="refresh" content="0;url=book/guide/index.html"></head>
<body><a href="book/guide/index.html">打开课程地图</a> · <a href="book/index.html">教材目录</a></body></html>
`;
fs.writeFileSync(path.join(root, 'index.html'), start);
