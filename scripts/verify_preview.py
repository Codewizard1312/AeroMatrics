"""Optional local UI validation using Playwright + Chromium, not Power BI."""
from pathlib import Path
from playwright.sync_api import sync_playwright
import json,subprocess
ROOT=Path(__file__).resolve().parents[1]
errors=[]; pages=[]
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path='/usr/bin/chromium',headless=True,args=['--no-sandbox'])
    pg=browser.new_page(viewport={'width':1600,'height':900},device_scale_factor=1)
    pg.on('pageerror',lambda err:errors.append(str(err)))
    pg.goto((ROOT/'preview/AeroMetrics-demo.html').as_uri(),wait_until='load')
    pg.wait_for_selector('#panels .panel')
    for i in range(12):
        pg.locator('nav button').nth(i).click();pg.wait_for_timeout(150)
        title=pg.locator('#pageTitle').inner_text()
        n=pg.locator('#panels .panel').count();k=pg.locator('#cards .kpi').count()
        over=pg.evaluate('document.documentElement.scrollWidth > innerWidth')
        assert n==6 and k==6 and not over,(title,n,k,over)
        # Screenshots only of the actual HTML preview.
        pg.screenshot(path=str(ROOT/'assets/preview-screenshots'/f'{i+1:02}.png'),full_page=True)
        pg.select_option('#year','2024');pg.select_option('#airline',index=1);pg.select_option('#route',index=1)
        assert pg.locator('#panels .panel').count()==6
        pg.click('#reset')
        pages.append({'page':i+1,'title':title,'kpis':k,'panels':n,'desktop_preview':'PASS','filter_reset':'PASS'})
    pg.locator('nav button').nth(5).click()
    before=pg.locator('#cards .kpi big').nth(1).inner_text()
    pg.select_option('#scenario','Fuel stress')
    after=pg.locator('#cards .kpi big').nth(1).inner_text()
    assert before!=after,(before,after)
    pg.locator('nav button').nth(11).click()
    pg.click('#reset')
    before=pg.locator('#cards .kpi big').nth(4).inner_text()
    pg.locator('#threshold').evaluate("(e)=>{e.value='70';e.dispatchEvent(new Event('change'))}")
    after=pg.locator('#cards .kpi big').nth(4).inner_text()
    assert before!=after,(before,after)
    mobile=browser.new_page(viewport={'width':390,'height':844},device_scale_factor=1,is_mobile=True,has_touch=True)
    mobile.on('pageerror',lambda err:errors.append(str(err)))
    mobile.goto((ROOT/'preview/AeroMetrics-demo.html').as_uri(),wait_until='load')
    mobile.wait_for_selector('#panels .panel')
    assert not mobile.evaluate('document.documentElement.scrollWidth > innerWidth')
    mobile.screenshot(path=str(ROOT/'assets/preview-screenshots/mobile-executive.png'),full_page=True)
    assert not errors,errors
    browser.close()
report={'runtime':'Chromium via Playwright','preview_kind':'offline HTML, not Power BI','pages':pages,'scenario_change':'PASS','threshold_change':'PASS','mobile_no_horizontal_overflow':'PASS','javascript_errors':errors}
(ROOT/'docs/preview-verification.json').write_text(json.dumps(report,indent=2)+'\n')
print('Preview PASS: all 12 pages, filter/reset, scenario and threshold, mobile overflow, zero JS page errors.')
