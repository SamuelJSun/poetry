#!/usr/bin/env python3
"""Build the complete reading website from main.tex and site.json.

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

def page(title, content, cfg, preview, prefix='', reader=False):
    nav=f'<a href="{prefix}index.html#contents">目录</a>'
    nav+='<button type="button" class="support-trigger" data-support aria-haspopup="dialog" hidden>支持创作</button>'
    topbar=(f'<header class="topbar"><a class="brand" href="{prefix}index.html">{E(cfg["author"])}</a><nav class="toplinks" aria-label="主导航">{nav}</nav></header>' if reader else '')
    banner='<div class="preview-band">本地完整校读预览 · 不代表已公开发行</div>' if preview else ''
    robots='<meta name="robots" content="noindex,nofollow">' if preview else ''
    # Self-contained cover override: works with the previous stylesheet too.
    layout_style = ('<style>.poem-heading.has-subtitle{margin-bottom:12px}</style>' if reader else
                    '<style>.cover{grid-template-columns:1fr;}'
                    '.cover .button-link{display:inline-block;margin-top:24px;color:var(--ink);'
                    'border-bottom:1px solid var(--ink);padding-bottom:4px}</style>')
    return f'''<!doctype html>
<html lang="zh-CN"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{E(plain(title))} · {E(cfg['author'])}</title><meta name="description" content="中英双语诗集。Chinese–English poems.">{robots}
<link rel="stylesheet" href="{prefix}assets/book.css">{layout_style}<script src="{prefix}settings.js" defer></script><script src="{prefix}assets/book.js" defer></script>
</head><body><a class="skip-link" href="#main">跳至正文</a>
{topbar}{banner}
<main id="main" class="page{' reader' if reader else ''}">{content}</main>
<footer class="footer"><span>© 2026 {E(cfg['author'])} · 诗与译文保留权利</span><span>诗集 / Poems · 持续增订</span></footer></body></html>'''

def index_page(poems,cfg,preview):
    contents=[]
    for p in poems:
        dates=[b['en'] for b in p['blocks'] if b['type']=='date']
        year=dates[-1][-4:] if dates else ''
        contents.append(f'<li><a href="poems/{p["id"]}.html"><span class="poem-no">{p["id"][-2:]}</span><span><span class="toc-zh">{rich(p["title_zh"])}</span><span class="toc-en" lang="en">{rich(p["title_en"])}</span></span><span class="toc-year">{E(year)}</span></a></li>')
    listing='<ol class="contents">'+''.join(contents)+'</ol>' if contents else '<div class="empty">诗集正在整理中。<br><span lang="en">The collection is being prepared.</span></div>'
    dedication=''
    if cfg.get('dedication_zh') or cfg.get('dedication_en'):
        dedication=f'''<section class="dedication" aria-label="献词 / Dedication"><p lang="zh-CN">{dedication_text(cfg.get('dedication_zh',''))}</p><p lang="en">{dedication_text(cfg.get('dedication_en',''))}</p></section>'''
    n=f'{len(poems):02d} POEMS' if poems else 'CHINESE / ENGLISH'
    book_title=cfg.get('book_title','一些诗')
    body=f'''<section class="cover"><div><p class="eyebrow">CHINESE / ENGLISH</p><h1>{rich(book_title)}</h1><div class="en-title" lang="en">Poems</div><p class="byline">Samuel</p><a class="button-link" href="#contents">翻开目录 <span aria-hidden="true">↓</span></a></div></section>
{dedication}
<section id="contents"><div class="section-head"><h2>目录</h2><small>{n}</small></div>{listing}</section>'''
    return page(book_title+' / Poems',body,cfg,preview)

def poem_page(p,poems,cfg,preview):
    tools='''<div class="reader-tools"><div class="tool-group" role="group" aria-label="阅读语言"><span class="tool-label">阅读</span><button data-set-view="zh" aria-pressed="false">中文</button><button data-set-view="both" aria-pressed="true">对照</button><button data-set-view="en" aria-pressed="false">English</button></div><div class="tool-group"><button data-size="-1" aria-label="缩小字号">A−</button><button data-size="1" aria-label="放大字号">A＋</button><button data-theme-toggle aria-pressed="false">深色 / Dark</button></div></div>'''
    note_class=' has-subtitle' if p['blocks'] and p['blocks'][0]['type']=='subtitle' else ''
    heading=f'<header class="pair poem-heading{note_class}"><div class="zh" lang="zh-CN"><span class="lang-label">{p["id"][-2:]} / 原文</span><h1>{rich(p["title_zh"])}</h1></div><div class="en" lang="en"><span class="lang-label">{p["id"][-2:]} / ENGLISH</span><h1>{rich(p["title_en"])}</h1></div></header>'
    blocks=[]
    for b in p['blocks']:
        t=b['type']
        if t=='stanza':
            zh='\n'.join('<div class="verse-line">'+rich(s)+'</div>' for s in b['zh'])
            en='\n'.join('<div class="verse-line">'+rich(s)+'</div>' for s in b['en'])
        else: zh=rich(b['zh']); en=rich(b['en'])
        blocks.append(f'<section class="pair {t}"><div class="zh" lang="zh-CN">{zh}</div><div class="en" lang="en">{en}</div></section>')
    i=poems.index(p); previous=poems[i-1] if i>0 else None;following=poems[i+1] if i<len(poems)-1 else None
    prev=f'<a href="{previous["id"]}.html"><small>上一首</small>← {rich(previous["title_zh"])}</a>' if previous else '<a href="../index.html#contents"><small>返回</small>← 目录</a>'
    nxt=f'<a href="{following["id"]}.html"><small>下一首</small>{rich(following["title_zh"])} →</a>' if following else '<a href="../index.html#contents"><small>返回</small>目录 →</a>'
    nav='<nav class="book-nav" aria-label="篇章导航">'+prev+nxt+'</nav>'
    return page(p['title_zh']+' / '+p['title_en'],tools+heading+''.join(blocks)+nav,cfg,preview,prefix='../',reader=True)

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

    def handle_starttag(self, tag, attrs):
        self.refs += [v for k, v in attrs if k in {'href', 'src'} and v]


def check_links(out):
    count = 0
    for path in out.rglob('*.html'):
        parser = PageReferences()
        parser.feed(path.read_text('utf-8'))
        for ref in parser.refs:
            url = urlparse(ref)
            if url.scheme or url.netloc or not url.path:
                continue
            target = (path.parent / url.path).resolve()
            if not target.is_relative_to(out.resolve()) or not target.is_file():
                raise ValueError('网页链接失效：' + str(path.relative_to(out)) + ' → ' + ref)
            count += 1
    return count


def build():
    poems, cfg = load()
    # Render all poetry first. A conversion error stops before a deployable output exists.
    pages = {'index.html': index_page(poems, cfg, False)}
    for poem in poems:
        pages['poems/' + poem['id'] + '.html'] = poem_page(poem, poems, cfg, False)
    out = ROOT / 'dist'
    if out.exists():
        shutil.rmtree(out)
    out.mkdir()
    (out / 'assets').mkdir()
    for name in ('book.css', 'book.js'):
        shutil.copy2(ROOT / 'assets' / name, out / 'assets' / name)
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
    print('输出目录：dist；诗集正文、顺序、书名与献词均来自 main.tex。')
    print('支持创作入口：' + ('已配置' if cfg['support_url'] or cfg['support_qr'] else '尚未配置，保持隐藏'))
    return out


if __name__ == '__main__':
    try:
        build()
    except (ValueError, OSError, json.JSONDecodeError) as exc:
        print('BUILD STOPPED / 发布停止：' + str(exc), file=sys.stderr)
        sys.exit(1)
