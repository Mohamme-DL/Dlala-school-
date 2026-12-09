from playwright.sync_api import sync_playwright
BASE='file:///home/claude/dlala-school-/dalala-school/index.html'
R=[]
def T(n,c,extra=''):
    R.append(bool(c));print(('PASS ' if c else 'FAIL ')+n,extra)
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1366,'height':800})
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:200]));pg.on('console',lambda m:errs.append(m.text[:200]) if m.type=='error' else None)
    pg.add_init_script('window.dalalaDesktop={licensed:true}')
    pg.goto(BASE,wait_until='domcontentloaded');pg.wait_for_timeout(1200)
    pg.fill('input[name=u]','admin');pg.fill('input[name=p]','admin123');pg.click('#login-form button[type=submit]');pg.wait_for_timeout(1200)
    T('نافذة تغيير كلمة المرور الافتراضية تظهر',pg.locator('#pform').count()==1)
    pg.evaluate("closeModal()")
    ents=pg.evaluate("Object.keys(ENT)")
    print('كيانات',ents)
    # generic sweep: page → add form → empty submit → cancel → export dialog
    for k in ents:
        pg.evaluate(f"location.hash='#/{k}'");pg.wait_for_timeout(300)
        n0=len(errs)
        has=pg.locator(f'[data-act=crud-add][data-key={k}]').count()
        if has:
            pg.click(f'[data-act=crud-add][data-key={k}]');pg.wait_for_timeout(250)
            ok_form=pg.locator('#mform').count()==1
            pg.click('button[type=submit][form=mform]');pg.wait_for_timeout(200)
            shown=pg.locator('#mform .form-err:not([hidden])').count()==1
            pg.evaluate("closeModal()")
            T(f'{k}: نموذج الإضافة + رسالة الحقول المطلوبة',ok_form and shown,'' if shown else '(لا رسالة؛ قد لا توجد حقول مطلوبة)')
        if pg.locator(f'[data-act=crud-export][data-key={k}]').count():
            pg.click(f'[data-act=crud-export][data-key={k}]');pg.wait_for_timeout(300)
            T(f'{k}: نافذة التصدير',pg.locator('#modal-root.open').count()==1)
            pg.evaluate("closeModal()")
        T(f'{k}: بلا أخطاء',len(errs)==n0,errs[n0:n0+2])
    # students: create with bad NID then good
    pg.evaluate("location.hash='#/students'");pg.wait_for_timeout(300)
    pg.click('[data-act=crud-add][data-key=students]');pg.wait_for_timeout(250)
    cls=pg.evaluate("DB.all('classes')[0].id")
    def fill(nid):
        pg.fill('#mform [name=name]','طالب اختبار شامل');pg.select_option('#mform [name=gender]','male');pg.select_option('#mform [name=classId]',cls)
        pg.fill('#mform [name=guardianName]','محمد علي سالم');pg.fill('#mform [name=guardianPhone]','0912345678')
        pg.fill('#mform [name=dob]','2014-05-01');pg.fill('#mform [name=nationalId]',nid)
        pg.click('button[type=submit][form=mform]');pg.wait_for_timeout(300)
    n=pg.evaluate("DB.all('students').length")
    fill('119900123456')
    T('رقم وطني غير مطابق لسنة الميلاد يُرفض',pg.locator('#mform .form-err:not([hidden])').count()==1 and pg.evaluate("DB.all('students').length")==n)
    fill('120140123456')
    T('رقم وطني صحيح يُقبل ويُحفظ الطالب',pg.evaluate("DB.all('students').length")==n+1)
    sid=pg.evaluate("DB.all('students').find(s=>s.name==='طالب اختبار شامل').id")
    pg.evaluate(f"location.hash='#/student/{sid}'");pg.wait_for_timeout(500)
    T('ملف الطالب يفتح',pg.locator('#app').inner_text().count('طالب اختبار شامل')>=1)
    # search
    pg.evaluate("location.hash='#/students'");pg.wait_for_timeout(300)
    pg.fill('[data-inp=crud-search][data-key=students]','اختبار شامل');pg.wait_for_timeout(500)
    T('البحث يجد الطالب',pg.locator('#crud-students tbody tr').count()==1,pg.locator('#crud-students tbody tr').count())
    # attendance
    pg.evaluate("location.hash='#/attendance'");pg.wait_for_timeout(500)
    T('الحضور: عرض فصل وطلاب',pg.locator('#app select').count()>=1)
    T('لا أخطاء في كل الجولة',len(errs)==0,errs[:4])
    b.close()
print('PASS',sum(R),'FAIL',len(R)-sum(R))
