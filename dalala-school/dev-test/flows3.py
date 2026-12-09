from playwright.sync_api import sync_playwright
BASE='file:///home/claude/dlala-school-/dalala-school/index.html'
R=[]
def T(n,c,x=''):
    R.append(bool(c));print(('PASS ' if c else 'FAIL ')+n,x)
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1366,'height':800})
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:200]));pg.on('console',lambda m:errs.append(m.text[:200]) if m.type=='error' else None)
    pg.add_init_script('window.dalalaDesktop={licensed:true}')
    pg.goto(BASE,wait_until='domcontentloaded');pg.wait_for_timeout(1200)
    pg.fill('input[name=u]','admin');pg.fill('input[name=p]','admin123');pg.click('#login-form button[type=submit]');pg.wait_for_timeout(1000);pg.evaluate("closeModal()")
    ev=pg.evaluate
    # payroll via UI
    pg.evaluate("location.hash='#/payroll'");pg.wait_for_timeout(500)
    n0=ev("DB.all('payroll').length")
    gp=pg.locator('[data-act=crud-tool][data-key=payroll]')
    T('زر توليد الرواتب موجود',gp.count()>=1)
    if gp.count():
        gp.first.click();pg.wait_for_timeout(300);pg.fill('#gp-form [name=m]','2031-01');pg.click('button[type=submit][form=gp-form]');pg.wait_for_timeout(400)
        n1=ev("DB.all('payroll').filter(p=>p.month==='2031-01').length");act=ev("DB.all('employees').filter(x=>x.status==='active'&&+x.salary>0).length")
        T('توليد رواتب شهر لكل موظف براتب',n1==act,(n1,act))
        gp.first.click();pg.wait_for_timeout(300);pg.fill('#gp-form [name=m]','2031-01');pg.click('button[type=submit][form=gp-form]');pg.wait_for_timeout(400)
        T('إعادة التوليد لا تكرّر',ev("DB.all('payroll').filter(p=>p.month==='2031-01').length")==n1)
    r=ev("""()=>{const pr=DB.all('payroll').find(p=>p.month==='2031-01');const net=payNet(pr);
      const a=DB.insert('salaryPays',{payrollId:pr.id,amount:net/2,date:today(),method:'cash',voucherNo:'V-T1'});const b1=payBal(DB.get('payroll',pr.id));
      DB.update('salaryPays',a.id,{voided:true});const b2=payBal(DB.get('payroll',pr.id));return [net,b1,b2,payPaid(DB.get('payroll',pr.id))]}""")
    T('دفعة راتب جزئية تخفّض المتبقي والإلغاء يعيده',abs(r[1]-r[0]/2)<0.01 and abs(r[2]-r[0])<0.01 and r[3]==0,r)
    # treasury numbers match
    t=ev("(()=>{const rows=treasuryRows().filter(r=>!r.voided);const i=rows.filter(r=>r.dir==='in').reduce((s,r)=>s+r.amount,0);const o=rows.filter(r=>r.dir==='out').reduce((s,r)=>s+r.amount,0);const pay=DB.all('payments').filter(p=>!p.voided).reduce((s,p)=>s+(+p.amount),0);return [i,pay]})()")
    T('الخزينة: مجموع المقبوضات = مجموع الدفعات',abs(t[0]-t[1])<0.01,t)
    # custom permissions
    ev("DB.insert('users',{username:'cust',name:'مخصص',role:'clerk',active:true,password:'cust123',perms:JSON.stringify(['v:students','v:dashboard'])})")
    pg.evaluate("logout()");pg.wait_for_timeout(500)
    pg.fill('input[name=u]','cust');pg.fill('input[name=p]','cust123');pg.click('#login-form button[type=submit]');pg.wait_for_timeout(1000)
    T('صلاحيات مخصصة: يرى الطلاب فقط',ev("canView('students')")and not ev("canView('invoices')") and not ev("canView('attendance')") and not ev("canEdit('students')"),ev("[canView('students'),canView('invoices'),canEdit('students')]"))
    pg.evaluate("location.hash='#/invoices'");pg.wait_for_timeout(400)
    T('المستخدم المخصص لا يفتح الفواتير',pg.evaluate("location.hash")!='#/invoices')
    # inactive user cannot login
    pg.evaluate("logout()");pg.wait_for_timeout(300);ev("DB.all('users').find(u=>u.username==='cust').active=false;DB.save()")
    pg.fill('input[name=u]','cust');pg.fill('input[name=p]','cust123');pg.click('#login-form button[type=submit]');pg.wait_for_timeout(800)
    T('مستخدم موقوف لا يدخل',pg.locator('#login-form').count()==1)
    T('لا أخطاء',len(errs)==0,errs[:3])
    b.close()
print('PASS',sum(R),'FAIL',len(R)-sum(R))
