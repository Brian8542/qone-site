#!/usr/bin/env python3
"""Static audit for qone-site. Usage: audit.py <repo_root> <out_dir>"""
import sys, os, re, json, collections
from html.parser import HTMLParser
from urllib.parse import urlsplit, unquote
root=os.path.abspath(sys.argv[1]); out=sys.argv[2]; os.makedirs(out,exist_ok=True)
HOSTS={'www.qone.kr','qone.kr'}
redirects=set()
try:
    for l in open(os.path.join(root,'_redirects')):
        p=l.split()
        if p and not p[0].startswith('#'): redirects.add(p[0].rstrip('/'))
except FileNotFoundError: pass
class P(HTMLParser):
    def __init__(s):
        super().__init__(convert_charrefs=True)
        s.links=[];s.ids=set();s.title=None;s._t=False;s.meta={};s.canon=[];s.hreflang={};s.h1=0;s.imgs=0;s.noalt=[];s.lang=None
        s.viewport=None;s.jsonld=[];s._j=False;s._jb='';s.robots=None;s.nolabel=0;s.emptya=0;s._a=None;s.iframes_notitle=0;s.btn_noname=0;s._btn=None;s.inputs=[];s.labels_for=set();s.noimgdim=0;s.nolazy=0
    def handle_starttag(s,t,a):
        d=dict(a)
        if d.get('id'): s.ids.add(d['id'])
        if t=='a' and d.get('name'): s.ids.add(d['name'])
        if t=='html': s.lang=d.get('lang')
        if t=='title': s._t=True; s.title=''
        if t=='meta':
            n=(d.get('name') or d.get('property') or '').lower()
            if n: s.meta[n]=d.get('content','')
        if t=='link':
            rel=(d.get('rel') or '').lower()
            if 'canonical' in rel: s.canon.append(d.get('href',''))
            if 'alternate' in rel and d.get('hreflang'): s.hreflang[d['hreflang']]=d.get('href','')
            if d.get('href'): s.links.append(('link',d['href'],s.getpos()[0]))
        if t=='h1': s.h1+=1
        if t=='img':
            s.imgs+=1
            if 'alt' not in d: s.noalt.append((d.get('src','')[:90],s.getpos()[0]))
            if not (d.get('width') and d.get('height')): s.noimgdim+=1
        if t=='iframe' and not d.get('title'): s.iframes_notitle+=1
        if t=='script' and (d.get('type') or '').lower()=='application/ld+json': s._j=True; s._jb=''
        if t in('a','area') and d.get('href') is not None: s.links.append(('a',d['href'],s.getpos()[0]))
        if t=='a': s._a={'txt':'','aria':d.get('aria-label') or d.get('title') or d.get('aria-labelledby'),'img':False,'line':s.getpos()[0],'href':d.get('href')}
        if t=='button': s._btn={'txt':'','aria':d.get('aria-label') or d.get('title') or d.get('aria-labelledby'),'img':False,'line':s.getpos()[0]}
        if t=='img' or t=='svg':
            lab=d.get('alt') or d.get('aria-label')
            for c in (s._a,s._btn):
                if c is not None and (lab or t=='svg' and d.get('aria-label')): c['img']=True
        if t in('img','script','source','video','audio','iframe','embed','track','input'):
            for k in('src','poster','data-src'):
                if d.get(k): s.links.append((t,d[k],s.getpos()[0]))
        for k in('srcset','data-srcset'):
            if d.get(k):
                for part in d[k].split(','):
                    u=part.strip().split(' ')[0]
                    if u: s.links.append((t+'[srcset]',u,s.getpos()[0]))
        if t=='label' and d.get('for'): s.labels_for.add(d['for'])
        if t in('input','select','textarea'):
            ty=(d.get('type') or 'text').lower()
            if ty not in('hidden','submit','button','image','reset'):
                s.inputs.append((d.get('id'),d.get('aria-label') or d.get('aria-labelledby') or d.get('title'),d.get('name'),s.getpos()[0]))
    def handle_endtag(s,t):
        if t=='title': s._t=False
        if t=='script' and s._j: s._j=False; s.jsonld.append(s._jb)
        if t=='a' and s._a is not None:
            if not s._a['txt'].strip() and not s._a['aria'] and not s._a['img'] and s._a['href'] is not None: s.emptya+=1; s.emptya_ex=getattr(s,'emptya_ex',[])+[(s._a['href'],s._a['line'])]
            s._a=None
        if t=='button' and s._btn is not None:
            if not s._btn['txt'].strip() and not s._btn['aria'] and not s._btn['img']: s.btn_noname+=1
            s._btn=None
    def handle_data(s,d):
        if s._t: s.title+=d
        if s._j: s._jb+=d
        if s._a is not None: s._a['txt']+=d
        if s._btn is not None: s._btn['txt']+=d
def url_of(rel):
    if rel.endswith('index.html'): rel=rel[:-10]
    return 'https://www.qone.kr/'+rel
def resolve(page_rel,href):
    """return (kind, target_rel, frag) ; kind in internal/external/skip"""
    h=href.strip()
    if not h or h.startswith(('mailto:','tel:','javascript:','data:','sms:','blob:','about:')): return ('skip',None,None)
    u=urlsplit(h)
    if u.scheme in('http','https') or h.startswith('//'):
        if u.netloc.lower() not in HOSTS: return ('external',h,None)
        path=u.path or '/'
    elif u.scheme: return ('skip',None,None)
    else:
        path=u.path
        if path=='' : return ('frag',page_rel,u.fragment)
        if not path.startswith('/'):
            base=os.path.dirname(page_rel)
            path='/'+os.path.normpath(os.path.join(base,path)).replace('\\','/')
            if u.path.endswith('/') and not path.endswith('/'): path+='/'
            if path.startswith('/..'): return ('internal','__OUTSIDE__'+path,u.fragment)
    return ('internal',unquote(path),u.fragment)
def exists(path):
    p=path.lstrip('/')
    full=os.path.join(root,p)
    if path.endswith('/') or p=='':
        return os.path.isfile(os.path.join(full,'index.html'))
    if os.path.isfile(full): return True
    if os.path.isdir(full): return 'dir-noslash' if os.path.isfile(os.path.join(full,'index.html')) else False
    if os.path.isfile(full+'.html'): return True
    return False
pages={}
files=[]
for dp,dn,fn in os.walk(root):
    dn[:]=[d for d in dn if d!='.git']
    for f in fn:
        if f.endswith('.html'): files.append(os.path.relpath(os.path.join(dp,f),root))
files.sort()
broken=[];noslash=[];extern=collections.Counter();fragbad=[]
seo=[]
for rel in files:
    src=open(os.path.join(root,rel),encoding='utf-8',errors='replace').read()
    p=P()
    try: p.feed(src)
    except Exception as e: seo.append({'page':rel,'issue':'parse-error','detail':str(e)}); continue
    pages[rel]=p
    p.size=len(src.encode())
for rel,p in pages.items():
    for tag,href,line in p.links:
        kind,t,frag=resolve(rel,href)
        if kind=='external': extern[t]+=1
        elif kind=='internal':
            if t.rstrip('/') in redirects: continue
            e=exists(t)
            if e is False: broken.append((rel,line,tag,href))
            elif e=='dir-noslash': noslash.append((rel,line,tag,href))
            elif frag and tag=='a':
                tr=t.lstrip('/'); tr=tr+'index.html' if (tr.endswith('/') or tr=='') else tr
                if tr in pages and frag not in pages[tr].ids and not frag.startswith(':~:'): fragbad.append((rel,line,href))
        elif kind=='frag':
            if frag and frag not in p.ids and frag not in('top',) : fragbad.append((rel,line,href))
def area(rel):
    s=rel.split('/')
    if s[0] in('ko','ja','ru','cushioni','yiwu','cos'+'tco'): return s[0]
    return 'en'
def w(name,rows):
    with open(os.path.join(out,name),'w') as f:
        for r in rows: f.write('\t'.join(str(x) for x in r)+'\n')
w('broken_links.tsv',[(area(r[0]),)+r for r in broken])
w('dir_noslash_links.tsv',[(area(r[0]),)+r for r in noslash])
w('bad_fragments.tsv',[(area(r[0]),)+r for r in fragbad])
w('external_links.tsv',sorted(((c,u) for u,c in extern.items()),reverse=True))
# SEO
issues=[]
titles=collections.defaultdict(list);descs=collections.defaultdict(list)
for rel,p in pages.items():
    a=area(rel); I=lambda k,d='':issues.append((a,rel,k,d))
    robots=(p.meta.get('robots') or '').lower()
    noindex='noindex' in robots
    if not p.lang: I('no-html-lang')
    if p.title is None or not p.title.strip(): I('no-title')
    else:
        t=p.title.strip(); titles[t].append(rel)
        if len(t)>70: I('title-long',f'{len(t)}: {t}')
        if len(t)<15: I('title-short',t)
    d=p.meta.get('description')
    if not noindex:
        if not d or not d.strip(): I('no-meta-description')
        else:
            descs[d.strip()].append(rel)
            if len(d)>200: I('desc-long',f'{len(d)}')
            if len(d)<50: I('desc-short',d)
            if re.search(r'\b(to|from|in|of|and|the|our|own|major|with|for|a)\.?$',d.strip()) and not d.strip().endswith(('.','!','?','。')): I('desc-truncated?',d[-60:])
        if not p.canon: I('no-canonical')
        elif len(p.canon)>1: I('multi-canonical',str(p.canon))
        else:
            c=p.canon[0]
            if c!=url_of(rel): I('canonical-not-self',f'{c} != {url_of(rel)}')
            k,t,_=resolve(rel,c)
            if k=='internal' and exists(t) is not True: I('canonical-broken',c)
    if 'viewport' not in p.meta: I('no-viewport')
    if p.h1==0: I('no-h1')
    if p.h1>1: I('multi-h1',p.h1)
    if p.noalt: I('img-no-alt',f'{len(p.noalt)} e.g. {p.noalt[0]}')
    if p.emptya: I('link-no-accessible-name',f'{p.emptya} e.g. {getattr(p,"emptya_ex",[("",0)])[0]}')
    if p.btn_noname: I('button-no-accessible-name',p.btn_noname)
    if p.iframes_notitle: I('iframe-no-title',p.iframes_notitle)
    unl=[i for i in p.inputs if not i[1] and not (i[0] and i[0] in p.labels_for)]
    if unl: I('form-control-no-label',f'{len(unl)} e.g. name={unl[0][2]} line {unl[0][3]}')
    for j in p.jsonld:
        try: json.loads(j)
        except Exception as e: I('jsonld-invalid',str(e)[:80])
    if 'og:title' not in p.meta and not noindex: I('no-og-title')
    if 'og:image' not in p.meta and not noindex: I('no-og-image')
    for hl,h in p.hreflang.items():
        k,t,_=resolve(rel,h)
        if k=='internal':
            if exists(t) is not True: I('hreflang-broken',f'{hl} {h}')
            else:
                tr=t.lstrip('/'); tr=tr+'index.html' if (tr.endswith('/') or tr=='') else tr
                if tr in pages and url_of(rel) not in pages[tr].hreflang.values(): I('hreflang-no-return',f'{hl} {h}')
    if p.hreflang and url_of(rel) not in p.hreflang.values() and not noindex: I('hreflang-no-self')
    if p.noimgdim: I('img-no-dimensions',f'{p.noimgdim}/{p.imgs}')
    if p.size>300000: I('html-large',p.size)
for t,l in titles.items():
    if len(l)>1:
        for r in l: issues.append((area(r),r,'dup-title',f'{len(l)}x: {t[:80]}'))
for t,l in descs.items():
    if len(l)>1:
        for r in l: issues.append((area(r),r,'dup-description',f'{len(l)}x'))
# sitemaps
sm=set()
for f in os.listdir(root):
    if f.startswith('sitemap') and f.endswith('.xml') and f!='sitemap-images.xml':
        for u in re.findall(r'<loc>([^<]+)</loc>',open(os.path.join(root,f),encoding='utf-8').read()):
            if u.endswith('.xml'): continue
            sm.add(u)
            k,t,_=resolve('index.html',u)
            if k=='internal' and exists(t) is not True: issues.append(('infra',f,'sitemap-url-missing-file',u))
for rel,p in pages.items():
    robots=(p.meta.get('robots') or '').lower()
    if 'noindex' in robots:
        if url_of(rel) in sm: issues.append((area(rel),rel,'noindex-in-sitemap',''))
    elif url_of(rel) not in sm and rel not in('404.html',) and not rel.startswith('yandex_'): issues.append((area(rel),rel,'not-in-sitemap',''))
issues.sort()
w('seo_a11y_issues.tsv',issues)
c=collections.Counter((i[0],i[2]) for i in issues)
with open(os.path.join(out,'SUMMARY.txt'),'w') as f:
    f.write(f'pages={len(pages)} broken={len(broken)} dir_noslash={len(noslash)} bad_fragments={len(fragbad)} external_unique={len(extern)}\n')
    bc=collections.Counter(area(b[0]) for b in broken); f.write('broken by area: '+str(dict(bc))+'\n')
    fc=collections.Counter(area(b[0]) for b in fragbad); f.write('bad fragments by area: '+str(dict(fc))+'\n')
    for (a,k),n in sorted(c.items()): f.write(f'{a}\t{k}\t{n}\n')
print(open(os.path.join(out,'SUMMARY.txt')).read())
