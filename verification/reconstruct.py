"""Rehearse file replacements from rendered listings over a pristine learner ZIP."""
import subprocess as sp, tempfile, zipfile, sys
from pathlib import Path
from lxml import html
base=Path.cwd()
site=Path('dist')
doc=html.parse(str(site/'index.html'),parser=html.HTMLParser(encoding='UTF-8'))
root=Path(tempfile.mkdtemp(prefix='MCP study '))
zipfile.ZipFile(site/'START.zip').extractall(root)
print('extracted',root)
def run(*cmd):
    print('+',*cmd,flush=True)
    sp.run(cmd,cwd=root,check=True,timeout=180)
    print('exit=0')
run('dotnet','--version')
run('dotnet','build','Inspector.slnx')
run('dotnet','test','--solution','Inspector.slnx','--no-build','--minimum-expected-tests','1')
for stage in sys.argv[1:]:
    figures=doc.xpath(f'//article[@id="ch-{int(stage)}" or @id="bonus-code-mode" and "{stage}"="24"]//figure[@data-stage="{stage}"]')
    assert figures,stage
    for f in figures:
        path=root/f.get('data-file')
        path.parent.mkdir(parents=True,exist_ok=True)
        path.write_text(f.xpath('.//code')[0].text_content()+'\n')
        print('write',path.relative_to(root))
        if path.suffix=='.csproj' and stage in ['03','05']:
            run('dotnet','sln','Inspector.slnx','add',str(path.relative_to(root)))
    run('dotnet','build','Inspector.slnx','-m:1')
    if stage=='03': run('python',str(base/'verification/first.py'),str(root/'evidence'))
    if stage in ['05','06']: run('bash',str(base/'verification/client.sh'),str(root/'peer'))
    run('dotnet','test','--solution','Inspector.slnx','--no-build','--minimum-expected-tests','1')
