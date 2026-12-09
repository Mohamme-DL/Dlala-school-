from playwright.sync_api import sync_playwright
BASE='file:///home/claude/dlala-school-/dalala-school/index.html'
R=[]
def T(n,c,x=''):
    R.append(bool(c));print(('PASS ' if c else 'FAIL ')+n,x)
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1366,'height':800})
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:200]))
    pg.add_init_script('window.dalalaDesktop={licensed:true}')
    pg.goto(BASE,wait_until='domcontentloaded');pg.wait_for_timeout(1200)
    pg.fill('input[name=u]','admin');pg.fill('input[name=p]','admin123');pg.click('#login-form button[type=submit]');pg.wait_for_timeout(1000);pg.evaluate("closeModal()")
    ev=pg.evaluate
    def attempt(key,id):
        ev(f"deleteRecord('{key}','{id}')");pg.wait_for_timeout(250)
        if pg.locator('#modal-root.open').count(): pg.click('#modal-root .btn.danger, #modal-root .btn.primary:last-child');pg.wait_for_timeout(300)
    cid=ev("DB.all('classes').find(c=>DB.all('students').some(s=>s.classId===c.id)).id");attempt('classes',cid)
    T('فصل فيه طلاب: الحذف ممنوع',ev(f"!!DB.get('classes','{cid}')") and ev("DB.all('students').filter(s=>!DB.get('classes',s.classId)).length")==0)
    T('رسالة المنع تظهر',pg.locator('.toast, #toast-root, [class*=toast]').filter(has_text='لا يمكن الحذف').count()>=1)
    sid=ev("DB.all('students').find(s=>DB.all('invoices').some(i=>i.studentId===s.id)).id");attempt('students',sid)
    T('طالب عليه فواتير: الحذف ممنوع',ev(f"!!DB.get('students','{sid}')"))
    ft=ev("DB.all('feeTypes').find(f=>DB.all('invoices').some(i=>i.feeTypeId===f.id)).id");attempt('feeTypes',ft)
    T('نوع رسم مستخدم: الحذف ممنوع',ev(f"!!DB.get('feeTypes','{ft}')"))
    sb=ev("Object.keys(DB.d.marks)[0].split('|')[1]");attempt('subjects',sb)
    T('مادة لها درجات: الحذف ممنوع',ev(f"!!DB.get('subjects','{sb}')"))
    # unreferenced records still deletable
    ev("DB.insert('classes',{id:'zz1',grade:1,section:'ز',track:'general',year:'2026'})");attempt('classes','zz1')
    T('فصل فارغ يُحذف بنجاح',ev("!DB.get('classes','zz1')"))
    ev("DB.insert('students',{id:'zz2',name:'مؤقت',gender:'male',classId:'"+cid+"',guardianName:'أ ب ج',guardianPhone:'0912345678',status:'active'})");attempt('students','zz2')
    T('طالب بلا فواتير يُحذف',ev("!DB.get('students','zz2')"))
    ev("DB.insert('books',{id:'zb',title:'ك',copies:1})");attempt('books','zb');T('كتاب بلا إعارة يُحذف',ev("!DB.get('books','zb')"))
    T('لا أخطاء',len(errs)==0,errs[:3])
    b.close()
print('PASS',sum(R),'FAIL',len(R)-sum(R))
