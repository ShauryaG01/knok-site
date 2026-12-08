"""Publication dates from the publisher log; never equate rebuild with editing.

Does not rewrite article prose, titles, links, indexation or sitemap membership.
Only known editorial revisions may supply dateModified.
"""
import argparse
import json
import re
from datetime import datetime
from pathlib import Path

ROOT=Path(__file__).resolve().parents[1]
ARTICLE_TYPES={'Article','BlogPosting','CollectionPage','TechArticle'}
LD=re.compile(r'(<script\b[^>]*type=[\"\']application/ld\+json[\"\'][^>]*>)(.*?)(</script>)',re.S|re.I)

def publication_dates(payload):
    dates={}
    for row in payload['publishes']:
        value=row['date']; parsed=datetime.fromisoformat(value)
        if parsed.tzinfo is None: raise ValueError('Undated/naive publication record')
        for slug in row['slugs']:
            if slug not in dates or parsed<datetime.fromisoformat(dates[slug]): dates[slug]=value
    return dates

def normalize(html,published='',modified=''):
    def walk(value):
        if isinstance(value,list):
            for item in value: walk(item)
        elif isinstance(value,dict):
            types=value.get('@type',[])
            if isinstance(types,str): types=[types]
            if ARTICLE_TYPES.intersection(types):
                value.pop('datePublished',None); value.pop('dateModified',None)
                if published: value['datePublished']=published[:10]
                if modified: value['dateModified']=modified
            for item in value.values(): walk(item)
    def replace_ld(match):
        value=json.loads(match[2]); walk(value)
        return match[1]+json.dumps(value,ensure_ascii=False).replace('</',r'<\/')+match[3]
    html=LD.sub(replace_ld,html)
    # Knok's custom theme has exactly one badge and one byline. Do not replace
    # dates in article text or job records, which have separate provenance.
    def badge(match):
        s=re.sub(r'<span class="pill">(?:Updated|Published) [^<]*</span>','',match[0])
        s=s.replace('knok jobradar · live','knok jobradar')
        label=('Updated '+modified) if modified else ('Published '+published[:10] if published else '')
        return s[:-6]+(f'<span class="pill">{label}</span>' if label else '')+'</div>'
    def byline(match):
        s=re.sub(r'<span class="sep">·</span><span>(?:Updated|Published) [^<]*</span>','',match[0])
        labels=([f'Published {published[:10]}'] if published else [])+([f'Updated {modified}'] if modified and modified!=published[:10] else [])
        return s[:-6]+''.join('<span class="sep">·</span><span>'+v+'</span>' for v in labels)+'</div>'
    html=re.sub(r'<div class="hero-badge">.*?</div>',badge,html,flags=re.S)
    html=re.sub(r'<div class="byline">.*?</div>',byline,html,flags=re.S)
    def methodology(match):
        block=match[0]
        # These exact legacy paragraphs were template defaults, not an evidence
        # ledger. Keep substantive article prose and actual linked sources intact.
        block=re.sub(r'<p>Hiring stages reflect publicly listed career pages, candidate reports,.*?</p>',
                     '<p>Hiring advice is general preparation guidance unless a specific employer source is linked. Indexed listings are a snapshot, not a guarantee that a vacancy remains open. Check the original posting.</p>',block,flags=re.S)
        block=re.sub(r'<p>Question lists and frameworks are curated by .*?</p>',
                     '<p>Questions and answer frameworks are preparation suggestions, not verified candidate reports or a confirmed interview sequence. Consult the employer and the linked sources for role-specific requirements.</p>',block,flags=re.S)
        block=re.sub(r'\b(?:Updated|Reviewed) \d{4}-\d{2}-\d{2}\. ?','',block)
        for claim in ['Public interview guides (Exponent, company blogs)','STAR/CIRCLES frameworks, standard PM/eng practice','India-specific hiring patterns from recruiter interviews','Company career pages and public job boards','knok live role index']:
            block=block.replace('<li>'+claim+'</li>','')
        block=re.sub(r"<ul class='eeat-sources__list'>\s*</ul>",'',block)
        return block
    html=re.sub(r'<div class="methodology reveal">.*?</div>',methodology,html,flags=re.S)
    return html

def run(root,apply=False):
    dates=publication_dates(json.loads((root/'publish/publish_log.json').read_text()))
    revision_file=root/'data/editorial_revisions.json'
    revisions=json.loads(revision_file.read_text()) if revision_file.exists() else {}
    count=missing=changed=0
    for path in sorted((root/'output/blog').glob('*.html')):
        if path.name=='index.html': continue
        text=path.read_text(); count+=1
        published=dates.get(path.stem,''); missing+=not bool(published)
        after=normalize(text,published,revisions.get(path.stem,''))
        if after!=text:
            changed+=1
            if apply: path.write_text(after)
    print(json.dumps(dict(pages=count,missing_publication_record=missing,changed=changed,applied=apply)))
    return changed

if __name__=='__main__':
    p=argparse.ArgumentParser(); p.add_argument('--apply',action='store_true'); p.add_argument('--root',type=Path,default=ROOT)
    a=p.parse_args(); run(a.root,a.apply)
