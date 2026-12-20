"""UI regression checks of the archived-data companion (no science runs)."""
import argparse
from pathlib import Path

from playwright.sync_api import sync_playwright


def check(browser, screenshots):
    page = browser.new_page(viewport={"width": 1440, "height": 1000})
    errors = []
    page.on('pageerror', lambda error: errors.append(str(error)))
    page.goto((Path(__file__).resolve().parents[1] / 'visualization.html').as_uri())
    read = lambda id: page.locator('#' + id).inner_text()
    choose = lambda study, case: page.locator('#' + study + '-case').select_option(case)
    def sample(study, index):
        page.locator('#' + study + '-time').evaluate('(e,i)=>{e.value=i;e.dispatchEvent(new Event("input"))}', index)

    assert read('pilot-clock') == '17.2 s'
    assert read('pilot-residual') == '0.979 m'
    assert read('pilot-w2') == '0.126 m'
    assert read('pilot-error') == 'Hidden'
    assert page.locator('.tree-node').count() == 8
    assert read('board-error') == '14.911 m' and read('board-verdict') == 'Outside'
    page.locator('#board-case').select_option('gps_bias-hidden_shared')
    assert read('board-verdict') == 'Within (wrong)'
    page.locator('#board-case').select_option('nominal-combined')
    assert read('board-error') == '0.112 m' and read('board-verdict') == 'Within'
    page.locator('#board-play').click()
    page.wait_for_function('document.querySelector("#board-time").value > 76')
    page.locator('#board-play').click()
    assert page.locator('#board-play').get_attribute('aria-pressed') == 'false'
    page.locator('[data-road-node="gps_bias-frame_audited"]').click()
    assert read('board-verdict') == 'Outside'
    assert page.locator('#degraded-case').input_value() == 'gps_bias-frame_audited'
    page.locator('[data-case="nominal-combined"]').click()
    page.locator('#board-case').select_option('gps_bias-honest')
    assert read('board-clock') == '17.2 s'
    page.evaluate('window.scrollTo({top:0,behavior:"instant"})')
    if screenshots:
        page.screenshot(path=screenshots / '01-desktop.png')
    page.locator('#predict-yes').click()
    assert read('pilot-error') == '14.756 m'
    assert 'Confident (wrong)' in read('pilot-decisions')
    assert read('range-verdict') == 'Outside'
    assert '2,187,441' in read('range-bound-squared') or '2187441' in read('range-bound-squared')
    page.locator('#anchor-buttons button').nth(3).click()
    assert read('range-measurement').startswith('A4 at (120, 30)')
    choose('range', 'gps_bias-hidden_shared')
    assert read('range-verdict') == 'Within (wrong)'
    choose('range', 'gps_bias-declared_shared')
    assert read('range-verdict') == 'Refused'
    choose('range', 'gps_bias-honest')
    assert 'Inconclusive' in read('deg-decisions') and 'Within' in read('deg-decisions')
    assert read('deg-upper') == '609.76 ms'
    page.locator('[data-case="gps_bias-frame_hidden"]').click()
    assert 'Within (wrong)' in read('deg-decisions')
    if screenshots:
        page.locator('#time').screenshot(path=screenshots / '03-hidden-frame.png')
    page.locator('[data-case="gps_bias-frame_audited"]').click()
    assert '(1503, 3)' in read('deg-frame') and 'Within (wrong)' not in read('deg-decisions')
    assert 'Outside' in read('deg-decisions')
    choose('degraded', 'nominal-yaw_disclosed')
    assert 'Refused' in read('deg-decisions')
    page.locator('[data-case="nominal-combined"]').click()
    page.locator('#show-speed').uncheck()
    assert page.locator('#degraded-map rect[stroke="#256caa"]').count() == 0
    page.locator('#show-speed').check()
    assert page.locator('#coverage .bar-row').count() == 25
    assert page.locator('#coverage .bar-value').filter(has_text='247 / 0').count() == 12
    for study, count in [('pilot', 6), ('range', 6), ('degraded', 21)]:
        options = page.locator('#' + study + '-case option').evaluate_all('(els)=>els.map(e=>e.value)')
        assert len(options) == count
        for case in options:
            choose(study, case)
            for index in (0, 50, 76, 114):
                sample(study, index)
                assert read(study + '-clock') == f'{2 + index * .2:.1f} s'
    for study, case in [('pilot', 'gps_bias-native'), ('range', 'gps_bias-honest'), ('degraded', 'nominal-combined')]:
        choose(study, case)
        sample(study, 76)
    if screenshots:
        page.locator('#geometry').screenshot(path=screenshots / '02-range.png')
        page.locator('#time').screenshot(path=screenshots / '04-delay.png')
        page.locator('#results').screenshot(path=screenshots / '05-coverage.png')
    for width in (1440, 768, 390, 320):
        page.set_viewport_size({'width': width, 'height': 900})
        page.wait_for_timeout(150)
        assert page.evaluate('document.documentElement.scrollWidth === document.documentElement.clientWidth'), width
        for plot in page.locator('.plot svg').all():
            assert plot.bounding_box()['width'] > 200
        if width == 390 and screenshots:
            page.screenshot(path=screenshots / '06-mobile.png', full_page=True)
    assert not errors, errors
    page.close()


if __name__ == '__main__':
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--chrome', help='Optional installed Chromium/Chrome executable')
    parser.add_argument('--screenshots', type=Path)
    args = parser.parse_args()
    if args.screenshots:
        args.screenshots.mkdir(parents=True, exist_ok=True)
    with sync_playwright() as playwright:
        launch = {'headless': True}
        if args.chrome:
            launch['executable_path'] = args.chrome
        with playwright.chromium.launch(**launch) as browser:
            check(browser, args.screenshots)
    print('PASS skill tree, flight replay, archived landmarks, all 33 cases at four times, controls, 25 bars, and four viewport widths')
