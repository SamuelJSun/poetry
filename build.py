#!/usr/bin/env python3
"""Build the poetry and Lives & Ideas website from main.tex, site.json and lives/.

Python 3.9+; standard library only. The manuscript is read, never executed.
Generated HTML stays in dist/. A successful build is ready for GitHub Pages.
"""
from pathlib import Path, PurePosixPath
from urllib.parse import urlparse
import html, json, re, shutil, sys
from html.parser import HTMLParser
from parse_tex import read_manuscript

ROOT=Path(__file__).resolve().parent
E=lambda s: html.escape(str(s), quote=True)
SPACE=re.compile(r'\\(hspace|PoemSpace)\{([0-9.]+)em\}')

def plain(s):
    value = SPACE.sub(' ', s)
    if '\\' in value:
        raise ValueError('未支持的 TeX 命令：' + s)
    return value


def rich(s):
    """Preserve each TeX caesura as an explicit typographic gap."""
    parts=[]; start=0
    for m in SPACE.finditer(s):
        parts.append(E(s[start:m.start()]))
        width=float(m.group(2))+(0.5 if m.group(1)=='PoemSpace' else 0)
        parts.append(f'&#8288;<span class="gap" style="--gap:{width:g}em"> </span>&#8288;')
        start=m.end()
    parts.append(E(s[start:]))
    out=''.join(parts)
    if '\\' in out: raise ValueError('Unconverted TeX command: '+s)
    return out

def frame(title, content, cfg, prefix='', kind='home', description=''):
    """All links also work in an extracted, offline copy of dist/."""
    author = E(cfg['author'])
    selected = {'poem': 'poetry', 'article': 'lives'}.get(kind,kind)
    def section_link(key, label, target):
        current = ' aria-current="page"' if key == selected else ''
        return f'<a href="{prefix}{target}"{current}>{E(label)}</a>'
    poem_link = section_link('poetry', '诗集目录' if kind=='poem' else '一些诗', 'poems/index.html'+('#contents' if kind=='poem' else ''))
    ideas_link = section_link('lives','人物与思想','lives/index.html')
    site_title = E(plain(title)) + ' · ' + author
    description = E(description or 'Samuel 的中英双语诗集与人物传记。')
    support = '<button type="button" class="support-trigger" data-support aria-haspopup="dialog" hidden>支持创作</button>'
    mode = '<button type="button" class="theme" data-theme-toggle aria-pressed="false" aria-label="深色阅读" title="切换深浅色">深色</button>'
    attribution = '诗与译文保留权利' if selected=='poetry' else '图像及文献来源见文中' if kind=='article' else ''
    if kind=='home':
        attribution = '''<details class="sources"><summary>封面图源</summary>
        <div><a href="https://commons.wikimedia.org/wiki/File:From_Mount_Sorrento,_Capri_Island,_Italy-LCCN2001700770.jpg">卡普里岛 · 美国国会图书馆</a>
        <a href="https://commons.wikimedia.org/wiki/File:Paris_-_Vue_Generale.jpg">巴黎全景 · S.F. Electrographie</a>
        <a href="https://creativecommons.org/publicdomain/mark/1.0/">公有领域</a></div></details>'''
    if kind=='lives': attribution='人物与思想 · Lives &amp; Ideas'
    description_class = ' reader' if kind=='poem' else ''
    # Inline the styles so local copies preserve the layout even without CSS siblings.
    styles=(ROOT/'assets/book.css').read_text('utf-8')+'\n'+(ROOT/'lives/edition.css').read_text('utf-8')
    return f'''<!doctype html>
<html lang="zh-CN"><head>
<meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{site_title}</title><meta name="description" content="{description}">
<style>{styles}</style>
<script src="{prefix}settings.js" defer></script>
<script src="{prefix}assets/book.js" defer></script>
<script src="{prefix}assets/edition.js" defer></script>
</head><body class="edition {kind}-page">
<a class="skip-link" href="#main">跳至正文</a>
<header class="masthead">
<a class="signature" href="{prefix}index.html" lang="en" aria-label="{author} 首页">{author}</a>
<nav aria-label="主导航">{poem_link}{ideas_link}{mode}</nav>
</header>
<main id="main" class="page{description_class}">{content}</main>
<footer class="colophon"><span>© {author}</span><div>{attribution}{support}</div></footer>
</body></html>'''


def read_lives():
    """Discover each biography with article.json. Use only explicitly listed assets."""
    articles = []
    for source in sorted((ROOT/'lives').glob('*/article.json')):
        slug = source.parent.name
        if not re.fullmatch(r'[a-z0-9]+(?:-[a-z0-9]+)*',slug):
            raise ValueError('传记文件夹请使用英文小写字母、数字及短横线。')
        a = json.loads(source.read_text('utf-8-sig'))
        if not a.get('published', True):
            continue
        a['slug'] = slug
        a['source'] = source.parent
        a['body'] = (source.parent/'body.html').read_text('utf-8')
        if not re.fullmatch(r'[\w-]+\.pdf',a['pdf']) or not re.fullmatch(r'images/[\w-]+\.(?:jpg|png|webp)',a['portrait']):
            raise ValueError('文章 PDF 或照片的相对路径不正确。')
        a['headings'] = re.findall(r'<h2 id="([a-z0-9-]+)"[^>]*>([^<]+)</h2>', a['body'])
        if not a['headings'] or len(a['headings']) != len(a.get('chapter_labels',a['headings'])):
            raise ValueError('请检查正文的 h2 节标题和目录简称。')
        articles.append(a)
    if not articles:
        raise ValueError('没有找到已发布的人物文章。')
    articles.sort(key=lambda a: a.get('order', 0),reverse=True)
    return articles


def home_page(poems,cfg,articles):
    poem=next((p for p in poems if p["title_zh"]=="自由女神"), poems[-1])
    first=next(b for b in poem['blocks'] if b['type']=='stanza')
    excerpt=next((b for b in poem['blocks'] if b['type']=='stanza' and b['zh'][0]=='而我们如此接近'), first)
    quotation='<br>'.join(rich(line) for line in excerpt['zh'][:3])
    poem_url='poems/'+poem['id']+'.html'
    excerpt_name='第四节' if excerpt is not first else '节选'
    if excerpt is not first: poem_url+='#excerpt'
    a=articles[0]
    target='lives/'+a['slug']+'/'
    book=rich(cfg['book_title'])
    body=f'''<h1 class="visually-hidden">{E(cfg["author"])} · {book}与人物传记</h1>
<div class="diptych">
<section class="volume" aria-labelledby="poetry-label" id="contents">
<a class="volume-cover" href="poems/index.html">
<h2 id="poetry-label">{book}<em lang="en">Poems</em></h2>
<div class="landscape coast"><img src="lives/walter-benjamin/images/capri.jpg" alt="卡普里岛海湾与松树" width="1280" height="960"></div>
</a>
<a class="sample poem-sample" href="{poem_url}">
<span class="sample-label">{rich(poem['title_zh'])} <span class="sample-note">{excerpt_name}</span></span>
<span class="lines">{quotation}</span></a>
<div class="volume-foot"><a class="ink-link" href="poems/index.html#contents">翻开诗集</a><span>中英对照 · {len(poems)} 首</span></div>
</section>
<section class="volume" aria-labelledby="lives-label">
<a class="volume-cover" href="lives/index.html">
<h2 id="lives-label">人物与思想<em lang="en">Lives &amp; Ideas</em></h2>
<div class="landscape city"><img src="lives/walter-benjamin/images/paris.jpg" alt="约1900年的巴黎全景" width="1280" height="519"></div>
</a>
<a class="sample biography-sample" href="{target}index.html">
<div><span class="sample-label" lang="en">{E(a['name'])} <span class="sample-note">{E(a['years'])}</span></span>
<span class="lines">{E(a['title'])}<br>{E(a['subtitle'])}</span></div>
<img src="{target}{E(a['portrait'])}" alt="{E(a['person'])}" width="750" height="907"></a>
<div class="volume-foot"><a class="ink-link" href="{target}index.html">阅读传记</a><a class="pdf-link" href="{target}{E(a['pdf'])}">PDF · {int(a['pdf_pages'])} 页</a></div>
</section>
</div>'''
    return frame(cfg['book_title']+' / Poems · 人物与思想 / Lives & Ideas',body,cfg)


def lives_page(articles,cfg):
    entries=[]
    for a in articles:
        url=a['slug']+'/'
        entries.append(f'''<article class="entry">
<a href="{url}index.html" class="entry-photo"><img src="{url}{E(a['portrait'])}" alt="{E(a['portrait_title'])}"></a>
<div><p class="entry-name" lang="en">{E(a['name'])} <span>{E(a['years'])}</span></p>
<h2><a href="{url}index.html">{E(a['title'])}<small>{E(a['subtitle'])}</small></a></h2>
<p class="entry-intro">{E(a['intro'])}</p>
<div class="entry-links"><a class="ink-link" href="{url}index.html">阅读全文</a>
<a class="pdf-link" href="{url}{E(a['pdf'])}">PDF · {int(a['pdf_pages'])} 页</a></div></div></article>''')
    content='<h1 class="shelf-title">人物与思想<em lang="en">Lives &amp; Ideas</em></h1>'+''.join(entries)
    return frame('人物与思想 / Lives & Ideas',content,cfg,'../','lives','思想家的生平、著作与时代。')


def biography_page(a,cfg):
    toc=[]
    for i,(anchor,heading) in enumerate(a['headings']):
        label=a['chapter_labels'][i] if 'chapter_labels' in a else html.unescape(heading)
        toc.append(f'<li><a href="#{E(anchor)}" title="{E(html.unescape(heading))}">{E(label)}</a></li>')
    links=''.join(toc)
    portrait=f'''<figure class="portrait-lead"><img src="{E(a['portrait'])}" alt="{E(a['portrait_title'])}">
<figcaption>{E(a['portrait_title'])}<span class="credit"><a href="{E(a['portrait_source'])}">{E(a['portrait_credit'])} · 图源</a> · <a rel="license" href="{E(a['portrait_license_url'])}">{E(a['portrait_license'])}</a></span></figcaption></figure>'''
    content=f'''<header class="story-head"><div>
<a class="series-link" href="../index.html">人物与思想 <i lang="en">Lives &amp; Ideas</i></a>
<h1>{E(a['title'])}<small>{E(a['subtitle'])}</small></h1>
<p class="identity"><span lang="en">{E(a['full_name'])}</span><span>{E(a['dates'])}</span></p>
</div>{portrait}</header>
<div class="reading-strip">
<details class="small-toc"><summary>文章目录</summary><nav aria-label="文章目录"><ol>{links}</ol></nav></details>
<a class="pdf-link" href="{E(a['pdf'])}">PDF 全文 · {int(a['pdf_pages'])} 页</a>
<div class="tool-group" role="group" aria-label="调整正文字号"><button type="button" data-size="-1" aria-label="减小字号">A−</button><button type="button" data-size="1" aria-label="增大字号">A＋</button></div>
</div>
<div class="reading-grid">
<aside class="wide-toc"><nav aria-label="章节"><strong>目录</strong><ol>{links}</ol></nav></aside>
<article class="long-form">{a['body']}
<nav class="end-links" aria-label="文后导航"><a href="../index.html">人物与思想</a><a href="#main">回到篇首</a></nav></article>
</div>'''
    return frame(a['title']+' · '+a['subtitle'],content,cfg,'../../','article',a['intro'])


def index_page(poems,cfg):
    contents=[]
    for p in poems:
        dates=[b['en'] for b in p['blocks'] if b['type']=='date']
        year=dates[-1][-4:] if dates else ''
        contents.append(f'<li><a href="{p["id"]}.html"><span class="poem-no">{p["id"][-2:]}</span><span><span class="toc-zh">{rich(p["title_zh"])}</span><span class="toc-en" lang="en">{rich(p["title_en"])}</span></span><span class="toc-year">{E(year)}</span></a></li>')
    listing='<ol class="contents">'+''.join(contents)+'</ol>' if contents else '<div class="empty">诗集正在整理中。<br><span lang="en">The collection is being prepared.</span></div>'
    dedication=''
    if cfg.get('dedication_zh') or cfg.get('dedication_en'):
        dedication=f'''<section class="dedication" aria-label="献词 / Dedication"><p lang="zh-CN">{dedication_text(cfg.get('dedication_zh',''))}</p><p lang="en">{dedication_text(cfg.get('dedication_en',''))}</p></section>'''
    n=f'{len(poems):02d} POEMS' if poems else 'CHINESE / ENGLISH'
    book_title=cfg.get('book_title','一些诗')
    body=f'''<section class="cover"><div><p class="eyebrow">CHINESE / ENGLISH</p><h1>{rich(book_title)}</h1><div class="en-title" lang="en">Poems</div><p class="byline">Samuel</p><a class="button-link" href="#contents">翻开目录</a></div></section>
{dedication}
<section id="contents"><div class="section-head"><h2>目录</h2><small>{n}</small></div>{listing}</section>'''
    return frame(book_title+' / Poems',body,cfg,'../','poetry','中英对照诗集 · Poems in Chinese and English.')

def poem_page(p,poems,cfg):
    tools='''<div class="reader-tools"><div class="tool-group" role="group" aria-label="阅读语言"><span class="tool-label">阅读</span><button data-set-view="zh" aria-pressed="false">中文</button><button data-set-view="both" aria-pressed="true">对照</button><button data-set-view="en" aria-pressed="false">English</button></div><div class="tool-group"><button data-size="-1" aria-label="缩小字号">A−</button><button data-size="1" aria-label="放大字号">A＋</button></div></div>'''
    note_class=' has-subtitle' if p['blocks'] and p['blocks'][0]['type']=='subtitle' else ''
    heading=f'<header class="pair poem-heading{note_class}"><div class="zh" lang="zh-CN"><span class="lang-label">{p["id"][-2:]} / 原文</span><h1>{rich(p["title_zh"])}</h1></div><div class="en" lang="en"><span class="lang-label">{p["id"][-2:]} / ENGLISH</span><h1>{rich(p["title_en"])}</h1></div></header>'
    blocks=[]
    for b in p['blocks']:
        t=b['type']
        if t=='stanza':
            zh='\n'.join('<div class="verse-line">'+rich(s)+'</div>' for s in b['zh'])
            en='\n'.join('<div class="verse-line">'+rich(s)+'</div>' for s in b['en'])
        else: zh=rich(b['zh']); en=rich(b['en'])
        anchor=' id="excerpt"' if t=='stanza' and b['zh'][0]=='而我们如此接近' and not any('id="excerpt"' in item for item in blocks) else ''
        blocks.append(f'<section{anchor} class="pair {t}"><div class="zh" lang="zh-CN">{zh}</div><div class="en" lang="en">{en}</div></section>')
    i=poems.index(p); previous=poems[i-1] if i>0 else None;following=poems[i+1] if i<len(poems)-1 else None
    prev=f'<a href="{previous["id"]}.html"><small>上一首</small>{rich(previous["title_zh"])}</a>' if previous else '<a href="index.html#contents"><small>返回</small>目录</a>'
    nxt=f'<a href="{following["id"]}.html"><small>下一首</small>{rich(following["title_zh"])}</a>' if following else '<a href="index.html#contents"><small>返回</small>目录</a>'
    nav='<nav class="book-nav" aria-label="篇章导航">'+prev+nxt+'</nav>'
    return frame(p['title_zh']+' / '+p['title_en'],tools+heading+''.join(blocks)+nav,cfg,'../','poem',plain(p['title_zh'])+' · '+plain(p['title_en']))

def dedication_text(value):
    return '<br>'.join(rich(line) for line in value.splitlines())


def load():
    poems, metadata = read_manuscript(ROOT / 'main.tex')
    cfg = json.loads((ROOT / 'site.json').read_text('utf-8-sig'))
    if not isinstance(cfg, dict):
        raise ValueError('site.json 必须是一个 JSON 对象。')
    unknown = set(cfg) - {'author', 'support_url', 'support_qr'}
    if unknown:
        raise ValueError('site.json 出现未知设置：' + ', '.join(sorted(unknown)))
    if not isinstance(cfg.get('author'), str) or not cfg['author'].strip():
        raise ValueError('author 署名不能为空。')
    cfg.update(metadata)
    url = cfg.get('support_url', '')
    if not isinstance(url, str):
        raise ValueError('support_url 必须是文字链接或空字符串。')
    url = url.strip()
    cfg['support_url'] = url
    if url:
        u = urlparse(url)
        if (u.scheme != 'https' or not u.hostname or u.username or u.password
                or any(c.isspace() for c in url)):
            raise ValueError('support_url 须为完整 HTTPS 链接。')
        if u.port is not None and not 1 <= u.port <= 65535:
            raise ValueError('support_url 端口无效。')
    qr = cfg.get('support_qr', [])
    if not isinstance(qr, list):
        raise ValueError('support_qr 必须是列表。')
    seen = set()
    for entry in qr:
        if (not isinstance(entry, dict) or not isinstance(entry.get('label'), str)
                or not entry['label'].strip()):
            raise ValueError('每个二维码须填写 label。')
        src = entry.get('src')
        if (not isinstance(src, str) or not src or any(c in src for c in '\\%?#')
                or any(ord(c) < 32 for c in src)):
            raise ValueError('二维码 src 路径无效。')
        rel = PurePosixPath(src)
        target = (ROOT / src).resolve()
        allowed = (ROOT / 'assets/support').resolve()
        if (rel.is_absolute() or rel.parts[:2] != ('assets', 'support')
                or any(p in {'.', '..', ''} for p in src.split('/'))
                or not target.is_relative_to(allowed) or not target.is_file()
                or target.suffix.lower() not in {'.png', '.jpg', '.jpeg', '.webp', '.gif'}):
            raise ValueError('请先上传二维码到 assets/support/ 再填写路径：' + src)
        if src in seen:
            raise ValueError('重复的二维码：' + src)
        seen.add(src)
    cfg['support_qr'] = qr
    return poems, cfg


class PageReferences(HTMLParser):
    def __init__(self):
        super().__init__()
        self.refs = []
        self.ids = set()

    def handle_starttag(self, tag, attrs):
        self.refs += [v for k, v in attrs if k in {'href', 'src'} and v]
        element_id = dict(attrs).get('id')
        if element_id:
            if element_id in self.ids:
                raise ValueError('页面中出现重复 ID ' + element_id)
            self.ids.add(element_id)


def check_links(out):
    count = fragments = 0
    parsed = {}
    for path in out.rglob('*.html'):
        parser = PageReferences()
        parser.feed(path.read_text('utf-8'))
        parsed[path.resolve()] = parser
    for path, parser in parsed.items():
        for ref in parser.refs:
            url = urlparse(ref)
            if url.scheme or url.netloc:
                continue
            target = (path.parent / url.path).resolve() if url.path else path
            if not target.is_relative_to(out.resolve()) or not target.is_file():
                raise ValueError('网页链接失效：' + str(path.relative_to(out)) + ' ' + ref)
            if url.fragment:
                if target not in parsed or url.fragment not in parsed[target].ids:
                    raise ValueError('找不到锚点 ' + str(path.relative_to(out)) + ' ' + ref)
                fragments += 1
            count += int(bool(url.path))
    print(f'已核对 {fragments} 处页内或跨页锚点。')
    return count


def build():
    poems, cfg = load()
    # Render all poetry first. A conversion error stops before a deployable output exists.
    articles = read_lives()
    pages = {'index.html': home_page(poems,cfg,articles),
             'poems/index.html': index_page(poems,cfg),
             'lives/index.html': lives_page(articles,cfg)}
    for a in articles:
        pages['lives/' + a['slug'] + '/index.html'] = biography_page(a,cfg)
    for poem in poems:
        pages['poems/' + poem['id'] + '.html'] = poem_page(poem, poems, cfg)
    out = ROOT / 'dist'
    if out.exists():
        shutil.rmtree(out)
    out.mkdir()
    (out / 'assets').mkdir()
    for name in ('book.js',):
        shutil.copy2(ROOT / 'assets' / name, out / 'assets' / name)
    for name in ('edition.js',):
        shutil.copy2(ROOT / 'lives' / name, out / 'assets' / name)
    for a in articles:
        target = out / 'lives' / a['slug']
        target.mkdir(parents=True,exist_ok=True)
        shutil.copy2(a['source']/a['pdf'],target/a['pdf'])
        (target/'images').mkdir()
        for picture in (a['source']/'images').iterdir():
            if picture.is_file() and not picture.name.startswith('.') and picture.suffix.lower() in {'.jpg','.png','.webp','.jpeg'}:
                shutil.copy2(picture,target/'images'/picture.name)
    for entry in cfg['support_qr']:
        target = out / entry['src']
        target.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(ROOT / entry['src'], target)
    settings = json.dumps({'supportUrl': cfg['support_url'], 'supportQr': cfg['support_qr']},
                          ensure_ascii=False, indent=2)
    settings = (settings.replace('<', r'\u003c').replace('>', r'\u003e')
                .replace('&', r'\u0026').replace(chr(0x2028), r'\u2028')
                .replace(chr(0x2029), r'\u2029'))
    (out / 'settings.js').write_text('window.BOOK_SETTINGS = ' + settings + ';\n', 'utf-8')
    (out / '.nojekyll').write_text('', 'utf-8')
    for name, content in pages.items():
        target = out / name
        target.parent.mkdir(exist_ok=True, parents=True)
        target.write_text(content, 'utf-8')
    references = check_links(out)
    lines = sum(len(b['zh']) for p in poems for b in p['blocks'] if b['type'] == 'stanza')
    print(f'构建完成：{len(poems)} 首诗，中英各 {lines} 行，{references} 个本地文件链接通过检查。')
    print(f'输出到 dist。诗集来自 main.tex，人物与思想共 {len(articles)} 篇。')
    print('支持创作入口：' + ('已配置' if cfg['support_url'] or cfg['support_qr'] else '尚未配置，保持隐藏'))
    return out


if __name__ == '__main__':
    try:
        build()
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        print('BUILD STOPPED / 发布停止：' + str(exc), file=sys.stderr)
        sys.exit(1)
