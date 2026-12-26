"""CITYFIT | municipal pilot screening, not procurement approval."""
import csv, hashlib, io, os, re, unicodedata, zipfile
from pathlib import Path
from functools import lru_cache
from urllib.parse import urlsplit
from datetime import datetime, timezone
from concurrent.futures import ThreadPoolExecutor
from html import escape as esc
import requests, numpy as np, onnxruntime as ort
from tokenizers import Tokenizer
from bs4 import BeautifulSoup

SOURCE = 'vw_Directorio_Startups_GovTech.csv'
ORIGIN = 'https://www.kaggle.com/competitions/gov-tech-match-ai-hackaton/data'
ROOT = Path(os.getenv('CITY','/tmp/cityfit'))
ROOT.mkdir(parents=True,exist_ok=True)
REV = '761b726dd34fb83930e26aab4e9ac3899aa1fa78'
def directory():
    if Path('/kaggle/input').exists():
        raw = next(Path('/kaggle/input').rglob(SOURCE)).read_bytes()
    else:
        with zipfile.ZipFile(Path.home()/'Downloads/gov-tech-match-ai-hackaton.zip') as z:
            raw = z.read(next(n for n in z.namelist() if n.endswith('/'+SOURCE) or n==SOURCE))
    rows=list(csv.DictReader(io.StringIO(raw.decode('utf-8-sig'))))
    return rows,hashlib.sha256(raw).hexdigest()

def asset(name,digest):
    dest=ROOT/Path(name).name
    if not dest.exists():
        r=requests.get(f'https://huggingface.co/Xenova/multilingual-e5-small/resolve/{REV}/{name}',timeout=120)
        r.raise_for_status()
        if hashlib.sha256(r.content).hexdigest()!=digest: raise ValueError(name)
        dest.write_bytes(r.content)
    if hashlib.sha256(dest.read_bytes()).hexdigest()!=digest: raise ValueError(name)
    return str(dest)

def norm(s):
    return ''.join(c for c in unicodedata.normalize('NFKD',s.lower()) if not unicodedata.combining(c))

@lru_cache(None)
def model():
    tok=Tokenizer.from_file(asset('tokenizer.json','0b44a9d7b51c3c62626640cda0e2c2f70fdacdc25bbbd68038369d14ebdf4c39'))
    tok.enable_truncation(max_length=192)
    tok.enable_padding(pad_id=1,pad_token='<pad>')
    opts=ort.SessionOptions()
    opts.intra_op_num_threads=3
    session=ort.InferenceSession(asset('onnx/model_quantized.onnx','f80102d3f2a1229f387d3c81909990d8945513e347b0eab049f7de3c6f98c193'),opts,providers=['CPUExecutionProvider'])
    return tok,session

def embed(texts):
    tok,session=model()
    out=[]
    for i in range(0,len(texts),12):
        batch=tok.encode_batch(texts[i:i+12])
        inputs={k:np.array([getattr(x,a) for x in batch],dtype=np.int64) for k,a in
                [('input_ids','ids'),('attention_mask','attention_mask'),('token_type_ids','type_ids')]}
        mask=inputs['attention_mask'][:,:,None]
        vec=(session.run(None,inputs)[0]*mask).sum(1)/mask.sum(1)
        out.extend(vec/np.linalg.norm(vec,axis=1,keepdims=True))
    return np.array(out)

def index(rows,version):
    f=ROOT/(version+'-'+REV+'-192-v1.npy')
    if not f.exists():
        vectors=embed(['passage: '+r['nombre_solucion']+' '+r['descripcion_solucion'] for r in rows])
        np.save(f,vectors)
    return np.load(f,allow_pickle=False)

# Search only HTTPS pages of directory publishers. No user query leaves the kernel.
import ipaddress, socket, time
def page_url(raw):
    u=urlsplit(raw.strip() if '://' in raw else 'https://'+raw.strip())
    if u.scheme not in ('http','https') or not re.fullmatch(r'[a-z0-9.-]+\.[a-z]{2,}',u.hostname or '') or '@' in u.netloc:
        return ''
    return 'https://'+u.hostname+(u.path or '/')

@lru_cache(96)
def page(url, hour):
    if not url: return 'Missing site',[]
    try:
        host=urlsplit(url).hostname
        if not all(ipaddress.ip_address(x[4][0]).is_global for x in socket.getaddrinfo(host,443)):
            return 'Restricted host',[]
        with requests.get(url,timeout=(3,4),stream=True,allow_redirects=False) as r:
            if r.status_code!=200 or 'html' not in r.headers.get('Content-Type',''):
                return 'HTTP '+str(r.status_code),[]
            buf=bytearray()
            for block in r.iter_content(16384):
                buf.extend(block)
                if len(buf)>900000:break
        doc=BeautifulSoup(bytes(buf),'html.parser')
        return datetime.now(timezone.utc).strftime('%Y-%m-%d %H:%M UTC'),[' '.join(t.stripped_strings)[:240] for t in doc.select('title,h1,h2,h3,p,li') if len(t.get_text(strip=True))>14][:180]
    except (OSError,ValueError,requests.RequestException):
        return 'Site unavailable',[]

def terms(q):
    omit=set('para como queremos municipio ciudad necesitamos necesito municipal una los las del con por the and city from need want our via can help residents'.split())
    return set(re.findall('[a-z]{3,}',norm(q)))-omit

def search(item):
    url=page_url(item['row']['pagina_web'])
    stamp,lines=page(url,int(time.time()/3600))
    keys=item['keys']
    best=max(lines,key=lambda line:sum(3 if w in {'baches','agua','residuos','alumbrado'} else 1 for w in terms(line)&keys),default='')
    item['web']=(url,stamp,best if terms(best)&keys else '')

Q='Necesitamos recibir denuncias de baches con fotos por WhatsApp.'
NONE='Detección de sismos lunares en cráteres de la Luna'

# Keep procurement and legal limits immutable. Only workload and channel readiness can be revisited.
from itertools import combinations
def screen(r,country,free,volume,ready,legal,channel):
    checks=[]
    def check(label,status,proof,action=''):
        checks.append((label,status,proof or 'Not documented',action))
    area=r['paises_operacion']
    check('Country','OK' if re.search(r'\b'+re.escape(norm(country))+r'\b',norm(area)) else '?',area)
    offer=r['disposicion_piloto']
    detail=r['poc_piloto_gratuito']
    if free:
        status='STOP' if re.search('reducido|reduzido|directa|direta',norm(offer)) else '?' if not offer or re.match(r'(no|nao|aun no)\b',norm(detail.strip())) else (
            'OK' if re.search('sin costo|sem custos',norm(offer)) and re.search(r'\b(si|sim|gratuito|gratis)\b',norm(detail)) else '?')
        check('Free pilot',status,offer+' '+detail[:185])
    if volume:
        m=re.search(r'hasta\s+(\d+)\s+denuncias',norm(detail)) if free else None
        cap=int(m[1]) if m else None
        check('Reports / pilot','?' if not cap else 'OK' if volume<=cap else 'STOP',
              detail[:200] if cap else 'Ask for a written volume limit.',
              f'Scope a new pilot to {cap} reports. Route {volume-cap} separately.' if cap and volume>cap else '')
    if channel:
        check('Channel','OK' if 'whatsapp' in norm(r['descripcion_solucion']) else '?','WhatsApp mentioned' if 'whatsapp' in norm(r['descripcion_solucion']) else 'Confirm channel')
        check('IT readiness','OK' if ready else 'STOP','City input','Provision a municipal WhatsApp channel.' if not ready else '')
    check('Policy','OK' if legal else 'STOP','City permits exploratory review' if legal else 'Legal hold')
    failures=[x for x in checks if x[1]!='OK']
    fixes=[x[3] for x in failures if x[3]]
    unlock=next((s for k in range(1,len(fixes)+1) for s in combinations(fixes,k)
                 if all(x[3] in s for x in failures)),())
    return checks,unlock

def match(rows,vectors,q=Q,country='Argentina',free=True,volume=200,ready=True,legal=True,web=True,channel=True):
    country=country.strip()
    if not country or not terms(q) or not 0<=volume<=10000000:
        raise ValueError('Enter a need, country and non-negative workload.')
    keys=terms(q)
    trans={'potholes':'baches','pothole':'baches','photos':'fotos','photo':'foto','waste':'residuos','water':'agua','lighting':'alumbrado','reports':'denuncias','traffic':'transito','trash':'basura','parking':'estacionamiento','recycling':'reciclaje'}
    keys={trans.get(k,k) for k in keys}
    scores=vectors@embed(['query: '+q])[0]
    hits=[]
    for i,r in enumerate(rows):
        desc=r['descripcion_solucion']
        overlap=keys&terms(desc)
        if not overlap or len(overlap)<min(2,len(keys)) or scores[i]<.78:continue
        if not (overlap-{'con','por','whatsapp','fotos','para','de','una','que','the','las','los','necesitamos','and','for','como','una','via'}):continue
        if not (keys & {'baches','agua','residuos','alumbrado','transito','basura','estacionamiento','reciclaje'}) <= overlap:continue
        checks,unlock=screen(r,country,free,volume,ready,legal,channel or 'whatsapp' in keys)
        state='REVIEW' if all(x[1]=='OK' for x in checks) else 'RESCOPE' if unlock else 'BLOCKED' if any(x[1]=='STOP' for x in checks) else 'VERIFY'
        sentences=re.split(r'(?<=[.!?])\s+|\n',desc)
        quote=max(sentences,key=lambda t:len(terms(t)&keys))[:310]
        hits.append(dict(row=r,id=i+1,keys=keys,checks=checks,state=state,unlock=unlock,quote=quote,
                         score=float(scores[i]),lex=len(overlap)))
    base=sorted(hits,key=lambda x:-x['lex'])
    hits.sort(key=lambda x:(['REVIEW','RESCOPE','VERIFY','BLOCKED'].index(x['state']),-x['score']-.04*x['lex']))
    result=hits[:3]
    if web and result:
        with ThreadPoolExecutor(3) as pool:list(pool.map(search,result))
    return dict(query=q,country=country,volume=volume,free=free,ready=ready,legal=legal,
                channel=channel or 'whatsapp' in keys,hits=result,count=len(hits),baseline=base[:1])

if __name__=='__main__':
    rows,version=directory()
    vectors=index(rows,version)
    for args in [{},{'volume':201},{'q':NONE},{'ready':False},{'legal':False}]:
        res=match(rows,vectors,web=False,**args)
        print(args,res['count'],[(x['id'],x['state'],x['unlock']) for x in res['hits']], [x['id'] for x in res['baseline']])

def panel(res):
    hits=res['hits']
    top=hits[0] if hits else None
    status=top['state'] if top else 'NO MATCH'
    headline={'REVIEW':'Invite to a scoping call.','RESCOPE':'Change the pilot first.',
              'VERIFY':'Ask before shortlisting.','BLOCKED':'Hold the shortlist.',
              'NO MATCH':'No supported match.'}[status]
    color='#77ceff' if status=='REVIEW' else '#ffab72'
    vol=res['volume']
    baseline=res['baseline']
    bars=''.join(f'<i style="display:inline-block;width:2.4%;height:{10+((n*17)%23)}px;background:{color};margin-right:0.8%"></i>' for n in range(30))
    html=f"""<section style="font:15px/1.55 system-ui;color:#eaf1fb;background:#0e1729;border-radius:15px;overflow:hidden">
    <div style="padding:20px 5%;background:linear-gradient(114deg,#101b30,#213964)">
    <div style="font:700 13px monospace;letter-spacing:2px;color:#9edaff">◩ CITYFIT &nbsp; / &nbsp; MUNICIPAL PILOTS &nbsp; · &nbsp; {esc(res['country'].upper())}</div>
    <div style="font-size:18px;margin:18px 0">{esc(res['query'])}</div>
    <div style="display:flex;align-items:center;gap:20px;flex-wrap:wrap"><div style="flex:2;min-width:210px">
    <b style="color:{color};font:700 12px monospace">{status} &nbsp; / &nbsp; {res['count']} TOPIC HITS</b>
    <div style="font-size:clamp(24px,3vw,40px);font-weight:800;letter-spacing:-1px;line-height:1.12">{headline}</div></div>
    <div style="min-width:140px;flex:1"><b style="font-size:30px">{vol or '—'}</b> reports / pilot<br>{bars}</div></div>
    <div style="margin-top:18px;color:#ccdbf5">{'Free pilot required' if res['free'] else 'Quote review allowed'} · {'Channel ready' if res['ready'] else 'Channel pending'} · {'Policy clear for review' if res['legal'] else 'Legal hold'}</div></div>"""
    if not hits:
        html+='<div style="padding:22px 5%">No description cleared both search tests. Try a service and a concrete task in Spanish. Request market research if the gap persists.</div>'
    for n,h in enumerate(hits):
        r=h['row']
        title=esc(r['nombre_empresa'])
        html+=f"""<div style="padding:19px 5%;border-top:1px solid #364664">
        <div style="color:#abc0df;font:13px monospace">0{n+1} &nbsp; / &nbsp; RECORD {h['id']} &nbsp; · &nbsp; {h['state']}</div>
        <div style="font-size:23px;font-weight:bold;margin:6px 0">{title}</div>
        <div style="color:#cbd7ec">{esc(h['quote'])}</div>"""
        for a in h['unlock']:
            html+=f'<div style="background:#432d29;color:#ffbe8f;padding:12px;margin-top:10px">{esc(a)}</div>'
        for label,s,proof,_ in h['checks']:
            tint='#8fd4ff' if s=='OK' else '#ffbb87'
            html+=f'<details style="margin-top:7px;border-bottom:1px solid #304059;padding:4px"><summary style="cursor:pointer;color:{tint}">{s}　{label}</summary>{esc(proof)}</details>'
        if not h['unlock'] and h['state']!='REVIEW':
            html+='<p>Confirm or resolve first · '+', '.join(x[0] for x in h['checks'] if x[1]!='OK')+'</p>'
        if 'web' in h:
            url,stamp,line=h['web']
            link=f'<a href="{esc(url)}" style="color:#82d1ff" target="_blank" rel="noopener noreferrer">Publisher ↗</a>' if url else 'No link'
            html+=f'<div style="margin-top:14px">{link} · {esc(stamp)}<br>{esc(line or "No corroborating excerpt. Verify directly.")}</div>'
        html+=f'<small style="color:#b7c9e3">Directory claim · <a style="color:#92cfff" href="{ORIGIN}">{SOURCE}</a> · record {h["id"]} · E5 cosine {h["score"]:.3f}</small></div>'
    if baseline:
        b=baseline[0]
        html+=f'<div style="padding:14px 5%;background:#21304a">Keyword order among topic hits → {esc(b["row"]["nombre_empresa"])} · {b["state"]}</div>'
    return html+"""<div style="padding:18px 5%;color:#bac8df">Before a trial, confirm duration, capacity, local data handling and full cost in writing. Test with synthetic reports and a human reviewer. Never auto-enforce. Publisher text is context only. A review is not approval.</div></section>"""
