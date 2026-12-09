import base64,zipfile,io,sys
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
    def b64(js): return base64.b64decode(ev("(async()=>{let r="+js+";if(r instanceof Blob)r=new Uint8Array(await r.arrayBuffer());const u=r instanceof Uint8Array?r:(r.bytes||r);let s='';for(const x of u)s+=String.fromCharCode(x);return btoa(s)})()"))
    hdr=['الكود','الاسم','المبلغ','ملاحظة'];rows=[['STD-1','طالب <أ> & "ب"',1250.5,'سطر\nثانٍ'],['STD-2','Ahmed',0,'']]
    import json
    H=json.dumps(hdr,ensure_ascii=False);Rw=json.dumps(rows,ensure_ascii=False)
    x=b64(f"buildXLSX('تقرير',{H},{Rw})")
    z=zipfile.ZipFile(io.BytesIO(x));T('XLSX: حزمة zip سليمة',z.testzip() is None,z.namelist())
    try:
        import openpyxl;wb=openpyxl.load_workbook(io.BytesIO(x));ws=wb.active
        T('XLSX: يفتح في openpyxl وبياناته صحيحة',ws['B2'].value=='طالب <أ> & "ب"' and ws['C2'].value==1250.5 and ws['A1'].value=='الكود',[c.value for c in ws[2]])
    except Exception as e: T('XLSX openpyxl',False,e)
    d=b64(f"buildDOCXTable('تقرير',{H},{Rw},OUT.resolve(OUT.pref(),false))")
    z=zipfile.ZipFile(io.BytesIO(d));T('DOCX جدول: zip سليم',z.testzip() is None)
    try:
        import docx;doc=docx.Document(io.BytesIO(d));txt='\n'.join(c.text for t in doc.tables for r in t.rows for c in r.cells)
        T('DOCX جدول: يفتح والنص صحيح','طالب <أ> & "ب"' in txt and '1,250' in txt or '1250' in txt,txt[:80])
    except Exception as e: T('DOCX جدول',False,e)
    # html docx via real documents
    rc=ev("(()=>{const s=studentsOfClass(sortedClasses()[0].id)[0];return reportCardHTML(s,'annual')})()")
    d2=b64("buildDOCXHtml("+json.dumps(rc)+",OUT.resolve(OUT.pref(),false))")
    try:
        doc=docx.Document(io.BytesIO(d2));T('DOCX من الشهادة يفتح',len(doc.paragraphs)+len(doc.tables)>3,(len(doc.paragraphs),len(doc.tables)))
    except Exception as e: T('DOCX شهادة',False,e)
    # receipts & invoices
    for fn,expr in [('printInvoice',"(()=>{let h='';const o=window.printHTML;window.printHTML=(x)=>{h=x};window.outputDialog=(s)=>{h=s.html||'';};printInvoice(DB.all('invoices')[0]);window.printHTML=o;return h.length})()"),
                    ('printReceipt',"(()=>{let h='';window.outputDialog=(s)=>{h=s.html||'';};window.printHTML=(x)=>{h=x};printReceipt(DB.all('payments')[0]);return h.length})()")]:
        n=ev(expr);T(f'{fn} يولّد مستنداً',n>300,n)
    T('لا أخطاء',len(errs)==0,errs[:3])
    b.close()
print('PASS',sum(R),'FAIL',len(R)-sum(R))
