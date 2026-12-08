from pathlib import Path
from playwright.sync_api import sync_playwright
import os
ROOT=Path(__file__).resolve().parent
out=ROOT/'screenshots';out.mkdir(exist_ok=True)
with sync_playwright() as p:
    b=p.chromium.launch(executable_path=os.environ.get('CHROMIUM_PATH') or ('/usr/bin/chromium' if Path('/usr/bin/chromium').exists() else None),headless=True,args=['--no-sandbox'])
    page=b.new_page(viewport={'width':1440,'height':900});errors=[]
    page.on('pageerror',lambda e:errors.append(str(e)))
    page.set_content((ROOT/'index.html').read_text());page.wait_for_timeout(150)
    def click(a,v=None):
        sel=f'[data-wh="{a}"]'+('' if v is None else f'[data-value="{v}"]');page.locator(sel).filter(visible=True).last.click()
    def nav(id):page.locator('#'+id+'Nav').click()
    def metric():return page.evaluate('workspaceMetrics()')
    def shot(n):page.wait_for_timeout(100);page.evaluate("document.getElementById('toast').textContent=''");page.screenshot(path=str(out/(n+'.png')))
    assert metric()['view']=='hub';shot('01-hub');click('kb','irps');assert metric()['docs']==7 and metric()['pages']==18;shot('02-overview')
    nav('library');shot('03-library');click('detail','chunks');assert 'fixture-chunk-01' in page.locator('.whole').inner_text();click('detail','related');click('page','gap');assert page.locator('h1').inner_text()=='轴向气隙（Air gap）';shot('04-wiki')
    page.locator('[data-source="S03"]').first.click();click('docbaseline','S03');assert metric()['view']=='library' and metric()['revision']=='C.2';nav('graph');page.wait_for_timeout(100);assert metric()['prototype']['graph']['nodes']==18;shot('05-graph')
    page.locator('[data-mode="entity"]').click();assert metric()['prototype']['graph']['edges']==28;page.locator('[data-edge-id="R08"]').focus();page.keyboard.press('Enter');click('docbaseline','S07');assert metric()['document']=='S07';print('PASS library → wiki → source → graph relation → library')
    nav('search');shot('06-search');click('lab');assert 'Vector / Hybrid / Rerank / GraphRAG 未连接' in page.locator('.whole').inner_text();page.locator('#queryAll').fill('zzzz-no-result');click('runsearch');assert '无匹配结果' in page.locator('.whole').inner_text();page.locator('#queryAll').fill('气隙');page.locator('#queryAll').press('Enter');click('ctx','d:S03');nav('integrations');assert metric()['context']==['d:S03'];shot('07-agents');click('addclient');click('saveclient');assert any(c['name']=='GitHub Copilot' for c in metric()['clients']);click('revoke','GitHub Copilot');click('revoked','GitHub Copilot');assert any('撤销' in c['state'] for c in metric()['clients']);print('PASS search, lab, context, client grant/revoke')
    nav('library');click('import');page.locator('[data-import="S03"]').check();page.locator('[data-import="S04"]').check();click('importReview');click('removeimport','S04');click('importSubmit');j=metric()['jobs'][0]['id'];assert len(metric()['jobs'])==1;click('advance',j);click('fail',j);assert metric()['jobs'][0]['state']=='失败';click('retryjob',j);assert metric()['jobs'][0]['step']==1;shot('08-jobs');
    for _ in range(4):click('advance',j)
    assert metric()['jobs'][0]['state']=='部分完成';click('doc','S03');click('detail','history');click('revision','C.2');assert metric()['revision']=='C.2' and '1.20 mm' in page.locator('.wh-original').inner_text();nav('wiki');page.locator('[data-source="S03"]').first.click();click('docbaseline','S03');assert metric()['revision']=='C.2';print('PASS import confirmation, failure/retry, pinned old revision intact')
    nav('settings');shot('09-settings');click('settingtab','parser');page.locator('#chunk').fill('10');page.locator('#overlap').fill('20');click('savesettings');assert metric()['settings']['chunk']==800;page.locator('#chunk').fill('1000');page.locator('#overlap').fill('100');click('savesettings');assert metric()['settings']['chunk']==1000;nav('sources');click('addsource');page.locator('#sourceName').fill('demo test');click('savesource');click('pausesource','demo test');assert '已暂停' in page.locator('.whole').inner_text();click('pausesource','demo test');click('syncsource','demo test');assert len(metric()['jobs'])==2;print('PASS configuration validation, connector pause/resume, sync job')
    nav('wiki');page.locator('[data-act="edit"]').first.click();page.locator('#draftText').fill('测试提案');page.locator('[data-act="saveProposal"]').click();nav('versions');shot('10-review');click('review','接受');assert metric()['reviews']==1;nav('wiki');assert '测试提案' not in page.locator('.article').inner_text();print('PASS simulated review without published mutation')
    nav('hub');click('new');page.locator('#newname').fill('Test Empty');page.locator('#newdesc').fill('isolated');
    for _ in range(5):click('wiznext')
    assert metric()['kb']!='irps' and metric()['docs']==0;nav('wiki');assert '没有已发布知识' in page.locator('.whole').inner_text();nav('hub');click('kb','irps');assert metric()['docs']==7 and metric()['pages']==18;print('PASS five-step wizard and KB isolation')
    page.locator('#theme').click();shot('11-dark');assert page.locator('html').get_attribute('data-theme')=='dark';
    phone=b.new_page(viewport={'width':390,'height':844},is_mobile=True,has_touch=True);phone.on('pageerror',lambda e:errors.append(str(e)));phone.set_content((ROOT/'index.html').read_text());phone.wait_for_timeout(150);phone.locator('[data-wh="kb"][data-value="irps"]').click();phone.locator('#libraryNav').click();phone.wait_for_timeout(100);assert phone.evaluate('document.documentElement.scrollWidth <= innerWidth');phone.screenshot(path=str(out/'12-mobile-library.png'));phone.locator('#wikiNav').click();assert phone.locator('h1').is_visible();print('PASS HTML content load, dark mode, 390px narrow viewport')
    assert not errors,errors
    print('PASS browser smoke test; JS errors:',errors)
    b.close()
