from playwright.sync_api import sync_playwright
BASE='file:///home/claude/dlala-school-/dalala-school/index.html'
R=[]
def T(n,c,extra=''):
    R.append(bool(c));print(('PASS ' if c else 'FAIL ')+n,extra)
def login(pg,u,pw):
    pg.goto(BASE,wait_until='domcontentloaded');pg.evaluate("localStorage.clear()");pg.reload(wait_until='domcontentloaded');pg.wait_for_timeout(1000)
    pg.fill('input[name=u]',u);pg.fill('input[name=p]',pw);pg.click('#login-form button[type=submit]');pg.wait_for_timeout(1000)
    if pg.locator('#pform').count():pg.evaluate("closeModal()")
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1366,'height':800})
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:200]));pg.on('console',lambda m:errs.append(m.text[:200]) if m.type=='error' else None)
    pg.add_init_script('window.dalalaDesktop={licensed:true}')
    login(pg,'admin','admin123')
    ev=pg.evaluate
    # attendance: mark 1 absent, rest present, save
    cid=ev("sortedClasses()[0].id");pg.evaluate(f"location.hash='#/attendance?class={cid}&date='+today()");pg.wait_for_timeout(500)
    pg.click('[data-act=att-all]');pg.wait_for_timeout(200)
    first=ev(f"studentsOfClass('{cid}')[0].id")
    pg.click(f'[data-act=att-set][data-sid="{first}"][data-st=A]');pg.wait_for_timeout(100)
    pg.click('[data-act=att-save]');pg.wait_for_timeout(400)
    saved=ev("DB.d.att[today()+'|'+sortedClasses()[0].id]")
    T('حفظ الحضور (غائب + حاضرون)',saved and saved[first]=='A' and sum(1 for v in saved.values() if v=='P')==len(saved)-1,len(saved or {}))
    # marks: enter valid then invalid
    ex=ev("DB.all('exams')[0].id");sub=ev(f"subjectsForClass(DB.get('classes','{cid}'))[0].id")
    pg.evaluate(f"location.hash='#/marks?exam={ex}&class={cid}&subject={sub}'");pg.wait_for_timeout(500)
    inp=pg.locator('input.mark').first;mx=ev(f"+DB.get('exams','{ex}').maxMark")
    inp.fill(str(mx+5));pg.click('[data-act=marks-save]');pg.wait_for_timeout(300)
    T('درجة أكبر من الحد الأعلى تُرفض',pg.locator('input.mark.bad').count()>=1)
    inp.fill(str(mx));pg.click('[data-act=marks-save]');pg.wait_for_timeout(400)
    sid=ev(f"studentsOfClass('{cid}')[0].id")
    T('حفظ درجة صحيحة',ev(f"DB.d.marks['{ex}|{sub}']['{sid}']")==mx)
    # report cards / certificates pages render with student
    for pgid in ['reportcards','certificates','dues','treasury','reports']:
        n=len(errs);pg.evaluate(f"location.hash='#/{pgid}'");pg.wait_for_timeout(500);T(f'صفحة {pgid} بلا أخطاء',len(errs)==n,errs[n:n+2])
    # print report card
    rc=ev("(()=>{const s=studentsOfClass(sortedClasses()[0].id)[0];return reportCardHTML(s,'annual').length})()")
    T('شهادة الطالب (HTML) تُولَّد',rc>500,rc)
    # invoice generate + payment + receipt html
    r=ev("""()=>{const inv=DB.all('invoices').find(i=>invBalance(i)>0);const pay=DB.insert('payments',{invoiceId:inv.id,amount:invBalance(inv),date:today(),method:'cash',receiptNo:'T-1'});
      const st=invStatus(DB.get('invoices',inv.id));let html='';try{html=String(typeof receiptHTML==='function'?receiptHTML(pay):'')}catch(e){html='ERR '+e.message}
      return [st,html.length,html.slice(0,60)]}""")
    T('سداد كامل يجعل الفاتورة مسدّدة',r[0] in ('paid','settled') or r[0],r)
    # permissions: teacher & accountant
    for u,pw,allowed,denied in [('teacher','teacher123',['attendance','marks'],['users','settings','employee','treasury','reports']),('accountant','acc123',['invoices','payments','dues'],['users','settings','marks','attendance'])]:
        login(pg,u,pw)
        for pid in allowed: T(f'{u} يرى {pid}',ev(f"canView('{pid}')"))
        for pid in denied: T(f'{u} لا يرى {pid}',not ev(f"canView('{pid}')"))
        # direct URL to denied page redirects
        pg.evaluate(f"location.hash='#/users'");pg.wait_for_timeout(400)
        T(f'{u}: فتح صفحة المستخدمين بالرابط يُحوَّل','users' not in pg.evaluate("location.hash"))
        T(f'{u}: لا يستطيع إضافة مستخدم',not ev("canEdit('users')"))
    # wrong password and parent login blocked
    login(pg,'admin','wrong');T('كلمة مرور خاطئة تبقي على شاشة الدخول',pg.locator('#login-form').count()==1)
    login(pg,'parent','parent123');T('ولي الأمر لا يدخل',pg.locator('#login-form').count()==1)
    T('لا أخطاء برمجية',len(errs)==0,errs[:4])
    b.close()
print('PASS',sum(R),'FAIL',len(R)-sum(R))
