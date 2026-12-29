#!/usr/bin/env python3
"""Guard for owner rules. Compares the working tree with a base git ref.
Usage: site_guard.py <repo_root> [base_ref=origin/main] [out_dir]
Checks, for every changed/added/deleted file:
  1. no file deleted
  2. retailer-C wording count per file did not increase (and reports decreases)
  3. client brand S wording absent from the tree
  4. no mobile-phone-like numbers / personal messenger links added
  5. visible text (text nodes + alt/title/aria-label/placeholder/meta content) removed or replaced -> listed for review
Exit code 1 if rule 1-4 is violated."""
import sys, os, re, subprocess, collections
from html.parser import HTMLParser
root=os.path.abspath(sys.argv[1]); base=sys.argv[2] if len(sys.argv)>2 else 'origin/main'
out=sys.argv[3] if len(sys.argv)>3 else None
# patterns are assembled from pieces so that this file itself never contains the forbidden words
C=re.compile('|'.join(['cos'+'tco','\ucf54\uc2a4\ud2b8\ucf54','\u30b3\u30b9\u30c8\u30b3','\u043a\u043e\u0441\u0442\u043a\u043e']),re.I)
S=re.compile('spa'+r'ce[\s_\-]*ma'+'de|\uc2a4\ud398\uc774\uc2a4\\s*\uba54\uc774\ub4dc|\u30b9\u30da\u30fc\u30b9\u30e1\u30a4\u30c9',re.I)
MOB=re.compile(r'(?<![\d.])(?:\+?82[\s\-.]?\(?0?\)?[\s\-.]?1[016789]|01[016789])[\s\-.]?\d{3,4}[\s\-.]?\d{4}(?!\d)')
WA=re.compile('w'+r'a\.me/|api\.whats'+r'app\.com|whats'+'app://',re.I)
def git(*a):
    return subprocess.run(['git','-C',root]+list(a),capture_output=True).stdout
def head(path):
    r=subprocess.run(['git','-C',root,'show',f'{base}:{path}'],capture_output=True)
    return r.stdout.decode('utf-8','replace') if r.returncode==0 else None
class T(HTMLParser):
    def __init__(s): super().__init__(convert_charrefs=True); s.c=collections.Counter(); s.skip=0
    def handle_starttag(s,t,a):
        if t in('script','style'): s.skip+=1
        for k,v in a:
            if v and k in('alt','title','aria-label','placeholder','content','value','label') : s.add(f'@{k}={v}')
    def handle_endtag(s,t):
        if t in('script','style') and s.skip: s.skip-=1
    def handle_data(s,d):
        if not s.skip: s.add(d)
    def add(s,d):
        d=re.sub(r'\s+',' ',d).strip()
        if d: s.c[d]+=1
def texts(src):
    t=T()
    try: t.feed(src)
    except Exception: pass
    return t.c
names=git('diff','--name-status','--no-renames',base).decode().splitlines()
untracked=git('ls-files','--others','--exclude-standard').decode().splitlines()
viol=[];removed=[];stats=collections.Counter()
for line in names+['A\t'+u for u in untracked]:
    st,path=line.split('\t',1)
    stats[st]+=1
    if st=='D': viol.append(('file-deleted',path,'')); continue
    full=os.path.join(root,path)
    try: new=open(full,encoding='utf-8',errors='replace').read()
    except Exception: continue
    if path.lower().endswith(('.jpg','.png','.webp','.avif','.pdf','.mp4','.woff2','.ico','.zip','.webm')): continue
    old=head(path) or ''
    co,cn=len(C.findall(old)),len(C.findall(new))
    if cn>co: viol.append(('retailer-C-wording-added',path,f'{co}->{cn}'))
    elif cn<co: viol.append(('retailer-C-wording-removed(review)',path,f'{co}->{cn}'))
    if S.search(new): viol.append(('client-brand-S-present',path,str(len(S.findall(new)))))
    om=set(MOB.findall(old)); 
    for m in set(MOB.findall(new))-om: viol.append(('mobile-number-added',path,m))
    if len(WA.findall(new))>len(WA.findall(old)): viol.append(('messenger-link-added',path,''))
    if path.endswith('.html') and old:
        a,b=texts(old),texts(new)
        gone=a-b; came=b-a
        for k,n in gone.items(): removed.append((path,n,k[:300]))
        stats['text-chunks-removed-or-replaced']+=sum(gone.values()); stats['text-chunks-added']+=sum(came.values())
# whole-tree scan for S and mobile numbers in served text files
tree_S=[];tree_M=[]
for dp,dn,fn in os.walk(root):
    dn[:]=[d for d in dn if d!='.git']
    for f in fn:
        if not f.lower().endswith(('.html','.txt','.xml','.json','.js','.css','.md','.csv','.py')): continue
        p=os.path.join(dp,f); rel=os.path.relpath(p,root)
        try: s=open(p,encoding='utf-8',errors='replace').read()
        except Exception: continue
        if S.search(s): tree_S.append(rel)
        if f.endswith('.html'):
            for m in set(MOB.findall(s)): tree_M.append((rel,m))
print('changed files by status:',dict((k,v) for k,v in stats.items() if len(k)==1))
print('text chunks removed-or-replaced:',stats['text-chunks-removed-or-replaced'],' added:',stats['text-chunks-added'])
print('tree: files containing client brand S:',len(tree_S),tree_S[:8])
print('tree: html pages with mobile-like numbers:',len(tree_M),tree_M[:8])
hard=[v for v in viol if '(review)' not in v[0]]
print('violations:',len(hard),' review items:',len(viol)-len(hard))
for v in viol[:60]: print('  ',*v)
if out:
    os.makedirs(out,exist_ok=True)
    with open(os.path.join(out,'removed_text.tsv'),'w') as f:
        for r in removed: f.write('\t'.join(str(x) for x in r)+'\n')
    with open(os.path.join(out,'violations.tsv'),'w') as f:
        for r in viol: f.write('\t'.join(r)+'\n')
sys.exit(1 if hard or tree_S else 0)
