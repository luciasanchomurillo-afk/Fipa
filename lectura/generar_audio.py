import json, pathlib, subprocess, concurrent.futures
root=pathlib.Path(__file__).resolve().parent
fichas=json.loads((root/'datos.json').read_text(encoding='utf-8'))
tasks=[]
def add(f,kind,values):
    for i,text in enumerate(values):
        dest=root/'audio'/f['id']/(kind+'-'+str(i)+'.mp3')
        tasks.append((dest,text))
for f in fichas:
    add(f,'palabras-sil',f['syllables']);add(f,'palabras',f['words'])
    if f.get('extra'):
        add(f,'suave-sil',f['extra']['syllables']);add(f,'suave',f['extra']['words'])
    if f['sentences']:
        add(f,'oraciones-sil',[s[0].upper()+s[1:] for s in f['syllables']]);add(f,'oraciones',f['sentences'])
def generate(task):
    dest,text=task
    dest.parent.mkdir(parents=True,exist_ok=True)
    if dest.exists() and dest.stat().st_size>100: return
    wav=subprocess.run(['espeak-ng','-v','es','-s','135','--stdout',text],check=True,capture_output=True).stdout
    subprocess.run(['ffmpeg','-hide_banner','-loglevel','error','-y','-i','pipe:0','-ac','1','-ar','24000','-codec:a','libmp3lame','-b:a','32k',str(dest)],input=wav,check=True)
with concurrent.futures.ThreadPoolExecutor(max_workers=4) as pool:
    list(pool.map(generate,tasks))
assert all(d.exists() and d.stat().st_size>100 for d,t in tasks)
print(f'{len(tasks)} archivos MP3 generados para {len(fichas)} fichas.')
