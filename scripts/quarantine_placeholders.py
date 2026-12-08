"""Quarantine only the seven reviewed placeholder-company URLs, reversibly.

GitHub Pages deployment keeps the files accessible but excludes them from search,
the sitemap and internal navigation. This is not a broad pruning rule.
"""
import argparse,json,re
from pathlib import Path
ROOT=Path(__file__).resolve().parents[1]
SLUGS={'name-software-engineer-interview','name-product-manager-interview',
       'name-machine-learning-engineer-interview','name-program-manager-interview',
       'name-qa-engineer-interview','name-solutions-engineer-interview','how-to-get-hired-at-name'}
PATHS={'/blog/'+slug+'.html' for slug in SLUGS}
ANCHOR=re.compile(r'<a\b(?P<attrs>[^>]*)>(?P<body>.*?)</a>',re.S|re.I)
HREF=re.compile(r'\bhref\s*=\s*["\']([^"\']+)["\']',re.I)
ROBOTS=re.compile(r'<meta\b(?=[^>]*\bname=["\']robots["\'])[^>]*>',re.I)

def quarantine_html(text,slug):
    if slug in SLUGS:
        text=ROBOTS.sub('',text)
        text=text.replace('</head>','<meta name="robots" content="noindex,follow">\n</head>',1)
    def remove_bad_link(match):
        href=HREF.search(match['attrs'])
        url=href[1].removeprefix('https://knok.work').removeprefix('http://knok.work') if href else ''
        return '' if url in PATHS else match[0]
    return ANCHOR.sub(remove_bad_link,text)

def quarantine_sitemap(text):
    def keep(match):
        return '' if any('<loc>https://knok.work'+p+'</loc>' in match[0] for p in PATHS) else match[0]
    return re.sub(r'<url>.*?</url>',keep,text,flags=re.S)

def run(root,apply=False):
    changed=0;found=[]
    for path in sorted((root/'output').rglob('*.html')):
        if path.stem in SLUGS:found.append(path.stem)
        before=path.read_text();after=quarantine_html(before,path.stem)
        if before!=after:
            changed+=1
            if apply:path.write_text(after)
    sitemap=root/'output/sitemap.xml'
    before=sitemap.read_text();after=quarantine_sitemap(before)
    if apply and after!=before:sitemap.write_text(after)
    assert set(found)==SLUGS,'Review missing or extra placeholder targets before deployment'
    print(json.dumps({'placeholder_pages':len(found),'html_files_changed':changed,'sitemap_changed':after!=before,'applied':apply}))

if __name__=='__main__':
    parser=argparse.ArgumentParser();parser.add_argument('--apply',action='store_true');parser.add_argument('--root',type=Path,default=ROOT)
    args=parser.parse_args();run(args.root,args.apply)
