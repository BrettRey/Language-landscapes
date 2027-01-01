#!/usr/bin/env python3
"""Assemble one chapter's audio companion locally (no ElevenLabs calls, no credits).

Generalizes supplements/audio/chapter-05-2026-10/production/assemble.py + finish-local-repairs.py. Raw takes are never modified.

Per section, in listening order:
  1. start from take 1 and its character alignment;
  2. splice in repair takes (take 2): the receipt's repair_span says which passage of the parent text the take replaces;
  3. splice in language-context targets (Multilingual v2 carrier sentences) over every occurrence of the written foreign phrase;
  4. apply production/assembly-overrides.json (free local edits: external donor clips, tempo changes), each located by text;
  5. gain-match every inserted clip to the audio it replaces, blend 5 ms at the edges, then loudness-normalize the track.
Then concatenate with the usual gaps and write mp3, m4b (with chapters), m3u, transcript and track-index.json to final/.
Every edit is recorded in qa/assembly-edits.json with a short preview clip in qa/assembly-previews/.

Usage: chapter_assemble.py --chapter 11 [--only ID ...]   (--only builds just those tracks, for inspection)
"""
import argparse, difflib, hashlib, json, re, subprocess, sys
from datetime import datetime, timezone
from pathlib import Path
import numpy as np

PROJECT = Path(__file__).resolve().parents[2]
RATE = 44100
TARGET, PEAK = -24.5, -1.6
LANG_NAMES = {'fr': 'French', 'ja': 'Japanese', 'cs': 'Czech', 'id': 'Indonesian'}


def cmd(args, **kw): return subprocess.run(args, capture_output=True, check=True, **kw)
def sha(p): return hashlib.sha256(Path(p).read_bytes()).hexdigest()
def clock(s):
    s = round(s); return f'{s // 3600:02d}:{s % 3600 // 60:02d}:{s % 60:02d}'

def samples(p):
    data = cmd(['ffmpeg', '-v', 'error', '-i', str(p), '-ac', '1', '-ar', str(RATE), '-f', 'f32le', '-']).stdout
    a = np.frombuffer(data, dtype='<f4').copy(); assert len(a) and np.isfinite(a).all(); return a

def write_wav(p, a, codec='pcm_s16le'):
    cmd(['ffmpeg', '-v', 'error', '-y', '-f', 'f32le', '-ar', str(RATE), '-ac', '1', '-i', 'pipe:0', '-c:a', codec, str(p)], input=a.astype('<f4').tobytes())

def levels(p):
    s = cmd(['ffmpeg', '-v', 'info', '-i', str(p), '-af', 'loudnorm=print_format=json', '-f', 'null', '-']).stderr.decode()
    d = json.loads(s[s.rindex('{'):s.rindex('}') + 1]); return {'input_i': float(d['input_i']), 'input_tp': float(d['input_tp'])}

def active_rms(a):
    frame = round(.02 * RATE)
    if len(a) < frame: return float(np.sqrt(np.mean(a * a))) or 1e-6
    f = a[:len(a) // frame * frame].reshape(-1, frame); power = np.mean(f * f, axis=1)
    keep = power[power > max(power.max() * .035, 1e-10)]
    return float(np.sqrt(keep.mean())) if len(keep) else 1e-6


class Comp:
    """A section's working audio plus a per-character alignment that follows every splice."""
    def __init__(self, a, chars, starts, ends): self.a, self.chars, self.starts, self.ends = a, chars, np.array(starts, float), np.array(ends, float)
    @classmethod
    def load(cls, root, ident, take):
        a = samples(root / f'raw/{ident}-take-{take:02d}.mp3')
        ap = root / f'raw/{ident}-take-{take:02d}-alignment.json'
        if not ap.exists(): return cls(a, '', [], [])  # audio recovered from history without alignment (Chapter 10 H01); usable only unedited
        al = json.loads(ap.read_text())['alignment']
        return cls(a, ''.join(al['characters']), al['character_start_times_seconds'], al['character_end_times_seconds'])
    def find_all(self, pattern):
        return [(m.start(), m.end()) for m in re.finditer(pattern, self.chars, re.I)]
    def bounds(self, i0, i1):
        """Sample bounds of chars [i0, i1): cut in the gap midpoints; section edges extend to the audio edges."""
        n = len(self.a)
        lo = 0 if i0 == 0 else round(max((self.ends[i0 - 1] + self.starts[i0]) / 2, self.starts[i0] - .04) * RATE)
        hi = n if i1 >= len(self.chars) else round(min((self.ends[i1 - 1] + self.starts[i1]) / 2, self.ends[i1 - 1] + .04) * RATE)
        return max(0, lo), min(n, hi)
    def splice(self, i0, i1, d, d_chars, d_starts, d_ends, label):
        """Replace chars [i0,i1) with clip d (whose own alignment is d_chars/d_starts/d_ends, in d's clock)."""
        l, h = self.bounds(i0, i1)
        assert 0 <= l < h <= len(self.a), (label, l, h)
        b = d.copy()
        old = self.a[l:h]
        gain = min(20 * np.log10(active_rms(old) / active_rms(b)), -1.8 - 20 * np.log10(max(np.max(np.abs(b)), 1e-6)))
        b *= 10 ** (gain / 20)
        n = min(round(.005 * RATE), len(b) // 4, len(old) // 4)
        if n > 1:
            ramp = np.linspace(0, 1, n)
            if l > 0: b[:n] = self.a[l:l + n] * (1 - ramp) + b[:n] * ramp
            if h < len(self.a): b[-n:] = b[-n:] * (1 - ramp) + self.a[h - n:h] * ramp
        delta = len(b) - (h - l)
        new_a = np.concatenate([self.a[:l], b, self.a[h:]])
        shift = l / RATE
        self.chars = self.chars[:i0] + d_chars + self.chars[i1:]
        self.starts = np.concatenate([self.starts[:i0], np.array(d_starts, float) + shift, self.starts[i1:] + delta / RATE])
        self.ends = np.concatenate([self.ends[:i0], np.array(d_ends, float) + shift, self.ends[i1:] + delta / RATE])
        self.a = new_a
        return dict(label=label, replaced_seconds=[l / RATE, h / RATE], inserted_seconds=len(b) / RATE, gain_db=round(float(gain), 2), output_interval=[l / RATE, (l + len(b)) / RATE])


def trim_donor(d, chars, starts, ends, j0, j1, section_start, section_end):
    """Donor clip for chars [j0,j1) of a clip: edges at char times +/- 40 ms, or the clip edge when the span touches it."""
    lo = 0 if j0 == 0 and section_start else max(0, round((starts[j0] - .04) * RATE))
    hi = len(d) if j1 >= len(chars) and section_end else min(len(d), round((ends[j1 - 1] + .04) * RATE))
    return d[lo:hi], chars[j0:j1], np.array(starts[j0:j1]) - lo / RATE, np.array(ends[j0:j1]) - lo / RATE


def latest_take(root, ident):
    t = max(int(p.stem.split('-take-')[1]) for p in (root / 'raw').glob(f'{ident}-take-0*.mp3'))
    return t


def phrase_regex(written):
    toks = []
    for w in written.split():
        e = re.escape(w)
        if w.lower() == 'ne': e = 'neh?'
        toks.append(e)
    return r'(?<![\w])' + r'\s+'.join(toks) + r'(?![\w])'


def silence_trim(a, thr=.004):
    idx = np.where(np.abs(a) > thr)[0]
    return a[max(0, idx[0] - round(.02 * RATE)): min(len(a), idx[-1] + round(.06 * RATE))] if len(idx) else a


def build_section(root, ident, man, carriers, overrides, log):
    comp = Comp.load(root, ident, 1)
    # 2. repair takes (receipts name the replaced passage of the parent text)
    for p in sorted((root / 'production/receipts').glob(f'{ident}-take-0[2-3].json'), reverse=True)[:1]:
        r = json.loads(p.read_text()); assert r['status'] == 'downloaded' and 'repair_span' in r, p
        src = r['source_text']; parent = (root / f'inputs/{ident}.txt').read_text()
        assert hashlib.sha256(parent.encode()).hexdigest() == r['repair_span']['parent_input_sha256'], (ident, 'input changed since the repair')
        ps, pe = r['repair_span']['start_character'], r['repair_span']['end_character']
        # Take 1 may predate wording changes made before the repair, so map the parent's span onto take 1 through their common text.
        blocks = [b for b in difflib.SequenceMatcher(None, parent, comp.chars, autojunk=False).get_matching_blocks() if b.size >= 8]
        def to_take1(idx, end):
            for b in blocks:
                if b.a <= idx < b.a + b.size or (end and b.a < idx <= b.a + b.size): return b.b + (idx - b.a)
            nxt = [b for b in blocks if b.a >= idx]; prv = [b for b in blocks if b.a + b.size <= idx]
            return (prv[-1].b + prv[-1].size) if end and prv else (nxt[0].b if nxt else len(comp.chars))
        i0, i1 = (0 if ps == 0 else to_take1(ps, False)), (len(comp.chars) if pe >= len(parent.rstrip()) else to_take1(pe, True))
        assert i0 < i1, (ident, i0, i1)
        comp_before = comp.chars[i0:i1]
        t = r['take']; dc = Comp.load(root, ident, t)
        d, c, s, e = trim_donor(dc.a, dc.chars, dc.starts, dc.ends, 0, len(dc.chars), i0 == 0, i1 >= len(comp.chars))
        rec = comp.splice(i0, i1, d, c, s, e, f'repair take {t}')
        rec.update(kind='repair', id=ident, reason=r['reason'], donor=f'raw/{ident}-take-{t:02d}.mp3', donor_sha256=sha(root / f'raw/{ident}-take-{t:02d}.mp3'), text=src, replaced_take1_text=comp_before); log.append(rec)
    # 3. language-context targets
    for lang, targets in carriers.items():
        for tg in targets:
            if tg['section'] != ident and ident not in tg.get('also_sections', []): continue
            cid, ctake, ctext = tg['carrier'], tg['take'], tg['carrier_alignment']
            hits = comp.find_all(phrase_regex(tg['written']))
            assert hits or tg['section'] != ident, (ident, 'foreign phrase not found', tg['written'])
            for i0, i1 in reversed(hits):
                d, c, s, e = ctext
                rec = comp.splice(i0, i1, d, c, s, e, f'{lang} target')
                rec.update(kind='language', id=ident, target=tg['written'], spoken=tg['text'], donor=f'raw/{cid}-take-{ctake:02d}.mp3', replaced_text=None); log.append(rec)
    # 4. overrides
    for o in overrides.get(ident, []):
        if o['kind'] == 'donor':
            hits = [m.span() for m in re.finditer(re.escape(o['text']), comp.chars)]
            assert len(hits) == 1, (ident, 'override text not unique', o['text'][:60], len(hits))
            i0, i1 = hits[0]
            dpath = root / o['donor']; d = silence_trim(samples(dpath))
            if 'donor_start' in o: d = samples(dpath)[round(o['donor_start'] * RATE):round(o['donor_end'] * RATE)]
            chars = o.get('new_text', o['text']); starts = np.linspace(0, len(d) / RATE, len(chars), endpoint=False); ends = starts + len(d) / RATE / len(chars)
            rec = comp.splice(i0, i1, d, chars, starts, ends, o['reason'])
            rec.update(kind='override', id=ident, donor=o['donor'], donor_sha256=sha(dpath), authorization=o['authorization'], text=o['text']); log.append(rec)
        elif o['kind'] == 'tempo':
            hits = [m.span() for m in re.finditer(re.escape(o['text']), comp.chars)]
            assert len(hits) == 1, (ident, 'tempo text not unique', o['text'])
            i0, i1 = hits[0]; l, h = comp.bounds(i0, i1)
            seg = comp.a[l:h]
            out = np.frombuffer(cmd(['ffmpeg', '-v', 'error', '-f', 'f32le', '-ar', str(RATE), '-ac', '1', '-i', 'pipe:0', '-af', f'atempo={o["atempo"]}', '-f', 'f32le', '-'], input=seg.astype('<f4').tobytes()).stdout, dtype='<f4').copy()
            n = min(round(.005 * RATE), len(out) // 4)
            if n > 1:
                ramp = np.linspace(0, 1, n)
                if l > 0: out[:n] = seg[:n] * (1 - ramp) + out[:n] * ramp
                if h < len(comp.a): out[-n:] = out[-n:] * (1 - ramp) + seg[-n:] * ramp
            delta = len(out) - len(seg)
            ratio = len(out) / len(seg)
            comp.a = np.concatenate([comp.a[:l], out, comp.a[h:]])
            lo_s, hi_s = l / RATE, h / RATE
            comp.starts = np.where(comp.starts >= hi_s - 1e-9, comp.starts + delta / RATE, np.where(comp.starts >= lo_s, lo_s + (comp.starts - lo_s) * ratio, comp.starts))
            comp.ends = np.where(comp.ends >= hi_s - 1e-9, comp.ends + delta / RATE, np.where(comp.ends >= lo_s, lo_s + (comp.ends - lo_s) * ratio, comp.ends))
            log.append(dict(kind='tempo', id=ident, label=o['reason'], text=o['text'], atempo=o['atempo'], replaced_seconds=[lo_s, hi_s], inserted_seconds=len(out) / RATE, output_interval=[lo_s, lo_s + len(out) / RATE], authorization=o['authorization']))
    return comp


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument('--chapter', required=True); ap.add_argument('--only', nargs='*')
    args = ap.parse_args(); ch = args.chapter.zfill(2); n_ch = int(ch)
    ROOT = PROJECT / f'supplements/audio/chapter-{ch}-2026-10'; OUT = ROOT / 'final'; QA = ROOT / 'qa'
    man = json.loads((ROOT / 'manifest.json').read_text()); assert man['script_status'] == 'approved'
    order, headings = man['listening_order'], {s['id']: s['subject'] for s in man['segments']}
    script = (ROOT / f'chapter-{ch}-scripts.md').read_text()
    written = dict(re.findall(r'<!-- speech:([A-Z][0-9]{2}) -->\n(.*?)\n<!-- /speech -->', script, re.S))
    assert set(order) <= set(written), set(order) - set(written)
    tex = (PROJECT / man['source']['snapshot']).read_text(); title = re.search(r'\\chapter\{([^}]*)\}', tex).group(1).strip()
    overrides_path = ROOT / 'production/assembly-overrides.json'
    overrides = json.loads(overrides_path.read_text()) if overrides_path.exists() else {}
    # language carriers: target audio cut from the carrier take's alignment
    carriers = {}
    for li in man['language_inputs']:
        lang = li['language']; cid = lang.upper() + '01'; take = latest_take(ROOT, cid)
        cc = Comp.load(ROOT, cid, take); ctext = (PROJECT / li['input_file']).read_text()
        assert cc.chars == ctext or cc.chars.strip() == ctext.strip(), (cid, 'carrier alignment differs from input')
        carriers[lang] = []
        for tg in li['targets']:
            j0, j1 = tg['start_character'], tg['end_character']; assert cc.chars[j0:j1] == tg['text'], (lang, cc.chars[j0:j1], tg['text'])
            d, c, s, e = trim_donor(cc.a, cc.chars, cc.starts, cc.ends, j0, j1, False, False)
            carriers[lang].append(dict(written=tg['written'], text=tg['text'], section=tg['section'], carrier=cid, take=take, carrier_alignment=(d, c, s, e),
                                       also_sections=sorted({x['section'] for x in li['targets']} - {tg['section']}) if lang == 'ja2' else []))
    for p in [OUT, OUT / 'tracks', OUT / 'wav', QA / 'assembly-previews']: p.mkdir(parents=True, exist_ok=True)
    entries, parts, cursor, edit_log = [], [], 0, []
    for number, i in enumerate(order, 1):
        if args.only and i not in args.only: continue
        log = []; comp = build_section(ROOT, i, man, carriers, overrides, log); a = comp.a.copy()
        for o in overrides.get(i, []):  # reworded donors (after generation): the transcript follows the audio
            if 'new_text' in o:
                assert written[i].count(o['text']) == 1, (i, 'reworded text not unique in the written section')
                written[i] = written[i].replace(o['text'], o['new_text'])
        ramp = round(.005 * RATE)
        if np.sqrt(np.mean(a[:ramp] ** 2)) < .0032: a[:ramp] *= np.linspace(0, 1, ramp)
        if np.sqrt(np.mean(a[-ramp:] ** 2)) < .0032: a[-ramp:] *= np.linspace(1, 0, ramp)
        probe = QA / f'{i}-pre-gain.wav'; write_wav(probe, a); before = levels(probe)
        gain = min(TARGET - before['input_i'], PEAK - before['input_tp']); a *= 10 ** (gain / 20); probe.unlink()
        wp, mp = OUT / 'wav' / f'{number:02d}-{i}.wav', OUT / 'tracks' / f'{number:02d}-{i}.mp3'
        write_wav(wp, a); measured = levels(wp); assert measured['input_tp'] <= -1.49, (i, measured)
        cmd(['ffmpeg', '-v', 'error', '-y', '-i', str(wp), '-c:a', 'libmp3lame', '-b:a', '192k', '-metadata', f'title={headings[i]}', '-metadata', 'artist=Brett Reynolds',
             '-metadata', f'album=Language Landscapes — Chapter {n_ch}', '-metadata', f'track={number}/{len(order)}', str(mp)])
        for k, rec in enumerate(log, 1):
            lo, hi = rec['output_interval']; pv = QA / 'assembly-previews' / f'{i}-{k:02d}.wav'
            seg = a[max(0, round((lo - 1.0) * RATE)): min(len(a), round((hi + 1.2) * RATE))] * 10 ** (gain / 20) / 10 ** (gain / 20)
            write_wav(pv, seg); rec['preview'] = str(pv.relative_to(ROOT)); rec['track_gain_db'] = round(float(gain), 2)
        edit_log += log
        gap = 1.5 if i in man['pause_after'] else .6
        if number == len(order): gap = .5
        entries.append(dict(number=number, id=i, title=headings[i], start_seconds=cursor / RATE, duration_seconds=len(a) / RATE, following_silence_seconds=gap, text=written[i],
                            mp3=str(mp.relative_to(OUT)), wav=str(wp.relative_to(OUT)), loudness=measured, gain_db=round(float(gain), 2), source=f'raw/{i}-take-01.mp3',
                            edits=[(r['kind'], r['label']) for r in log], mp3_sha256=sha(mp)))
        parts.extend([a, np.zeros(round(gap * RATE), dtype=np.float32)]); cursor += len(a) + round(gap * RATE)
        print(f'{number:02d}/{len(order)} {i}: {len(a) / RATE:.2f}s; {measured["input_i"]:.2f} LUFS; {len(log)} edit(s)', flush=True)
    (QA / 'assembly-edits.json').write_text(json.dumps(dict(chapter=n_ch, built_at=datetime.now(timezone.utc).isoformat(), edits=edit_log), ensure_ascii=False, indent=2) + '\n')
    if args.only: print('Partial build (--only); no master written.'); return
    master = np.concatenate(parts); total = len(master) / RATE; name = f'chapter-{ch}'
    write_wav(OUT / f'{name}.wav', master)
    cmd(['ffmpeg', '-v', 'error', '-y', '-i', str(OUT / f'{name}.wav'), '-c:a', 'libmp3lame', '-b:a', '192k', '-metadata', f'title=Language Landscapes — Chapter {n_ch}', '-metadata', 'artist=Brett Reynolds', str(OUT / f'{name}.mp3')])
    meta = [';FFMETADATA1', f'title=Language Landscapes — Chapter {n_ch}', 'artist=Brett Reynolds']
    for e in entries:
        meta += ['[CHAPTER]', 'TIMEBASE=1/1000', f'START={int(e["start_seconds"] * 1000)}', f'END={int((e["start_seconds"] + e["duration_seconds"] + e["following_silence_seconds"]) * 1000)}', 'title=' + e['title'].replace('=', ' ')]
    (QA / 'chapters.txt').write_text('\n'.join(meta) + '\n')
    cmd(['ffmpeg', '-v', 'error', '-y', '-i', str(OUT / f'{name}.wav'), '-i', str(QA / 'chapters.txt'), '-map_metadata', '1', '-c:a', 'aac', '-b:a', '96k', '-af', 'volume=-0.65dB', '-movflags', '+faststart', '-f', 'mp4', str(OUT / f'{name}.m4b')])
    langs = [LANG_NAMES.get(re.sub(r'\d+$', '', li['language']), li['language']) for li in man['language_inputs']]
    langs = list(dict.fromkeys(langs))
    intro = ['Adapted narrated companion. AI narration using the author’s approved voice' + (f', including {", ".join(langs[:-1]) + " and " + langs[-1] if len(langs) > 1 else langs[0]} examples.' if langs else '.')]
    text = [f'Language Landscapes — Chapter {n_ch}: {title}', *intro, '', 'The teaching examples and exercises are narrated, with instructions to pause. A written reference accompanies the audio.', '']
    for e in entries: text += [f'[{clock(e["start_seconds"])}] {e["number"]:02d}. {e["title"]}', '', e['text'], '']
    (OUT / f'{name}-transcript.txt').write_text('\n'.join(text).rstrip() + '\n')
    (OUT / f'{name}.m3u').write_text('#EXTM3U\n' + ''.join(f'#EXTINF:{round(e["duration_seconds"])},{e["number"]:02d}. {e["title"]}\n{e["mp3"]}\n' for e in entries))
    (OUT / 'track-index.json').write_text(json.dumps(dict(chapter=n_ch, title=title, status='complete', total_seconds=total, total_hhmmss=clock(total), track_count=len(entries), planned_segments=len(order),
                                                         built_at=datetime.now(timezone.utc).isoformat(), tracks=entries), ensure_ascii=False, indent=2) + '\n')
    (OUT / 'README.txt').write_text(f'Language Landscapes — Chapter {n_ch} audio companion\n\nRecorded: {len(order)} sections, {clock(total)}.\nNarration is AI-generated using the author’s approved voice clone.\nText is adapted from the chapter for listening; the book remains the source.\nRaw original MP3 downloads are retained separately; WAV files are working masters, not higher-quality originals.\n')
    print('Complete chapter:', clock(total), ';', len(entries), 'sections;', len(edit_log), 'edits.', flush=True)


if __name__ == '__main__':
    main()
