#!/usr/bin/env python3
"""Local content, ending, and signal checks; no audio is uploaded. Generic copy of the Chapter 5 check: pass --chapter NN."""
import argparse,sys
from datetime import datetime,timezone
import difflib,hashlib,json,re,subprocess,time
from pathlib import Path
# Chapter comes from --chapter NN (removed from argv before the Chapter 5 argument parser runs).
_i=sys.argv.index('--chapter');CH=sys.argv[_i+1];del sys.argv[_i:_i+2]
assert len(CH)==2 and CH.isdigit()
ROOT=Path(__file__).resolve().parents[2]/f'supplements/audio/chapter-{CH}-2026-10'
RECEIPTS=ROOT/'production/receipts'
QA=ROOT/'qa/audio'
MODEL=Path.home()/'.cache/whisper.cpp/ggml-small.en.bin'

def cmd(args):return subprocess.run(args,capture_output=True,text=True,check=True)
def tokens(s):
 # Normalize typographic differences and letter abbreviations, but retain
 # deliberately malformed examples for human inspection of ASR differences.
 s=s.lower().replace('’',"'")
 s=re.sub(r'\b([nvdp])-p(s?)\b',r'\1p\2',s)
 return re.findall(r"[a-z]+(?:'[a-z]+)?|\d+",s)
def check(rec):
 ident=rec['id'];stem=f'{ident}-take-{rec["take"]:02d}'
 audio=ROOT/'raw'/f'{stem}.mp3';digest=hashlib.sha256(audio.read_bytes()).hexdigest();assert digest==rec['sha256']
 report=QA/f'{stem}-check.json';out=QA/stem
 if report.exists():
  assert json.loads(report.read_text())['sha256']==digest;return
 wav=out.with_suffix('.wav');cmd(['ffmpeg','-v','error','-y','-i',str(audio),'-ar','16000','-ac','1',str(wav)])
 asr=cmd(['whisper-cli','-m',str(MODEL),'-f',str(wav),'-l','en','-ojf','-otxt','-of',str(out),'-np'])
 (QA/f'{stem}-asr.log').write_text(asr.stdout+asr.stderr)
 transcribed=' '.join(x['text'].strip() for x in json.loads(out.with_suffix('.json').read_text())['transcription'])
 expected=re.sub(r'</?(?:phoneme|break)[^>]*>','',rec['request']['text']);et=tokens(expected);at=tokens(transcribed)
 matcher=difflib.SequenceMatcher(None,et,at,autojunk=False)
 differences=[dict(kind=op,expected=' '.join(et[i:j]),recognized=' '.join(at[k:l]),expected_token_start=i,recognized_token_start=k) for op,i,j,k,l in matcher.get_opcodes() if op!='equal']
 levels=cmd(['ffmpeg','-v','info','-i',str(audio),'-af','loudnorm=print_format=json','-f','null','-']).stderr
 lev=json.loads(levels[levels.rindex('{'):levels.rindex('}')+1])
 tail=difflib.SequenceMatcher(None,et[-18:],at[-18:],autojunk=False).ratio()
 result=dict(id=ident,take=rec['take'],sha256=digest,checked_at=datetime.now(timezone.utc).isoformat(),model=str(MODEL),seconds=float(rec['probe']['format']['duration']),decode_passed=True,asr_text=transcribed,match_ratio=matcher.ratio(),tail_match_ratio=tail,expected_final_words=' '.join(et[-18:]),recognized_final_words=' '.join(at[-18:]),differences=differences,loudness={k:float(v) for k,v in lev.items() if k.startswith('input_')},limitation='Automatic transcription supports content and ending checks; it does not certify voice quality or pronunciation.')
 report.write_text(json.dumps(result,ensure_ascii=False,indent=2)+'\n');wav.unlink()
 print(ident,'take',rec['take'],'checked; match',round(matcher.ratio(),3),'tail',round(tail,3),';',len(differences),'differences',flush=True)

def main():
 ap=argparse.ArgumentParser();ap.add_argument('ids',nargs='*');ap.add_argument('--take',type=int,default=1);ap.add_argument('--watch',action='store_true');args=ap.parse_args()
 QA.mkdir(parents=True,exist_ok=True)
 man=json.loads((ROOT/'manifest.json').read_text());ids=args.ids or man['listening_order'];assert set(ids)<=set(man['listening_order'])|{l['language'].upper()+'01' for l in man.get('language_inputs',[])}
 checked=set();deadline=time.monotonic()+7200
 while len(checked)<len(ids):
  for i in ids:
   p=RECEIPTS/f'{i}-take-{args.take:02d}.json'
   if i not in checked and p.exists():
    d=json.loads(p.read_text())
    if d['status']=='downloaded':check(d);checked.add(i)
  if not args.watch:break
  if time.monotonic()>deadline:raise TimeoutError('Audio generation is still incomplete')
  if len(checked)<len(ids):time.sleep(3)
 print('Checked',len(checked),'of',len(ids),'requested sections.',flush=True)
if __name__=='__main__':main()
