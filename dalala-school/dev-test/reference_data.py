from playwright.sync_api import sync_playwright
R=[]
def T(n,c,x=''):
    R.append(bool(c));print(('PASS ' if c else 'FAIL ')+n,x)
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1366,'height':800})
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:200]))
    pg.add_init_script('window.dalalaDesktop={licensed:true}')
    pg.goto('file:///home/claude/dlala-school-/dalala-school/index.html',wait_until='domcontentloaded');pg.wait_for_timeout(1200)
    pg.fill('input[name=u]','admin');pg.fill('input[name=p]','admin123');pg.click('#login-form button[type=submit]');pg.wait_for_timeout(1000);pg.evaluate("closeModal()")
    ev=pg.evaluate
    # finance mode + wipe through the real button
    ev("S().mode='finance';DB.save();render()");pg.evaluate("location.hash='#/settings'");pg.wait_for_timeout(500)
    pg.click('[data-act=wipe]');pg.wait_for_timeout(300);pg.click('#modal-root .btn.danger, #modal-root .btn.primary:last-child');pg.wait_for_timeout(600)
    c=ev("({s:DB.all('students').length,inv:DB.all('invoices').length,emp:DB.all('employees').length,sub:DB.all('subjects').length,cls:DB.all('classes').length,ft:DB.all('feeTypes').length,ev:DB.all('events').length,users:DB.all('users').length,mode:S().mode})")
    print(c)
    T('المسح يحذف الطلاب والفواتير والموظفين',c['s']==0 and c['inv']==0 and c['emp']==0)
    T('البيانات العامة باقية: 18 مادة و24 فصلاً و6 أنواع رسوم وعطلتان',c['sub']==18 and c['cls']==24 and c['ft']==6 and c['ev']==2,c)
    T('حساب المدير والنمط المالي باقيان',c['users']==1 and c['mode']=='finance')
    # in finance mode now: can add a student with a class, and an invoice
    pg.evaluate("location.hash='#/students'");pg.wait_for_timeout(400);pg.click('[data-act=crud-add][data-key=students]');pg.wait_for_timeout(300)
    cid=ev("sortedClasses()[0].id")
    pg.fill('#mform [name=name]','طالب مالي جديد');pg.select_option('#mform [name=gender]','male');pg.select_option('#mform [name=classId]',cid)
    pg.fill('#mform [name=guardianName]','محمد علي سالم');pg.fill('#mform [name=guardianPhone]','0912345678');pg.click('button[type=submit][form=mform]');pg.wait_for_timeout(400)
    T('إضافة طالب بعد المسح في النمط المالي',ev("DB.all('students').length")==1)
    pg.evaluate("location.hash='#/invoices'");pg.wait_for_timeout(400);pg.click('[data-act=crud-add][data-key=invoices]');pg.wait_for_timeout(300)
    opts=ev("[...document.querySelectorAll('#mform select[name=feeTypeId] option')].length")
    T('فاتورة جديدة: أنواع الرسوم متاحة للاختيار',opts>=6,opts);pg.evaluate("closeModal()")
    # idempotent load
    r1=ev("DB.loadReference()");T('تحميل البيانات العامة مرة ثانية لا يضيف شيئاً',sum(r1.values())==0,r1)
    # load after deleting some: adds only missing; keeps edited
    ev("DB.update('feeTypes',DB.all('feeTypes')[0].id,{amount:9999});DB.remove('subjects',DB.all('subjects')[0].id)")
    r2=ev("DB.loadReference()");T('يضيف الناقص فقط',r2['subjects']==1 and r2['feeTypes']==0 and r2['classes']==0,r2)
    T('لا يغيّر ما عدّلته',ev("DB.all('feeTypes')[0].amount")==9999)
    # button works
    ev("DB.remove('classes',DB.all('classes')[0].id)");pg.evaluate("location.hash='#/settings'");pg.wait_for_timeout(400)
    pg.click('[data-act=load-ref]');pg.wait_for_timeout(400);T('زر التحميل يعيد الفصل المحذوف',ev("DB.all('classes').length")==24)
    T('لا أخطاء',len(errs)==0,errs[:3])
    b.close()
print('PASS',sum(R),'FAIL',len(R)-sum(R))
