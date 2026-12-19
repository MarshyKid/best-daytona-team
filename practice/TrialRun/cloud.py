"""Run from this directory. Uses real provider credits only when invoked."""
import json,sys,os,urllib.request,urllib.error
from pathlib import Path
from importlib.metadata import version
from dotenv import load_dotenv

def browser():
    from daytona import Daytona
    client=Daytona()
    box=client.v2.create()
    try:
        print('Daytona sandbox',box.id,flush=True)
        for name in ['shop.py','smoke.py','verify.py','products.json','index.html']:
            box.fs.write_bytes('/tmp/'+name,Path(name).read_bytes())
        for cmd in [
            'cd /tmp && python3 -m venv env && env/bin/pip install -q playwright=='+version('playwright'),
            # Playwright's bundled Node needs libatomic before it can install Chromium.
            'if ! python3 -c "import ctypes; ctypes.CDLL(\'libatomic.so.1\')" 2>/dev/null; then '
            'if [ "$(id -u)" = 0 ]; then apt-get update -qq && apt-get install -y libatomic1; '
            'else sudo -n apt-get update -qq && sudo -n apt-get install -y libatomic1; fi; fi',
            'cd /tmp && env/bin/python -m playwright install --with-deps chromium --only-shell',
            'cd /tmp && env/bin/python smoke.py']:
            print(cmd,flush=True)
            res=box.process.run(cmd,execution_timeout=150,timeout=165)
            if res.exit_code != 0:
                print("Sandbox process failed",res.reason,res.exit_code)
                raise RuntimeError("Sandbox process failed")
        Path('daytona-results').mkdir(exist_ok=True)
        for name in ['latest.png','blocked.png','guest.png','silent.png','report.json']:
            data=box.fs.read_bytes('/tmp/'+name)
            if name.endswith('.png') and not data.startswith(b'\x89PNG\r\n\x1a\n'):
                raise ValueError('Invalid screenshot')
            if name=='report.json' and not json.loads(data):
                raise ValueError('Empty report')
            (Path('daytona-results')/name).write_bytes(data)
        print('PASS: downloaded screenshots and results')
    finally:
        box.delete()
        print('Deleted sandbox')

def probe(provider,base):
    key=os.environ.get(provider+'_API_KEY')
    model=os.environ.get(provider+'_MODEL')
    if not key or not model:raise ValueError('Set '+provider+'_API_KEY and '+provider+'_MODEL')
    payload={'model':model,'messages':[{'role':'user','content':'Reply with the single word ready.'}]}
    req=urllib.request.Request(base+'/chat/completions',data=json.dumps(payload).encode(),
      headers={'Authorization':'Bearer '+key,'Content-Type':'application/json'})
    with urllib.request.urlopen(req,timeout=40) as resp:
        msg=json.load(resp)['choices'][0]['message']['content']
        if not isinstance(msg,str) or not msg.strip():raise RuntimeError('Empty model response')
        print(provider,'PASS: received text')
if __name__=='__main__':
    load_dotenv(Path(__file__).with_name('.env'),interpolate=False)
    if sys.argv[1:]==['browser']:
        if not os.getenv('DAYTONA_API_KEY'):
            sys.exit('Daytona NOT VERIFIED: set DAYTONA_API_KEY')
        try:browser()
        except Exception as e:
            sys.exit('Daytona check failed ('+type(e).__name__+'). Check the dashboard for remaining sandboxes.')
    elif sys.argv[1:]==['models']:
        failed=False
        for provider,base in [('QWEN','https://ap-southeast-1.maas.qwencloudapi.com/compatible-mode/v1'),('NOSANA','https://inference.nosana.com/v1')]:
            if not all(os.getenv(provider+s) for s in ('_API_KEY','_MODEL')):
                print(provider,'NOT VERIFIED: missing key or model')
                failed=True
                continue
            try:probe(provider,base)
            except Exception as e:
                failed=True
                print(provider,'NOT VERIFIED:',type(e).__name__,getattr(e,'code',''))
        sys.exit(int(failed))
    else:sys.exit('Use python cloud.py browser or python cloud.py models')
