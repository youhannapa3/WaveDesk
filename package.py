"""Assemble the portable directory and a complete source archive."""
from pathlib import Path
import importlib.metadata as meta
import sys, shutil, zipfile

base = Path('portable')
out = base/'Third-Party-Licenses'
out.mkdir(exist_ok=True, parents=True)
shutil.copy2('dist/WaveDesk.exe',base)
shutil.copy2('LICENSE',base)

def copy(source, target):
    target.parent.mkdir(parents=True,exist_ok=True)
    shutil.copy2(source,target)

inventory = []
for req in ('requirements.txt','build-requirements.txt'):
    for line in Path(req).read_text().splitlines():
        if '==' not in line: continue
        name,version = line.split('==')
        dist = meta.distribution(name)
        if dist.version != version:
            raise ValueError(line)
        inventory.append(line + (' (build)' if req.startswith('build') else ''))
        count = 0
        for file in dist.files or []:
            path = Path(str(file))
            if path.is_absolute() or '..' in path.parts: continue
            source = Path(dist.locate_file(file))
            parts = [p.lower() for p in path.parts]
            if any(t in path.name.lower() for t in ('license','licence','copying','notice','copyright')) or 'licenses' in parts:
                copy(source,out/name/path)
                count += 1
            if name == 'pystray' and path.suffix=='.py':
                copy(source,out/'pystray-source'/path)
        if not count: raise RuntimeError('Missing license for '+name)

root = Path(sys.base_prefix)
copy(root/'LICENSE.txt',out/'Python'/'LICENSE.txt')
for source in (root/'tcl').rglob('*'):
    if source.is_file() and any(w in source.name.lower() for w in ('license','licence','copying','notice')):
        copy(source,out/'Tcl-Tk'/source.relative_to(root/'tcl'))
if not (out/'Tcl-Tk').exists(): raise RuntimeError('Missing Tcl/Tk notices')
(out/'Dependencies.txt').write_text('Python '+sys.version.split()[0]+'\n'+'\n'.join(inventory),encoding='utf-8')
(out/'README.txt').write_text("""WaveDesk uses pystray 0.19.5 under GNU LGPL version 3.
See the pystray directory for COPYING and COPYING.LGPL.
The unmodified Python library source is in pystray-source.
To rebuild with your changes, unzip WaveDesk-source.zip into a new folder.
Follow README.md to install the build requirements. Before running PyInstaller,
copy the modified pystray folder into .venv/Lib/site-packages/pystray,
replacing the installed modules. Run the documented PyInstaller command.
The resulting program will be in dist. You may modify and reverse engineer
for debugging modifications to the library. Update notices for any changes
before redistributing. Build tools are listed separately in Dependencies.txt.
""",encoding='utf-8')
with zipfile.ZipFile(out/'WaveDesk-source.zip','w',zipfile.ZIP_DEFLATED) as z:
    for p in ('.github/workflows/build-wavedesk.yml','.gitignore','assets/WaveDesk.ico',
              'assets/banner.png','assets/styles.png','audio_engine.py','desktop.py',
              'WaveDesk.pyw','LICENSE','README.md','CHANGELOG.md','requirements.txt',
              'build-requirements.txt','package.py','version.txt','Install.bat','Uninstall.bat'):
        z.write(p)
shutil.make_archive('WaveDesk-Portable','zip',base)

