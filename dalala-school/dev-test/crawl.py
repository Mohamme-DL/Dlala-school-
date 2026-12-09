import sys,re,json
from playwright.sync_api import sync_playwright
BASE='file:///home/claude/dlala-school-/dalala-school/index.html'
res={'err':[],'pages':{}}
def run(pg,user,pw,label):
    errs=[]
    pg.on('pageerror',lambda e:errs.append('PAGEERR '+str(e)[:200]))
    pg.on('console',lambda m:errs.append('CONSOLE '+m.text[:200]) if m.type=='error' else None)
    pg.add_init_script('window.dalalaDesktop={licensed:true}');
    pg.goto(BASE,wait_until='domcontentloaded');pg.evaluate("localStorage.clear()");pg.reload(wait_until='domcontentloaded');pg.wait_for_timeout(800)
    pg.fill('input[name=u]',user);pg.fill('input[name=p]',pw);pg.click('#login-form button[type=submit]');pg.wait_for_timeout(1200)
    ids=pg.evaluate("MENU.flatMap(g=>g.items.map(i=>i.id)).filter(id=>canView(id))")
    ids=list(dict.fromkeys(ids+['dues','treasury']))
    out={}
    for lang in ['ar','en']:
        pg.evaluate(f"setLang('{lang}')");pg.wait_for_timeout(300)
        for i in ids:
            pg.evaluate(f"location.hash='#/{i}'");pg.wait_for_timeout(350)
            n=len(errs)
            txt=pg.evaluate("document.querySelector('main, .content, #app').innerText.length")
            html=pg.evaluate("document.querySelector('#app').innerHTML")
            bad=[w for w in ['undefined','NaN','[object Object]'] if w in pg.evaluate("document.querySelector('#app').innerText")]
            out[f'{lang}:{i}']=(txt,bad)
    res['pages'][label]=out
    res['err']+= [label+': '+e for e in errs]
with sync_playwright() as p:
    b=p.chromium.launch()
    for u,pw,l in [('admin','admin123','admin'),('teacher','teacher123','teacher'),('accountant','acc123','accountant')]:
        pg=b.new_page(viewport={'width':1366,'height':800});run(pg,u,pw,l);pg.close()
    b.close()
for l,o in res['pages'].items():
    print(l,len(o),'pages; short/bad:',[(k,v) for k,v in o.items() if v[0]<80 or v[1]])
print('ERRORS',len(res['err']));[print(e) for e in res['err'][:25]]
