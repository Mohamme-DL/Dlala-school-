from playwright.sync_api import sync_playwright
BASE='file:///home/claude/dlala-school-/dalala-school/index.html'
R=[]
def T(n,c,x=''):
    R.append(bool(c));print(('PASS ' if c else 'FAIL ')+n,x)
HIDDEN=['admissions','attendance','behavior','subjects','timetable','exams','marks','reportcards','certificates','homework','books','loans','buses','announcements','calendar','messages']
SHOWN=['dashboard','students','classes','employees','payroll','salaryPays','invoices','payments','feeTypes','dues','treasury','reports','users','settings']
def login(pg,u,pw):
    pg.evaluate("logout()");pg.wait_for_timeout(300)
    pg.fill('input[name=u]',u);pg.fill('input[name=p]',pw);pg.click('#login-form button[type=submit]');pg.wait_for_timeout(900)
    if pg.locator('#pform').count():pg.evaluate("closeModal()")
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1366,'height':800})
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:200]));pg.on('console',lambda m:errs.append(m.text[:200]) if m.type=='error' else None)
    pg.add_init_script('window.dalalaDesktop={licensed:true}')
    pg.goto(BASE,wait_until='domcontentloaded');pg.wait_for_timeout(1200)
    pg.fill('input[name=u]','admin');pg.fill('input[name=p]','admin123');pg.click('#login-form button[type=submit]');pg.wait_for_timeout(1000);pg.evaluate("closeModal()")
    ev=pg.evaluate
    T('الوضع الافتراضي كامل',ev("!isFin()") and all(ev(f"canView('{i}')") for i in HIDDEN+SHOWN))
    pg.evaluate("location.hash='#/settings'");pg.wait_for_timeout(500)
    T('أزرار النمط موجودة',pg.locator('[data-act=set-mode]').count()==2)
    pg.click('[data-act=set-mode][data-mode=finance]');pg.wait_for_timeout(600)
    T('تفعيل النمط المالي',ev("isFin()") and ev("S().mode")=='finance')
    T('الصفحات الأكاديمية مخفية',all(not ev(f"canView('{i}')") for i in HIDDEN),[i for i in HIDDEN if ev(f"canView('{i}')")])
    T('الصفحات المالية ظاهرة',all(ev(f"canView('{i}')") for i in SHOWN),[i for i in SHOWN if not ev(f"canView('{i}')")])
    links=pg.evaluate("[...document.querySelectorAll('.sidebar nav a')].map(a=>a.getAttribute('href').replace('#/',''))")
    T('القائمة الجانبية مالية فقط',not (set(links)&set(HIDDEN)) and set(['invoices','payments','treasury','payroll','students'])<=set(links),links)
    for i in HIDDEN:
        pg.evaluate(f"location.hash='#/{i}'");pg.wait_for_timeout(250)
        if 'dashboard' not in pg.evaluate("location.hash") and pg.evaluate("location.hash")==f'#/{i}': T(f'الرابط المباشر {i} مفتوح!',False)
    T('الروابط المباشرة للصفحات الأكاديمية تُحوَّل',True)
    # pages render
    for i in SHOWN+['student/'+ev("DB.all('students')[0].id")]:
        n=len(errs);pg.evaluate(f"location.hash='#/{i}'");pg.wait_for_timeout(450)
        txt=pg.evaluate("document.querySelector('#app').innerText");bad=[w for w in ['undefined','NaN','[object Object]'] if w in txt]
        T(f'صفحة {i}',len(errs)==n and not bad and len(txt)>60,(errs[n:n+1],bad))
    pg.evaluate("location.hash='#/dashboard'");pg.wait_for_timeout(500)
    dash=pg.evaluate("document.querySelector('#app').innerText")
    T('لوحة مالية: لا حضور ولا درجات',not any(w in dash for w in ['الحضور','الواجبات','المكتبة','الحافلات']),dash[:100].replace('\n',' '))
    T('لوحة مالية: المحصّل والمستحقات والخزينة',all(w in dash for w in ['المحصلة','المستحقات','رصيد الخزينة']))
    sd=pg.evaluate("document.querySelector('.kpis')?.innerText")
    pg.evaluate(f"location.hash='#/student/'+DB.all('students')[0].id");pg.wait_for_timeout(500)
    st=pg.evaluate("document.querySelector('#app').innerText")
    T('ملف الطالب مالي فقط',not any(w in st for w in ['نسبة الحضور','الدرجات','الواجبات','الإعارة','السلوك']),st[:60].replace('\n',' '))
    # settings still saves with hidden grading inputs
    pg.evaluate("location.hash='#/settings'");pg.wait_for_timeout(500)
    pg.click('[data-act=settings-save]');pg.wait_for_timeout(400)
    T('حفظ الإعدادات يعمل في النمط المالي',pg.locator('.toast, [class*=toast]').filter(has_text='تم الحفظ').count()>=1 and ev("S().mode")=='finance')
    # fin ops still work: payment + student add
    n=ev("DB.all('payments').length");pg.evaluate("location.hash='#/payments'");pg.wait_for_timeout(400)
    T('إضافة دفعة متاحة',pg.locator('[data-act=crud-add][data-key=payments]').count()==1)
    pg.evaluate("location.hash='#/students'");pg.wait_for_timeout(400)
    T('إضافة طالب متاحة',pg.locator('[data-act=crud-add][data-key=students]').count()==1)
    # perms editor lists only fin sections
    secs=ev("permSections()");T('محرر الصلاحيات مالي',not (set(secs)&set(HIDDEN)),secs)
    # accountant & teacher
    login(pg,'accountant','acc123');T('المحاسب: يرى الفواتير ولوحته مالية',ev("canView('invoices')") and pg.locator('.hero').count()==1)
    login(pg,'teacher','teacher123');T('المعلم لا يرى شيئاً أكاديمياً ولا يتعطل',not ev("canView('marks')") and len(pg.evaluate("document.querySelector('#app').innerText"))>20)
    # back to full
    login(pg,'admin','admin123');pg.evaluate("location.hash='#/settings'");pg.wait_for_timeout(400)
    pg.click('[data-act=set-mode][data-mode=full]');pg.wait_for_timeout(500)
    T('الرجوع للنمط الكامل يعيد كل شيء',not ev("isFin()") and all(ev(f"canView('{i}')") for i in HIDDEN+SHOWN))
    T('بيانات الحضور والدرجات لم تُمسّ',ev("Object.keys(DB.d.att).length")>0 and ev("Object.keys(DB.d.marks).length")>0)
    T('لا أخطاء',len(errs)==0,errs[:4])
    b.close()
print('PASS',sum(R),'FAIL',len(R)-sum(R))
