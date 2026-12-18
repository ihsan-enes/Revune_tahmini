"""Gerçek Chrome ile file:// ve çevrimdışı UI kontrolleri."""
import json
from pathlib import Path
from playwright.sync_api import sync_playwright

HERE=Path(__file__).resolve().parent
data=json.loads((HERE/'demo_data.json').read_text(encoding='utf-8'))
errors=[]
requests=[]
with sync_playwright() as p:
    browser=p.chromium.launch(executable_path=r'C:\Program Files\Google\Chrome\Application\chrome.exe',headless=True)
    page=browser.new_page(viewport={'width':1440,'height':1000},device_scale_factor=1)
    page.on('pageerror',lambda e: errors.append(str(e)))
    page.on('request',lambda r: requests.append(r.url))
    page.route('http://**/*',lambda r:r.abort())
    page.route('https://**/*',lambda r:r.abort())
    page.goto((HERE/'index.html').as_uri())
    assert page.title()=='Gişeyi tahmin et · Grup 03'
    assert page.locator('.film').count()==10
    for group, count in [('good',6),('breakout',3),('flop',1),('all',10)]:
        page.locator(f'[data-category="{group}"]').click()
        assert page.locator('.film').count()==count
    for film in data['films']:
        page.locator(f'[data-film="{film["id"]}"]').click()
        assert page.locator('#detail').is_visible()
        assert page.locator('#detail-title').inner_text()==film['original_title']
        assert page.locator('.detailmetrics').count()==1
        assert page.locator('#detail-body table tr').count()>=12
        page.keyboard.press('Escape')
        assert not page.locator('#detail').is_visible()
    page.locator('#quiz').check()
    page.locator('.film').first.click()
    assert page.locator('.detailmetrics').count()==0
    page.locator('#guess').fill('-1')
    page.locator('#guess-form button').click()
    assert page.locator('#guess-error').inner_text()
    assert page.locator('.detailmetrics').count()==0
    page.locator('#guess').fill(str(data['films'][0]['actual_usd']/1e6))
    page.locator('#guess-form button').click()
    assert 'senin tahminin daha yakın' in page.locator('#revealed').inner_text()
    assert page.locator('.detailmetrics').count()==1
    page.locator('#close').click()
    page.locator('#quiz').uncheck()
    for i,film in enumerate(data['future']):
        slider=page.locator(f'#budget-{i}')
        assert float(slider.input_value())==film['default_budget']
        initial=page.locator(f'#forecast-{i}').inner_text()
        slider.evaluate('(el)=>{el.value=el.min;el.dispatchEvent(new Event("input",{bubbles:true}))}')
        assert page.locator(f'#forecast-{i}').inner_text()!=initial
        slider.evaluate('(el)=>{el.value=el.max;el.dispatchEvent(new Event("input",{bubbles:true}))}')
        assert float(slider.input_value())==film['grid'][-1]['budget']
        page.locator(f'#reset-{i}').click()
        assert page.locator(f'#forecast-{i}').inner_text()==initial
    assert not page.evaluate('document.documentElement.scrollWidth>innerWidth')
    page.screenshot(path=str(HERE/'screenshot_desktop.png'),full_page=True)
    page.locator('#theme').click()
    page.screenshot(path=str(HERE/'screenshot_dark.png'),full_page=True)
    page.set_viewport_size({'width':390,'height':844})
    assert not page.evaluate('document.documentElement.scrollWidth>innerWidth')
    page.screenshot(path=str(HERE/'screenshot_mobile.png'),full_page=True)
    page.locator('.film').first.click()
    assert not page.locator('#detail').evaluate('(el)=>el.scrollWidth>el.clientWidth')
    page.screenshot(path=str(HERE/'screenshot_detail.png'))
    assert not errors, errors
    assert not any(url.startswith(('http:','https:')) for url in requests),requests
    browser.close()
result={'passed':True,'filters':[10,6,3,1],'all_ten_dialogs':True,'quiz_hidden_until_submit':True,
        'guess_error_comparison':True,'budget_grid_and_reset':True,'mobile_horizontal_overflow':False,
        'javascript_errors':errors,'external_requests':[],'loaded_via':'file://',
        'browser':'headless Google Chrome','viewports':[[1440,1000],[390,844]]}
(HERE/'ui_test_results.json').write_text(json.dumps(result,ensure_ascii=False,indent=2),encoding='utf-8')
print(json.dumps(result,ensure_ascii=True,indent=2))
