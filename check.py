"""Offline pre-alpha checks. Run with python3 check.py."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin
from xml.etree import ElementTree
import re

root = Path(__file__).resolve().parent
ids, links, controls = set(), [], []
base = '/BOKSI-WEB/'


class Page(HTMLParser):
    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        assert tag not in ('form', 'iframe', 'input')
        if 'id' in attrs:
            assert attrs['id'] not in ids
            ids.add(attrs['id'])
        if 'aria-controls' in attrs:
            controls.append(attrs['aria-controls'])
        for key in ('href', 'src'):
            if key in attrs:
                links.append(attrs[key])


html = (root / 'index.html').read_text()
Page().feed(html)
for link in links:
    if link.startswith('#'):
        assert link[1:] in ids, link
    elif link == 'https://boksi.mybb.ru/':
        pass  # The owner-specified public forum is the sole external link.
    else:
        assert not link.startswith('/') and urljoin(base, link) == base + link, link
        assert (root / link).is_file(), link
assert links.count('https://boksi.mybb.ru/') == 2
assert '#roadmap' in links and html.count('class="roadmap-segment') == 5
assert html.count('aria-current="step"') == 1
assert 'aria-valuenow="1"' in html and 'Этап 1 из 5' in html
roadmap = html.split('<section id="roadmap"', 1)[1].split('</section>', 1)[0]
assert roadmap.count('<li') == 5
for name in ('Первичная разработка', 'Пре-альфа', 'Альфа', 'Бета', 'Версия 1.0'):
    assert f'<h3>{name}</h3>' in roadmap
assert set(controls) <= ids
assert html.count('<details>') == html.count('</details>') == 4
assert len(re.findall(r'<details><summary>[^<]+</summary><p>.*?</p></details>', html)) == 4
assert 'Ссылка на APK появится после открытия пре-альфа-теста' in html
assert 'id="actions" hidden' in html and 'id="apk" class="cta">' in html
js = (root / 'site.js').read_text()
assert "var apkUrl = '';" in js
assert set(re.findall(r"get\('([^']+)'\)", js)) <= ids
assert (root / '.nojekyll').is_file()
for svg in root.glob('*.svg'):
    ElementTree.parse(svg)
for name in ['index.html', 'style.css', 'site.js', 'favicon.svg', 'world.svg']:
    source = (root / name).read_text().replace('xmlns="http://www.w3.org/2000/svg"', '').replace('https://boksi.mybb.ru/', '')
    assert not re.search(r'//|@import|(?<!new )url\(|fetch\(|cookie|localStorage|mailto:|\b(?:\d{1,3}\.){3}\d+\b', source, re.I), name
print(f'OK: {len(links)} links and resources, IDs, FAQ markup, SVG, pre-alpha defaults')
