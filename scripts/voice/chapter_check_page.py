#!/usr/bin/env python3
"""Local browser check of a chapter's preview pages (built with --local-media into final/). No network, no publishing."""
import argparse, contextlib, functools, http.server, json, threading
from datetime import datetime, timezone
from pathlib import Path
from playwright.sync_api import sync_playwright
AUDIO = Path(__file__).resolve().parents[2] / 'supplements/audio'

def main():
    ap = argparse.ArgumentParser(); ap.add_argument('--chapter', required=True); n = ap.parse_args().chapter
    root = AUDIO / f'chapter-{n}-2026-10'; final = root / 'final'
    expected = json.loads((final / 'track-index.json').read_text())['track_count']
    class Q(http.server.SimpleHTTPRequestHandler):
        def log_message(self, *a): pass
        def send_head(self):  # minimal Range support so the audio element can seek
            rng = self.headers.get('Range')
            path = Path(self.translate_path(self.path))
            if not rng or not path.is_file(): return super().send_head()
            size = path.stat().st_size
            start, _, end = rng.replace('bytes=', '').partition('-')
            start = int(start); end = int(end) if end else size - 1
            self.send_response(206); self.send_header('Content-Type', self.guess_type(str(path)))
            self.send_header('Content-Range', f'bytes {start}-{end}/{size}'); self.send_header('Content-Length', str(end - start + 1))
            self.send_header('Accept-Ranges', 'bytes'); self.end_headers()
            f = open(path, 'rb'); f.seek(start); self._left = end - start + 1; return f
        def copyfile(self, src, dst):
            left = getattr(self, '_left', None)
            if left is None: return super().copyfile(src, dst)
            while left > 0:
                buf = src.read(min(65536, left))
                if not buf: break
                dst.write(buf); left -= len(buf)
    srv = http.server.ThreadingHTTPServer(('127.0.0.1', 0), functools.partial(Q, directory=str(final)))
    threading.Thread(target=srv.serve_forever, daemon=True).start()
    base = f'http://127.0.0.1:{srv.server_port}'
    (root / 'qa').mkdir(exist_ok=True)
    report = {'checked_at': datetime.now(timezone.utc).isoformat(), 'views': []}
    with sync_playwright() as p:
        b = p.chromium.launch(executable_path='/Applications/Google Chrome.app/Contents/MacOS/Google Chrome', headless=True)
        pg = b.new_page(); errors = []; pg.on('pageerror', lambda e: errors.append(str(e)))
        for w, h, label in [(1280, 900, 'desktop'), (390, 844, 'mobile')]:
            pg.set_viewport_size({'width': w, 'height': h})
            for name, f in [('audio', f'chapter-{n}-transcript.html'), ('reference', f'chapter-{n}-reference.html')]:
                assert pg.goto(f'{base}/{f}', wait_until='networkidle').status == 200
                info = pg.evaluate('''() => ({scroll: document.documentElement.scrollWidth, width: innerWidth, sections: document.querySelectorAll('[data-seek]').length,
                  tables: document.querySelectorAll('table').length, brokenAnchors: [...document.querySelectorAll('a[href^="#"]')].filter(a => !document.getElementById(a.hash.slice(1))).map(a => a.hash)})''')
                assert info['scroll'] <= w and not info['brokenAnchors'], (name, label, info)
                if name == 'audio': assert info['sections'] == expected, info
                pg.screenshot(path=str(root / 'qa' / f'page-{name}-{label}.png'))
                report['views'].append(dict(page=name, viewport=label, **info))
        # reference links back into the player must land on real sections
        pg.goto(f'{base}/chapter-{n}-reference.html')
        links = pg.evaluate('''() => [...document.querySelectorAll('a[href^="./#section-"]')].map(a => a.getAttribute('href'))''')
        pg.goto(f'{base}/chapter-{n}-transcript.html')
        ids = set(pg.evaluate('''() => [...document.querySelectorAll('section')].map(s => s.id)'''))
        bad = [l for l in links if l[3:] not in ids]
        assert not bad, bad
        report['reference_section_links'] = len(links)
        # play from a middle section
        btn = pg.locator('[data-seek]').nth(expected // 2); seek = float(btn.get_attribute('data-seek')); btn.click()
        pg.wait_for_function('() => {const a=document.querySelector("audio");return a.readyState>=2 && !a.paused && a.currentTime>0.5;}', timeout=30000)
        t1 = pg.locator('audio').evaluate('(a)=>a.currentTime'); pg.wait_for_timeout(800); t2 = pg.locator('audio').evaluate('(a)=>a.currentTime')
        assert t1 >= seek and t2 > t1; pg.locator('audio').evaluate('(a)=>a.pause()')
        report['playback'] = dict(seek_seconds=seek, advanced=[t1, t2])
        report['javascript_errors'] = errors; assert not errors, errors; b.close()
    srv.shutdown()
    (root / 'qa/page-check.json').write_text(json.dumps(report, indent=2) + '\n')
    print(f'Chapter {n}: page checks passed ({report["reference_section_links"]} reference links)')
if __name__ == '__main__': main()
