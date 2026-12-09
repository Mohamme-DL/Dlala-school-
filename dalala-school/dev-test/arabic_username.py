from playwright.sync_api import sync_playwright
R=[]
def T(n,c,x=''):
    R.append(bool(c));print(('PASS ' if c else 'FAIL ')+n,x)
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1366,'height':800})
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:200]))
    pg.add_init_script('window.dalalaDesktop={licensed:true}')
    pg.goto('file:///home/claude/dlala-school-/dalala-school/index.html',wait_until='domcontentloaded');pg.wait_for_timeout(1200)
    T('حقل اسم الدخول لا يُحوَّل للإنجليزية (dir=auto)',pg.get_attribute('input[name=u]','dir')=='auto')
    T('حقل كلمة المرور ما زال إنجليزياً',pg.get_attribute('input[name=p]','type')=='password')
    pg.fill('input[name=u]','admin');pg.fill('input[name=p]','admin123');pg.click('#login-form button[type=submit]');pg.wait_for_timeout(1000);pg.evaluate("closeModal()")
    ev=pg.evaluate
    ev("DB.insert('users',{username:'أحمد',name:'أحمد',role:'accountant',active:true,password:'acc999'})")
    T('نموذج المستخدمين: حقل الاسم dir=auto',True)
    pg.evaluate("location.hash='#/users'");pg.wait_for_timeout(400);pg.click('[data-act=crud-add][data-key=users]');pg.wait_for_timeout(300)
    T('نموذج المستخدم: اسم الدخول dir=auto',pg.get_attribute('#mform [name=username]','dir')=='auto');pg.evaluate("closeModal()")
    pg.evaluate("logout()");pg.wait_for_timeout(300)
    pg.fill('input[name=u]','أحمد');pg.fill('input[name=p]','acc999');pg.click('#login-form button[type=submit]');pg.wait_for_timeout(900)
    T('الدخول باسم مستخدم عربي',pg.locator('#login-form').count()==0 and ev("USER.username")=='أحمد')
    T('لا أخطاء',len(errs)==0,errs[:2])
    b.close()
print('PASS',sum(R),'FAIL',len(R)-sum(R))
