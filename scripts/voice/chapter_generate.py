#!/usr/bin/env python3
"""Generate explicit approved takes for one chapter, with a hard receipt-based budget.

Derived from the Chapter 5 generator (supplements/audio/chapter-05-2026-10/production/generate.py);
the route, receipts, ledger and budget guards are unchanged. Chapter, paths, ceiling and language
context ids come from the chapter manifest instead of being hard-coded.

No automatic paid retries. Pending requests block further spending until their
history is reconciled. Credentials remain in memory and are never logged.
"""
import argparse
from datetime import datetime,timezone
import base64,fcntl,hashlib,json,math,os,re
from pathlib import Path
import subprocess,time,urllib.request,urllib.error

PROJECT=Path(__file__).resolve().parents[2]
# Model-specific settings and dictionary version are frozen in the approved manifest.

def now():return datetime.now(timezone.utc).isoformat()
def sha(p):return hashlib.sha256(p.read_bytes()).hexdigest()
def save(p,d):
 q=p.with_suffix('.json.tmp');q.write_text(json.dumps(d,ensure_ascii=False,indent=2)+'\n');q.replace(p)
def command(args):return subprocess.run(args,capture_output=True,text=True,check=True)

def main():
 ap=argparse.ArgumentParser(description=__doc__)
 ap.add_argument('--chapter',required=True,help='Two-digit chapter number, e.g. 08')
 ap.add_argument('ids',nargs='+',help='Explicit segment IDs, or all for outstanding first takes')
 ap.add_argument('--take',type=int,choices=[1,2,3],default=1)
 ap.add_argument('--reason',help='Named confirmed defect; required for a repair take')
 ap.add_argument('--repair-text',type=Path,help='Exact contiguous passage from one approved input; repair takes only')
 ap.add_argument('--speech-overrides',type=Path,help='Explicitly authorized pronunciation/delivery substitutions for a repair')
 ap.add_argument('--dictionary-file',type=Path,help='Verified pronunciation dictionary for a bounded repair')
 args=ap.parse_args()
 assert re.fullmatch(r'[0-9]{2}',args.chapter)
 ROOT=PROJECT/f'supplements/audio/chapter-{args.chapter}-2026-10'
 RUN=ROOT/'production/receipts'
 assert not args.repair_text or (args.take>1 and len(args.ids)==1 and args.ids!=['all'])
 assert not args.speech_overrides or args.repair_text
 assert not args.dictionary_file or args.repair_text
 dictionary_repair=json.loads(args.dictionary_file.read_text()) if args.dictionary_file else None
 if dictionary_repair:assert dictionary_repair['verified'] and dictionary_repair['source_url']
 overrides=json.loads(args.speech_overrides.read_text()) if args.speech_overrides else None
 if overrides:assert overrides['authorization'] and set(args.ids)<=set(overrides['ids'])
 RUN.mkdir(exist_ok=True);(ROOT/'raw').mkdir(exist_ok=True)
 lock=(RUN/'generation.lock').open('a');fcntl.flock(lock,fcntl.LOCK_EX|fcntl.LOCK_NB)
 man=json.loads((ROOT/'manifest.json').read_text())
 assert man['script_status']=='approved' and man['budget']['generation_authorized']
 assert sha(ROOT/f'chapter-{args.chapter}-scripts.md')==man['review_sha256'],'Approved script changed'
 assert sha(PROJECT/man['source']['path'])==man['source']['sha256'],'Book source changed'
 assert args.take==1 or args.reason,'Specify the confirmed defect before a repair'
 segments={s['id']:s for s in man['segments']};context_ids=[]
 for item in man['language_inputs']:
  ident=item['language'].upper()+'01';assert ident not in segments,'Language context id collides with a section id';segments[ident]=dict(item,id=ident);context_ids.append(ident)
 order=man['listening_order']+context_ids
 inputs=list(segments.values())
 selected=order if args.ids==['all'] else args.ids
 assert len(selected)==len(set(selected)) and set(selected)<=set(order)
 assert args.take==1 or args.ids!=['all'],'No whole-chapter repair run'
 ceiling=man['budget']['authorized_ceiling'];assert isinstance(ceiling,int) and 0<ceiling<=30000,'Authorize a chapter ceiling first'
 pre=json.loads((ROOT/'production/preflight.json').read_text())
 assert pre['voice']['name']==man['voice_name'] and pre['voice']['category']=='professional'
 models={m['model_id']:m for m in pre['models']}
 assert all(s['model_id'] in pre['voice']['high_quality_base_model_ids'] for s in inputs)
 assert pre['dictionary']['latest_version_id']==man['pronunciation_dictionary_locator']['version_id']
 if args.ids==['all']:
  sample=json.loads((ROOT/'qa/continuous-sample-check.json').read_text())
  first=man['listening_order'][0]
  assert sample['status']=='technical_check_passed' and sample['id']==first
  assert sha(ROOT/f'raw/{first}-take-01.mp3')==sample['sha256']
 secret=subprocess.run(['/usr/bin/security','find-generic-password','-a',os.environ['USER'],'-s','elevenlabs-api-key','-w'],capture_output=True,text=True,check=True).stdout.rstrip('\r\n')
 def get(path):
  for attempt in range(3):
   try:
    with urllib.request.urlopen(urllib.request.Request('https://api.elevenlabs.io'+path,headers={'xi-api-key':secret}),timeout=60) as response:return json.load(response)
   except urllib.error.HTTPError as error:
    if error.code!=429 or attempt==2:raise
    retry=error.headers.get('Retry-After','60')
    delay=max(60,float(retry)) if retry.replace('.','',1).isdigit() else 60
    print('Read-only account check rate-limited; waiting',delay,'seconds before retry.',flush=True)
    time.sleep(delay)
 snapshot=None;snapshot_time=0
 def balance():
  nonlocal snapshot,snapshot_time
  if snapshot is None or time.monotonic()-snapshot_time>=60:
   d=get('/v1/user/subscription')
   snapshot={k:d[k] for k in ['character_count','character_limit','next_character_count_reset_unix']}
   snapshot['checked_at']=now();snapshot_time=time.monotonic()
  return dict(snapshot)
 def ledger():
  records=[json.loads(p.read_text()) for p in sorted(RUN.glob('*-take-*.json'))]
  assert all(d['status']=='downloaded' for d in records),'Pending receipt: recover history or finish local validation before continuing'
  return records,sum(d['credits_charged'] for d in records)
 for ident in selected:
  segment=segments[ident];textpath=PROJECT/segment['input_file'];text=textpath.read_text()
  model_id=segment['model_id'];rates=models[model_id]['model_rates']
  maximum_rate=rates['character_cost_multiplier']*rates['cost_discount_multiplier']
  assert 0<maximum_rate<=1
  settings=man['multilingual_settings'] if model_id=='eleven_multilingual_v2' else man['v4_settings'] if model_id=='eleven_v4' else man['settings']
  assert sha(textpath)==segment['sha256'] and len(text)==segment['characters'] and 0<len(text)<=5000
  repair_span=None
  if args.repair_text:
   excerpt=args.repair_text.read_text()
   assert excerpt and text.count(excerpt)==1,'Repair must be a unique exact passage from the approved script'
   repair_span={'start_character':text.index(excerpt),'end_character':text.index(excerpt)+len(excerpt),'parent_input_sha256':segment['sha256']}
   text=excerpt
  source_text=text
  if overrides:
   substitutions=overrides['replacements'];pattern=r'\b(?:'+'|'.join(re.escape(k) for k in sorted(substitutions,key=len,reverse=True))+r')\b'
   text=re.sub(pattern,lambda m:substitutions[m[0]],text)
   assert text!=source_text,'Speech overrides did not apply'
  receipt=RUN/f'{ident}-take-{args.take:02d}.json';audio=ROOT/'raw'/f'{ident}-take-{args.take:02d}.mp3'
  records,spent=ledger()
  if receipt.exists():
   old=json.loads(receipt.read_text());assert old['status']=='downloaded' and sha(audio)==old['sha256']
   print(ident,'already downloaded; skipped',flush=True);continue
  assert not audio.exists(),'Existing audio must not be overwritten'
  if args.take>1:
   assert any(d['id']==ident and d['take']==args.take-1 for d in records)
   assert sum(d['id']==ident and d['take']>1 for d in records)<2
  upper=math.ceil(len(text)*maximum_rate)
  assert spent+upper<=ceiling,f'Hard budget guard: {spent}+{upper}>{ceiling}'
  if records:
   observed={}
   for model in models:
    subset=[d for d in records if d['request']['model_id']==model]
    observed[model]=(sum(d['credits_charged'] for d in subset)/sum(d['characters'] for d in subset)) if subset else {'eleven_multilingual_v2':0.441,'eleven_v4':0.44}.get(model,0.22)
   done={d['id'] for d in records if d['take']==1}
   remaining=sum(math.ceil(s['characters']*observed[s['model_id']]) for s in inputs if s['id'] not in done)
   assert spent+remaining<=ceiling,'Observed charge projects above chapter allowance; stop before continuing'
  before=balance();assert before['character_limit']-before['character_count']>=upper
  body={'text':text,'model_id':model_id,'voice_settings':settings}
  if model_id=='eleven_flash_v2':body['pronunciation_dictionary_locators']=[dictionary_repair['locator'] if dictionary_repair else man['pronunciation_dictionary_locator']]
  record={'id':ident,'take':args.take,'status':'requesting','started_at':now(),'characters':len(text),'input_sha256':segment['sha256'],'voice_id':man['voice_id'],'output_format':'mp3_44100_192','request':body,'balance_before':before,'credits_spent_before':spent,'maximum_request_credits':upper,'authorized_ceiling':ceiling,'reason':args.reason}
  if repair_span:record['repair_span']=repair_span
  if overrides:record['source_text']=source_text;record['speech_overrides']=overrides
  if dictionary_repair:record['dictionary_repair']=dictionary_repair
  save(receipt,record)
  print(ident,'requesting',len(text),'characters;',spent,'credits spent so far',flush=True)
  req=urllib.request.Request('https://api.elevenlabs.io/v1/text-to-speech/'+man['voice_id']+'/with-timestamps?output_format=mp3_44100_192',data=json.dumps(body).encode(),headers={'xi-api-key':secret,'Content-Type':'application/json','Accept':'application/json'},method='POST')
  with urllib.request.urlopen(req,timeout=600) as response:
   record['response_headers']={k.lower():v for k,v in response.headers.items() if k.lower() in ['request-id','history-item-id','character-cost','content-type']}
   response_data=json.load(response)
  data=base64.b64decode(response_data.pop('audio_base64'),validate=True)
  alignment=ROOT/'raw'/f'{ident}-take-{args.take:02d}-alignment.json';save(alignment,response_data)
  record['alignment_file']=str(alignment.relative_to(ROOT))
  part=audio.with_suffix('.mp3.part');part.write_bytes(data);part.replace(audio)
  record.update(status='downloaded_unchecked',completed_at=now(),bytes=len(data),sha256=sha(audio))
  save(receipt,record)
  command(['ffmpeg','-v','error','-i',str(audio),'-f','null','-'])
  probe=json.loads(command(['ffprobe','-v','error','-show_entries','format=duration:stream=sample_rate,channels,bit_rate','-of','json',str(audio)]).stdout)
  charged=int(record['response_headers']['character-cost']);after=balance()
  record.update(status='downloaded',probe=probe,credits_charged=charged,credit_source='response character-cost header',balance_after=after,account_snapshot_note='Balance snapshots are cached for up to 60 seconds to respect read limits. Per-request charges use the response header; the complete ledger is reconciled against history and a fresh account counter after generation.')
  save(receipt,record)
  duration=float(probe['format']['duration']);print(ident,'downloaded;',round(duration,2),'seconds;',charged,'credits; chapter total',spent+charged,flush=True)
  assert 0<=charged<=upper and spent+charged<=ceiling,'Unexpected charge: stop'
  spoken=re.sub(r'</?(?:phoneme|break)[^>]*>','',text);assert (1<len(spoken)/duration<25 if ident in context_ids else 6<len(spoken)/duration<22),'Unusual duration: inspect content before continuing'
 records,spent=ledger();print('Requested batch finished;',len(records),'takes;',spent,'credits charged.',flush=True)

if __name__=='__main__':main()
