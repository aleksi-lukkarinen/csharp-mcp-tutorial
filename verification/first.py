"""Run from a lab root. The adapter is deliberately absent from the oracle."""
import subprocess as sp, json, os, sys, re, selectors, shutil
from pathlib import Path
out=Path(sys.argv[1]).absolute()
out.mkdir(parents=True,exist_ok=True)
s="src/Server/bin/Debug/net10.0/Server.dll"
r="fixtures/Atlas/bin/Debug/net10.0"
p=r+"/Atlas.dll"
expected=["System.Threading.Tasks.Task<System.String> ReadAsync(System.String path)","System.Threading.Tasks.Task<System.String> ReadAsync(System.String path, System.Threading.CancellationToken cancellationToken)"]
def verify(result,case):
    if case=='refused':
        assert result.get('isError') and 'refused' in str(result).lower(),result
        return
    assert not result.get('isError')
    ds=result['structuredContent']['declarations']
    assert [x['signature'] for x in ds]==(expected if case=='match' else []),ds
    assert all(x['name']=='ReadAsync' and x['declaringType']=='Atlas.Reader' for x in ds)
def args(case):
    return {'path':s if case=='refused' else p,'nameContains':'NoSuchMember' if case=='empty' else 'ReadAsync'}
def request(i,method,**fields):
    return {'jsonrpc':'2.0','id':i,'method':method,'params':{'_meta':{'io.modelcontextprotocol/protocolVersion':'2026-07-28','io.modelcontextprotocol/clientCapabilities':{}},**fields}}
requests=[request(1,'server/discover'),request(90,'server/discover'),request(2,'tools/list')]
requests[1]['params']['_meta']['io.modelcontextprotocol/protocolVersion']='2099-01-01'
cases={3:'match',4:'match',5:'empty',6:'invalid',7:'match',8:'refused'}
for i,c in cases.items():
    a=args(c)
    if c=='invalid': a['nameContains']=123
    requests.append(request(i,'tools/call',name='search_api',arguments=a))
def compact(d): return json.dumps(d,ensure_ascii=False,separators=(',',':'))+'\n'
def check(i,d):
    assert d['id']==i,(i,d)
    if i==1: assert 'tools' in d['result']['capabilities']
    if i==90: assert d['error']['code']==-32022
    if i==2:
        t=d['result']['tools'][0]
        assert t['name']=='search_api' and set(t['inputSchema']['required'])=={'path','nameContains'}
    if i==6: assert 'error' in d or d['result'].get('isError')
    if i in cases and i!=6: verify(d['result'],cases[i])
with (out/'server.err').open('w') as err,(out/'requests.ndjson').open('w') as lines,(out/'replies.ndjson').open('w') as replies:
    cmd=['dotnet',s,'--root',r]
    print('raw',cmd,flush=True)
    child=sp.Popen(cmd,stdin=sp.PIPE,stdout=sp.PIPE,stderr=err,text=True)
    sel=selectors.DefaultSelector()
    sel.register(child.stdout,selectors.EVENT_READ)
    try:
        for req in requests:
            line=compact(req)
            lines.write(line)
            child.stdin.write(line)
            child.stdin.flush()
            assert sel.select(timeout=15),'deadline'
            reply=child.stdout.readline()
            replies.write(reply)
            check(req['id'],json.loads(reply))
        child.stdin.close()
        assert child.wait(10)==0
        print('raw exit=0,',len(requests),'replies')
    finally:
        if child.poll() is None: child.kill()
for c in ['list','match','empty','refused']:
    cmd=['npx','--yes','@modelcontextprotocol/inspector@2.19.0','--cli','dotnet',s,'--root',r,'--method','tools/list' if c=='list' else 'tools/call']
    if c!='list': cmd+=['--tool-name','search_api','--tool-arg']+[k+'='+v for k,v in args(c).items()]
    a=sp.run(cmd,capture_output=True,text=True,timeout=45)
    print(cmd,'exit',a.returncode,flush=True)
    (out/('inspector-'+c+'.json')).write_text(a.stdout)
    (out/('inspector-'+c+'.err')).write_text(a.stderr)
    d=json.loads(a.stdout)
    if c=='list': assert 'search_api' in str(d)
    else: verify(d,c)
    if c!='refused': assert a.returncode==0
print('PASS discovery, two exact source signatures, absence, refusal, protocol rejection and recovery')
