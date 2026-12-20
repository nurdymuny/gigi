"""Verify the actual offline WebGL replay and its archived-data controls."""
import argparse
import math
from pathlib import Path

from playwright.sync_api import sync_playwright


def check(browser, screenshots):
    page = browser.new_page(viewport={'width': 1440, 'height': 1000})
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.goto((Path(__file__).resolve().parents[1]/'visualization.html').as_uri())
    host = page.locator('#flight-canvas')
    host.scroll_into_view_if_needed()
    page.wait_for_function('document.querySelector("#flight-canvas").dataset.frame === "76"')
    assert not page.locator('#flight-fallback').is_visible()
    read = lambda id: page.locator('#'+id).inner_text()
    choose = lambda case: page.locator('#flight-case').select_option(case)
    def sample(i):
        page.locator('#flight-time').evaluate('(e,i)=>{e.value=i;e.dispatchEvent(new Event("input"))}', i)

    def pixels():
        # Read the actual rendered buffer, not the chart data or a CSS background.
        colors, digest = host.locator('canvas').evaluate('''c => {
          const gl=c.getContext('webgl2')||c.getContext('webgl');
          const a=new Uint8Array(c.width*c.height*4);
          gl.readPixels(0,0,c.width,c.height,gl.RGBA,gl.UNSIGNED_BYTE,a);
          const s=new Set();let h=2166136261;
          for(let i=0;i<a.length;i+=52){const k=(a[i]<<16)|(a[i+1]<<8)|a[i+2];s.add(k);h=Math.imul(h^k,16777619);}
          return [s.size,h];
        }''')
        assert colors > 20, colors
        return digest

    assert read('flight-error') == '14.911 m'
    assert read('flight-disagreement') == '0.979 m'
    assert read('flight-gps-error') == '13.933 m'
    assert read('flight-alt') == '14.040 m'
    assert 'Confident (wrong)' in read('flight-decisions') and 'Outside' in read('flight-decisions')
    assert page.locator('#flight-bound-tag').is_visible()
    for name, expected in [('truth', (.009068,14.039978,-63.825888)),('report',(.009068,14.649963,-78.737128)),('gps',(.009068,14.039973,-77.758612))]:
        got=tuple(map(float,host.get_attribute('data-'+name).split(',')))
        assert all(math.isclose(a,b,abs_tol=1e-6) for a,b in zip(got,expected))
    initial=pixels()
    if screenshots:
        page.locator('#flight-lab').screenshot(path=screenshots/'01-settled-fault.png')
    sample(10)
    assert read('flight-clock') == '4.0 s'
    assert pixels() != initial
    sample(76)
    page.locator('[data-camera="overview"]').click()
    overview=pixels()
    assert overview != initial
    if screenshots:
        page.locator('#flight-lab').screenshot(path=screenshots/'02-overview.png')
    page.locator('[data-camera="top"]').click()
    assert pixels() != overview
    page.locator('[data-camera="follow"]').click()
    before=pixels()
    b=host.bounding_box()
    page.mouse.move(b['x']+b['width']*.5,b['y']+b['height']*.6)
    page.mouse.down();page.mouse.move(b['x']+b['width']*.58,b['y']+b['height']*.55,steps=4);page.mouse.up()
    assert pixels() != before
    page.locator('#flight-reset-camera').click()
    choose('range:gps_bias-hidden_shared')
    assert 'Within (wrong)' in read('flight-decisions')
    if screenshots:
        page.locator('#flight-lab').screenshot(path=screenshots/'03-hidden-frame.png')
    choose('degraded:gps_bias-frame_audited')
    assert 'Outside' in read('flight-decisions') and 'Within (wrong)' not in read('flight-decisions')
    choose('pilot:gps_bias-native')
    assert read('flight-error') == '14.756 m'
    assert 'ICARUS alone' in read('flight-decisions') and 'Not in Study I' in read('flight-decisions')
    choose('pilot:gps_loss-native')
    assert not page.locator('#flight-gps-tag').is_visible()
    assert host.get_attribute('data-gps') == 'unavailable'
    choose('range:gps_bias_east-honest')
    assert read('flight-error') != '14.911 m'
    assert pixels() != initial
    assert page.locator('#flight-case option').count() == 33
    choose('range:gps_bias-honest')
    page.locator('#flight-rewind').click()
    page.wait_for_function('Number(document.querySelector("#flight-time").value)>0')
    page.locator('#flight-play').click()
    assert page.locator('#flight-play').get_attribute('aria-pressed') == 'false'
    sample(76)
    for width in (390,320):
        page.set_viewport_size({'width':width,'height':844})
        host.scroll_into_view_if_needed()
        page.wait_for_timeout(250)
        assert pixels()
        assert page.evaluate('document.documentElement.scrollWidth === document.documentElement.clientWidth')
        if width==390 and screenshots:
            page.locator('#flight-lab').screenshot(path=screenshots/'04-mobile.png')
    assert not errors, errors
    page.close()


if __name__=='__main__':
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('--chrome')
    p.add_argument('--screenshots',type=Path)
    args=p.parse_args()
    if args.screenshots:args.screenshots.mkdir(parents=True,exist_ok=True)
    with sync_playwright() as playwright:
        launch={'headless':True,'args':['--use-angle=swiftshader','--enable-unsafe-swiftshader']}
        if args.chrome:launch['executable_path']=args.chrome
        with playwright.chromium.launch(**launch) as browser:check(browser,args.screenshots)
    print('PASS WebGL pixels, archived position coordinates, playback, orbit, camera modes, faults and mobile')
