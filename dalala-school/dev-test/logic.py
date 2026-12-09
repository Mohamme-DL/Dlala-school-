from playwright.sync_api import sync_playwright
BASE='file:///home/claude/dlala-school-/dalala-school/index.html'
R=[]
def T(n,c,extra=''):
    R.append(bool(c));print(('PASS ' if c else 'FAIL ')+n,extra)
with sync_playwright() as p:
    b=p.chromium.launch();pg=b.new_page(viewport={'width':1366,'height':800})
    errs=[];pg.on('pageerror',lambda e:errs.append(str(e)[:200]))
    pg.add_init_script('window.dalalaDesktop={licensed:true}')
    pg.goto(BASE,wait_until='domcontentloaded');pg.wait_for_timeout(1500)
    ev=pg.evaluate
    # data sanity of seed
    d=ev("""()=>{const D=DB.d;return {students:D.students.length,classes:D.classes.length,emps:D.employees.length,inv:D.invoices.length,
      orphanStu:D.students.filter(s=>!DB.get('classes',s.classId)).length,
      dupCodes:D.students.length-new Set(D.students.map(s=>s.code)).size,
      badInv:D.invoices.filter(i=>invBalance(i)<0||invNet(i)<0).length,
      overpaid:D.invoices.filter(i=>invPaid(i)>invNet(i)+0.001).length}}""")
    print(d)
    T('بيانات تجريبية بلا طلاب يتامى',d['orphanStu']==0)
    T('أكواد الطلاب فريدة',d['dupCodes']==0)
    T('لا فواتير سالبة',d['badInv']==0)
    T('لا فواتير مدفوعة بزيادة',d['overpaid']==0,d['overpaid'])
    # grade bands
    g=ev("[100,85,84.9,75,65,50,49.9,0].map(x=>gradeLetter(x).letter).join('')")
    T('حدود التقديرات',g=='AABBCDFF',g)
    print('letters',g)
    # status
    s=ev("[resultStatus([{p:80},{p:90}]),resultStatus([{p:80},{p:40}]),resultStatus([{p:40},{p:30},{p:20}]),resultStatus([])].join(',')")
    T('ناجح/دور ثانٍ/راسب',s=='pass,resit,fail,' ,s)
    # validation
    v=ev("[libyanNidError('119900123456','male','1990-01-01'),libyanNidError('219900123456','male','1990-01-01'),libyanNidError('119900123456','male','1991-01-01'),libyanNidError('123','male',''),isLyPhone('0912345678'),isLyPhone('+218912345678'),isLyPhone('12345'),isLyPhone('0212345678')].map(x=>x===null?'ok':(x===true?'T':x===false?'F':'err')).join(',')")
    T('التحقق من الرقم الوطني والهاتف',v=='ok,err,err,err,T,T,F,T',v)
    # invoice math
    inv=ev("""()=>{const i=DB.all('invoices').find(x=>invBalance(x)>20);const before=invBalance(i);
      const pay=DB.insert('payments',{invoiceId:i.id,amount:Math.min(10,before||10),date:today(),method:'cash'});
      const after=invBalance(DB.get('invoices',i.id));DB.update('payments',pay.id,{voided:true});const back=invBalance(DB.get('invoices',i.id));
      return [before,after,back]}""")
    T('دفعة تخفّض المتبقي والإلغاء يعيده',inv[0]-inv[1]==10 and inv[0]==inv[2],inv)
    # term results
    tr=ev("""()=>{const s=DB.all('students').filter(x=>x.status==='active');let bad=0,withAvg=0;for(const st of s){for(const t of [1,2,'annual']){const r=termResult(st,t);if(r.avg!=null){withAvg++;if(r.avg<0||r.avg>100||isNaN(r.avg))bad++}}}return [s.length,withAvg,bad]}""")
    T('متوسطات كل الطلاب بين 0 و100',tr[2]==0,tr)
    T('لا أخطاء برمجية',len(errs)==0,errs[:3])
    b.close()
print('PASS',sum(R),'FAIL',len(R)-sum(R))
