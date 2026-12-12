import os, sys, json, threading, time, ctypes, traceback
from pathlib import Path
import tkinter as tk
from tkinter import colorchooser, ttk
import numpy as np
import pystray
from PIL import Image, ImageDraw, ImageTk
import queue
import re
import tempfile
from audio_engine import N, Capture
VERSION = '1.1.1'
STYLES = ('Waveform','Minimal bars','Floating dots','Symmetrical spectrum')
u = ctypes.windll.user32
try:
    u.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))
except AttributeError:
    u.SetProcessDPIAware()
kernel = ctypes.WinDLL('kernel32', use_last_error=True)
kernel.CreateMutexW.restype = ctypes.c_void_p
testing = '--self-test' in sys.argv
mutex = None if testing else kernel.CreateMutexW(None, False, 'Local\\WaveDesk-Desktop')
if mutex and ctypes.get_last_error() == 183:
    sys.exit(0)

test_dir = tempfile.TemporaryDirectory() if testing else None
HOME=Path(test_dir.name if testing else os.environ['LOCALAPPDATA'])/'WaveDesk'
HOME.mkdir(exist_ok=True)
FILE=HOME/'settings.json'; LOG=HOME/'error.log'
DEFAULT=dict(x=100,y=650,width=600,height=120,color='#ffffff',sensitivity=1.5,locked=True,visual='Waveform',fps=30,pause_fullscreen=True,hide_silence=True)
DEFAULT['snap'] = True

def log(message):
    try:
        LOG.write_text(message, encoding='utf-8')
    except OSError:
        pass

def load_settings():
    result = DEFAULT.copy()
    for path in ((FILE,) if testing else (FILE, HOME.parent/'WaveDeskPreview'/'settings.json')):
        try:
            values = json.loads(path.read_text(encoding='utf-8'))
            if isinstance(values, dict):
                break
        except (OSError, ValueError, RecursionError):
            pass
    else:
        return result
    for key, default in DEFAULT.items():
        value = values.get(key)
        if type(value) is type(default):
            result[key] = value
    for key, lo, hi in [('width',120,2400),('height',30,600),('x',-100000,100000),('y',-100000,100000),('sensitivity',.2,10)]:
        value = values.get(key)
        if type(value) in (int,float) and lo <= value <= hi:
            result[key] = value if key=='sensitivity' else int(value)
        else:
            result[key] = DEFAULT[key]
    if result['visual'] not in STYLES: result['visual'] = DEFAULT['visual']
    if result['fps'] not in (15,30,60): result['fps'] = DEFAULT['fps']
    if not re.fullmatch(r'#[0-9a-fA-F]{6}',result['color']) or result['color']=='#010203':
        result['color'] = DEFAULT['color']
    return result

cfg = load_settings()
pending_save = None
def flush():
    global pending_save
    pending_save = None
    tmp = FILE.with_suffix('.tmp')
    try:
        tmp.write_text(json.dumps(cfg,indent=2), encoding='utf-8')
        tmp.replace(FILE)
    except OSError:
        log(traceback.format_exc())

def save():
    global pending_save
    if pending_save is not None:
        root.after_cancel(pending_save)
    pending_save = root.after(250,flush)
root=tk.Tk(); root.title('WaveDesk'); root.overrideredirect(True); root.configure(bg='#010203'); root.wm_attributes('-transparentcolor','#010203'); root.geometry(f"{cfg['width']}x{cfg['height']}{cfg['x']:+d}{cfg['y']:+d}")
canvas=tk.Canvas(root,bg='#010203',highlightthickness=0); canvas.pack(fill='both',expand=True)
root.update_idletasks(); u=ctypes.windll.user32; u.GetParent.argtypes=[ctypes.c_void_p]; u.GetParent.restype=ctypes.c_void_p; hwnd=u.GetParent(root.winfo_id()) or root.winfo_id()
# Keep a desktop-level, non-activating tool window; avoid undocumented WorkerW reparenting.
u.GetWindowLongW.argtypes=[ctypes.c_void_p,ctypes.c_int]; u.SetWindowLongW.argtypes=[ctypes.c_void_p,ctypes.c_int,ctypes.c_long]; u.SetWindowPos.argtypes=[ctypes.c_void_p,ctypes.c_void_p,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_int,ctypes.c_uint]
# Use the monitor containing the widget (or the pointer while dragging).
from ctypes import wintypes
class MONITORINFO(ctypes.Structure):
    _fields_=[('cbSize',wintypes.DWORD),('rcMonitor',wintypes.RECT),('rcWork',wintypes.RECT),('dwFlags',wintypes.DWORD)]
u.MonitorFromPoint.argtypes=[wintypes.POINT,wintypes.DWORD]; u.MonitorFromPoint.restype=ctypes.c_void_p
u.GetMonitorInfoW.argtypes=[ctypes.c_void_p,ctypes.POINTER(MONITORINFO)]
def monitor(x,y):
    info=MONITORINFO(); info.cbSize=ctypes.sizeof(info)
    if u.GetMonitorInfoW(u.MonitorFromPoint(wintypes.POINT(int(x),int(y)),2),ctypes.byref(info)):
        r=info.rcMonitor; return r.left,r.top,r.right,r.bottom
    return 0,0,root.winfo_screenwidth(),root.winfo_screenheight()
def place(x,y,w,h):
    cfg.update(x=int(x),y=int(y),width=int(w),height=int(h))
    root.geometry(f'{w}x{h}')
    u.SetWindowPos(hwnd,None,int(x),int(y),int(w),int(h),0x0014)
def center(axis):
    x,y,w,h=root.winfo_x(),root.winfo_y(),root.winfo_width(),root.winfo_height()
    l,t,r,b=monitor(x+w//2,y+h//2)
    if axis in ('x','both'): x=(l+r-w)//2
    if axis in ('y','both'): y=(t+b-h)//2
    place(x,y,w,h); save()
def snap_toggle():
    cfg['snap']=not cfg.get('snap',True); save()
def style():
    s=u.GetWindowLongW(hwnd,-20); s=(s|0x80)&~0x40000; s=(s|0x08000000) if cfg['locked'] else (s&~0x08000000)
    s=s&~0x20 # Keep visible bars right-clickable even when locked
    u.SetWindowLongW(hwnd,-20,s); u.SetWindowPos(hwnd,1,0,0,0,0,0x0013)
style()
x,y,w,h = (cfg[k] for k in ('x','y','width','height'))
left,top,right,bottom_edge = monitor(x+w//2,y+h//2)
if x+w < left+30 or x > right-30 or y+h < top+20 or y > bottom_edge-20:
    x,y = (left+right-w)//2,(top+bottom_edge-h)//2
place(x,y,w,h)
levels=np.zeros(N)
stop=threading.Event()
actions=queue.Queue()
drag=None
active=threading.Event()
audio=Capture(log)
T=np.linspace(0,1,240); GRID=np.linspace(0,1,N)
CARRIER=np.sin(T*2*np.pi*12)*np.sin(np.pi*T)**0.45
KERNEL=np.ones(9)/9

def toggle():
    cfg['locked']=not cfg['locked']; style(); save()
    canvas.configure(bg='#010203' if cfg['locked'] else '#20202a')
    root.attributes('-topmost',not cfg['locked'])
    if cfg['locked']: u.SetWindowPos(hwnd,1,0,0,0,0,0x0013)

def color():
    c=colorchooser.askcolor(cfg['color'],parent=root)[1]
    if c and c!='#010203': cfg['color']=c; save()
def startup_path(): return Path(os.environ['APPDATA'])/'Microsoft/Windows/Start Menu/Programs/Startup/WaveDesk.lnk'
def startup_enabled():
    p=startup_path()
    return p.exists() or p.with_suffix('.cmd').exists()

def startup():
    import subprocess
    from tkinter import messagebox
    p=startup_path()
    try:
        if startup_enabled():
            p.unlink(missing_ok=True)
            p.with_suffix('.cmd').unlink(missing_ok=True)
        else:
            args = '' if getattr(sys,'frozen',False) else '"'+str(Path(__file__).with_name('WaveDesk.pyw').resolve())+'"'
            env = dict(os.environ, WD_LINK=str(p), WD_TARGET=sys.executable, WD_ARGS=args)
            script = "$ErrorActionPreference='Stop'; $s=(New-Object -ComObject WScript.Shell).CreateShortcut($env:WD_LINK); $s.TargetPath=$env:WD_TARGET; $s.Arguments=[string]$env:WD_ARGS; $s.Save()"
            subprocess.run([str(Path(os.environ['SystemRoot'])/'System32/WindowsPowerShell/v1.0/powershell.exe'),'-NoProfile','-NonInteractive','-Command',script],env=env,creationflags=subprocess.CREATE_NO_WINDOW,check=True,timeout=10)
    except (OSError,subprocess.SubprocessError):
        log(traceback.format_exc())
        messagebox.showerror('WaveDesk','Could not change startup. Check your Startup folder.')

def quit_app():
    stop.set()
    flush()
    try:
        audio.close()
    finally:
        tray.stop()
        root.destroy()
def enqueue(fn): return lambda icon,item: actions.put(fn)
def choose_style(value):
    cfg['visual']=value; save()
# Shared monochrome waveform identity (tray and title bar).
img=Image.new('RGBA',(256,256),(0,0,0,0)); pen=ImageDraw.Draw(img)
pen.rounded_rectangle((8,8,248,248),radius=60,fill='#20242d',outline='#555e70',width=6)
pen.line([(x*4,y*4) for x,y in [(8,32),(15,32),(22,19),(29,44),(36,13),(44,38),(51,32),(56,32)]],fill='white',width=18,joint='curve')
img=img.resize((64,64),Image.Resampling.LANCZOS)
app_icon=ImageTk.PhotoImage(img,master=root); root.iconphoto(True,app_icon)
settings_win=None
def settings():
    global settings_win
    if settings_win is not None and settings_win.winfo_exists():
        settings_win.lift(); settings_win.focus_force(); return
    win=settings_win=tk.Toplevel(root); win.title('WaveDesk'); win.iconphoto(False,app_icon); win.geometry(f'650x{min(740,root.winfo_screenheight()-80)}'); win.minsize(580,480); win.configure(bg='#15171d'); win.attributes('-topmost',True)
    try:
        wh=u.GetParent(win.winfo_id()) or win.winfo_id(); dwm=ctypes.windll.dwmapi
        for attr,value in ((20,1),(33,2),(35,0x001d1715),(36,0x00f5f5f5)):
            v=ctypes.c_int(value); dwm.DwmSetWindowAttribute(ctypes.c_void_p(wh),attr,ctypes.byref(v),4)
    except Exception: pass
    bg='#15171d'; panel='#15171d'; fg='#f1f3f7'; muted='#a4adbc'; accent='#a9b9f0'
    theme=ttk.Style(win); theme.theme_use('clam')
    theme.configure('Glass.Horizontal.TScale',background=panel,troughcolor='#343a47',bordercolor=panel,lightcolor=accent,darkcolor=accent,sliderlength=18)
    theme.configure('Glass.TCombobox',fieldbackground='#292e39',background='#292e39',foreground=fg,arrowcolor=fg,bordercolor='#343a47',padding=7)
    theme.map('Glass.TCombobox',fieldbackground=[('readonly','#292e39')],foreground=[('readonly',fg)])
    win.option_add('*TCombobox*Listbox.background','#292e39'); win.option_add('*TCombobox*Listbox.foreground',fg); win.option_add('*TCombobox*Listbox.selectBackground','#40527e'); win.option_add('*TCombobox*Listbox.selectForeground','#ffffff')
    def label(parent,text,size=10,color=fg,bold=False,back=panel):
        return tk.Label(parent,text=text,bg=back,fg=color,font=('Segoe UI',size,'bold' if bold else 'normal'))
    def pill(c,x,y,w,h,fill,outline=''):
        # Supersampled raster shapes avoid Tk canvas oval/rectangle seams.
        w,h=max(1,round(w)),max(1,round(h)); scale=4
        im=Image.new('RGBA',(w*scale,h*scale),(0,0,0,0)); d=ImageDraw.Draw(im)
        d.rounded_rectangle((0,0,w*scale-1,h*scale-1),radius=h*scale//2,fill=fill,outline=outline or None,width=scale)
        photo=ImageTk.PhotoImage(im.resize((w,h),Image.Resampling.LANCZOS),master=win)
        if not hasattr(c,'images'): c.images=[]
        c.images.append(photo); c.create_image(round(x),round(y),anchor='nw',image=photo)
    def button(parent,text,fn,selected=False):
        c=tk.Canvas(parent,width=max(92,len(text)*8+24),height=42,bg=parent.cget('bg'),highlightthickness=0,cursor='hand2',takefocus=True)
        state={'hover':False,'pressed':False}
        def paint(e=None):
            w=c.winfo_width(); c.delete('all'); c.images=[]
            if w<40: return
            hover=state['hover']; pressed=state['pressed']
            fill=('#7186bd' if pressed else '#536899' if hover else '#40527e') if selected else ('#424b60' if pressed else '#353d4d' if hover else '#252a34')
            pill(c,2,2,w-4,38,fill,'#8799ca' if hover and selected else '#4a5468' if hover else '#414958' if selected else '#343b49')
            c.create_text(w/2,21,text=text,fill=fg,font=('Segoe UI',10,'bold' if selected else 'normal'))
        def change(k,v):
            state[k]=v; paint()
        def release(e):
            was=state['pressed']; change('pressed',False)
            if was and 0<=e.x<c.winfo_width() and 0<=e.y<c.winfo_height(): fn()
        c.bind('<Configure>',paint); c.bind('<Enter>',lambda e:change('hover',True)); c.bind('<Leave>',lambda e:change('hover',False)); c.bind('<ButtonPress-1>',lambda e:change('pressed',True)); c.bind('<ButtonRelease-1>',release); c.bind('<Return>',lambda e:fn()); c.bind('<space>',lambda e:fn()); return c
    head=tk.Frame(win,bg=bg); head.pack(fill='x',padx=30,pady=(18,8))
    logo=tk.Canvas(head,width=46,height=46,bg=bg,highlightthickness=0); logo.pack(side='left',padx=(0,12)); logo.create_line(3,23,10,23,16,13,23,34,30,9,37,28,43,23,fill=fg,width=3,joinstyle='round',capstyle='round')
    titles=tk.Frame(head,bg=bg); titles.pack(side='left'); label(titles,'WaveDesk',24,fg,True,bg).pack(anchor='w'); label(titles,'Sound meets desktop',10,muted,False,bg).pack(anchor='w')
    nav=tk.Canvas(win,bg=bg,height=102,highlightthickness=0); nav.pack(fill='x',padx=28,pady=(0,5))
    viewport=tk.Canvas(win,bg=panel,highlightthickness=0,height=1)
    scroll=ttk.Scrollbar(win,orient='vertical',command=viewport.yview)
    viewport.configure(yscrollcommand=scroll.set)
    body=tk.Frame(viewport,bg=panel)
    item=viewport.create_window(0,0,window=body,anchor='nw')
    body.bind('<Configure>',lambda e:viewport.configure(scrollregion=viewport.bbox('all')))
    viewport.bind('<Configure>',lambda e:viewport.itemconfigure(item,width=e.width))
    win.bind('<MouseWheel>',lambda e:viewport.yview_scroll(-int(e.delta/120),'units'))
    pages=('Appearance','Performance','Desktop')
    current=['Appearance']; nav_hover=[-1]
    def draw_nav(e=None):
        nav.delete('all'); nav.images=[]; w=nav.winfo_width()
        if w<100: return
        pill(nav,4,8,w-8,80,'#101218'); pill(nav,4,4,w-8,80,'#343b49','#4b5364'); pill(nav,12,12,w-24,64,'#20242d')
        seg=(w-32)/3
        for i,name in enumerate(pages):
            x=16+i*seg; cx=x+seg/2; on=current[0]==name; col='white' if on else '#c0c8d6'
            if on or nav_hover[0]==i: pill(nav,x+3,16,seg-6,56,'#40527e' if on else '#30394a','#6578a5' if on else '#414c60')
            if i==0: nav.create_line(cx-13,37,cx-8,37,cx-4,29,cx+2,45,cx+7,32,cx+13,37,fill=col,width=2,joinstyle='round',capstyle='round')
            elif i==1:
                nav.create_arc(cx-12,27,cx+12,49,start=0,extent=180,style='arc',outline=col,width=2); nav.create_line(cx,38,cx+7,31,fill=col,width=2)
            else:
                nav.create_rectangle(cx-12,27,cx+12,42,outline=col,width=2); nav.create_line(cx,42,cx,47,cx-7,47,cx+7,47,fill=col,width=2)
            nav.create_text(cx,57,text=name,fill=col,font=('Segoe UI',10))
    nav.bind('<Configure>',draw_nav)
    def nav_click(e):
        if 12<=e.y<=78:
            i=min(2,max(0,int((e.x-16)/max(1,(nav.winfo_width()-32)/3)))); show(pages[i])
    def nav_motion(e):
        i=min(2,max(0,int((e.x-16)/max(1,(nav.winfo_width()-32)/3)))) if 12<=e.y<=78 else -1
        if i!=nav_hover[0]: nav_hover[0]=i; draw_nav()
    nav.bind('<Motion>',nav_motion); nav.bind('<Leave>',lambda e:(nav_hover.__setitem__(0,-1),draw_nav()))
    nav.bind('<Button-1>',nav_click); nav.configure(cursor='hand2')
    def setval(k,v): cfg[k]=v; save()
    def show(page):
        for child in body.winfo_children(): child.destroy()
        viewport.yview_moveto(0); current[0]=page; draw_nav()
        p=tk.Frame(body,bg=panel); p.pack(fill='both',expand=True,padx=18,pady=14)
        def check(k,title,desc,fn=None):
            row=tk.Frame(p,bg=panel); row.pack(fill='x',pady=8); left=tk.Frame(row,bg=panel); left.pack(side='left'); label(left,title,11,fg,True).pack(anchor='w'); label(left,desc,9,muted).pack(anchor='w')
            def click():
                if fn: fn()
                else: setval(k,not cfg.get(k,True))
                show(page)
            on=startup_enabled() if k=='startup' else cfg.get(k,True)
            button(row,'On' if on else 'Off',click,on).pack(side='right',ipadx=12)
        if page=='Appearance':
            preview=tk.Canvas(p,height=82,bg='#0e1117',highlightthickness=0); preview.pack(fill='x',pady=(0,10))
            def draw(e=None):
                import math
                if not preview.winfo_exists(): return
                preview.delete('all'); w=preview.winfo_width(); h=82; col=cfg['color']; col='#ffffff' if col.lower() in ('#000000','#010203') else col; vals=[abs(math.sin(i*.41)*math.cos(i*.13)) for i in range(48)]
                if cfg['visual']=='Waveform':
                    pts=[v for i in range(160) for v in (8+i*(w-16)/159,41+math.sin(i*.45)*math.sin(i*.065)*29)]; preview.create_line(*pts,fill=col,width=2,smooth=True)
                else:
                    for i,v in enumerate(vals):
                        x=8+(i+.5)*(w-16)/48; length=4+v*56
                        if cfg['visual']=='Floating dots':
                            for j in range(int(length/7)): preview.create_oval(x-1.5,73-j*7-1.5,x+1.5,73-j*7+1.5,fill=col,outline='')
                        else: preview.create_line(x,41-length/2 if cfg['visual']=='Symmetrical spectrum' else 73-length,x,41+length/2 if cfg['visual']=='Symmetrical spectrum' else 73,fill=col,width=3,capstyle='round')
            preview.bind('<Configure>',draw)
            label(p,'Visualization style',11,fg,True).pack(anchor='w'); v=tk.StringVar(win,value=cfg['visual']); cb=ttk.Combobox(p,textvariable=v,values=STYLES,state='readonly',style='Glass.TCombobox'); cb.pack(fill='x',pady=(4,7)); cb.bind('<<ComboboxSelected>>',lambda e:(choose_style(v.get()),draw()))
            row=tk.Frame(p,bg=panel); row.pack(fill='x'); label(row,'Accent color',11,fg,True).pack(side='left')
            def pick(c=None):
                if c: setval('color',c)
                else: color()
                draw()
            for c in ('#ffffff','#b18aff','#60e8ff','#ff7777','#78e9ac'):
                sw=tk.Canvas(row,width=25,height=28,bg=panel,highlightthickness=0,cursor='hand2'); sw.create_oval(4,4,23,23,fill=c,outline=''); sw.pack(side='left',padx=4); sw.bind('<Button-1>',lambda e,c=c:pick(c))
            button(row,'Custom',pick).pack(side='right',ipadx=10)
            for k,title,lo,hi in [('width','Width',120,2400),('height','Height',30,600),('sensitivity','Sensitivity',.2,10)]:
                row=tk.Frame(p,bg=panel); row.pack(fill='x',pady=(8,0)); label(row,title).pack(side='left'); val=label(row,str(cfg[k]),10,muted); val.pack(side='right')
                def change(x,k=k,val=val):
                    n=round(float(x),1) if k=='sensitivity' else int(float(x)); setval(k,n); val.config(text=str(n));
                    if k in ('width','height'): place(cfg['x'],cfg['y'],cfg['width'],cfg['height'])
                scale=ttk.Scale(p,from_=lo,to=hi,style='Glass.Horizontal.TScale'); scale.set(cfg[k]); scale.configure(command=change); scale.pack(fill='x')
        elif page=='Performance':
            label(p,'Frame rate',13,fg,True).pack(anchor='w'); label(p,'Choose the balance between motion and CPU usage.',10,muted).pack(anchor='w',pady=(0,10)); row=tk.Frame(p,bg=panel); row.pack(fill='x')
            for fps in (15,30,60): button(row,str(fps)+' FPS',lambda f=fps:(setval('fps',f),show(page)),cfg['fps']==fps).pack(side='left',fill='x',expand=True,padx=3)
            check('pause_fullscreen','Fullscreen suspension','Pause capture and rendering in fullscreen or maximized apps.'); check('hide_silence','Hide during silence','Avoid unnecessary drawing when audio is quiet.')
        else:
            label(p,'Position & alignment',13,fg,True).pack(anchor='w',pady=(0,8))
            for title,fn in [('Move / Resize' if cfg['locked'] else 'Lock position and size',toggle),('Center horizontally',lambda:center('x')),('Center vertically',lambda:center('y')),('Center on monitor',lambda:center('both'))]: button(p,title,lambda fn=fn:(fn(),show(page))).pack(fill='x',pady=3)
            check('snap','Smart snapping','Align to the center of your monitor.'); check('startup','Start with Windows','Launch WaveDesk automatically at sign-in.',startup)
    foot=tk.Frame(win,bg=bg); foot.pack(fill='x',padx=24,pady=(0,16)); label(foot,f'v{VERSION}  /  Settings saved automatically',9,muted,False,bg).pack(side='left'); button(foot,'Done',win.destroy,True).pack(side='right',ipadx=22)
    scroll.pack(side='right',fill='y')
    viewport.pack(fill='both',expand=True,padx=24,pady=(0,8))
    show('Appearance')
tray=pystray.Icon('WaveDesk',img,'WaveDesk',menu=pystray.Menu(pystray.MenuItem('Open settings',enqueue(settings),default=True),pystray.MenuItem('Visualization style',pystray.Menu(*(pystray.MenuItem(v,enqueue(lambda v=v:choose_style(v)),checked=(lambda value: lambda item:cfg['visual']==value)(v),radio=True) for v in STYLES))),pystray.MenuItem('Move / Resize',enqueue(toggle)),pystray.MenuItem('Center horizontally',enqueue(lambda:center('x'))),pystray.MenuItem('Start with Windows',enqueue(startup),checked=lambda item:startup_enabled()),pystray.Menu.SEPARATOR,pystray.MenuItem('Exit',enqueue(quit_app))))
def run_tray():
    try:
        tray.run()
    except Exception:
        log(traceback.format_exc())
    if not stop.is_set():
        actions.put(recovery_menu)

def recovery_menu():
    win=tk.Toplevel(root)
    win.title('WaveDesk')
    win.protocol('WM_DELETE_WINDOW',quit_app)
    ttk.Label(win,text='WaveDesk controls',padding=10).pack()
    ttk.Button(win,text='Settings',command=settings).pack(fill='x',padx=12)
    ttk.Button(win,text='Exit',command=quit_app).pack(fill='x',padx=12,pady=10)

if not testing:
    threading.Thread(target=run_tray,daemon=True).start()
def edge(e):
    w,h=canvas.winfo_width(),canvas.winfo_height()
    return ('w' if e.x<10 else 'e' if e.x>w-10 else '')+('n' if e.y<10 else 's' if e.y>h-10 else '')
def hover(e):
    k=edge(e) if not cfg['locked'] else ''
    canvas.configure(cursor={'w':'size_we','e':'size_we','n':'size_ns','s':'size_ns','wn':'size_nw_se','es':'size_nw_se','ws':'size_ne_sw','en':'size_ne_sw'}.get(k,'fleur' if not cfg['locked'] else 'arrow'))
def down(e):
    global drag
    if not cfg['locked']: drag=(edge(e),e.x_root,e.y_root,root.winfo_x(),root.winfo_y(),root.winfo_width(),root.winfo_height())
def move(e):
    if not drag or cfg['locked']: return
    k,sx,sy,x,y,w,h=drag; dx=e.x_root-sx; dy=e.y_root-sy
    if not k: x+=dx; y+=dy
    if 'e' in k: w=max(120,min(2400,w+dx))
    if 's' in k: h=max(30,min(600,h+dy))
    if 'w' in k: nw=max(120,min(2400,w-dx)); x+=w-nw; w=nw
    if 'n' in k: nh=max(30,min(600,h-dy)); y+=h-nh; h=nh
    if not k and cfg.get('snap',True):
        l,t,r,b=monitor(e.x_root,e.y_root)
        cx,cy=(l+r-w)//2,(t+b-h)//2
        if abs(x-cx)<=24: x=cx
        if abs(y-cy)<=24: y=cy
    place(x,y,w,h)
def up(e):
    global drag
    drag=None; save()
menu=tk.Menu(root,tearoff=0)
def popup(e):
    menu.delete(0,'end'); menu.add_command(label='Open settings',command=settings); menu.add_command(label='Move / Resize' if cfg['locked'] else 'Lock position and size',command=toggle); menu.add_command(label='Center horizontally',command=lambda:center('x')); menu.add_command(label='Center vertically',command=lambda:center('y')); menu.add_command(label='Center on monitor',command=lambda:center('both')); menu.add_command(label=('Disable' if cfg.get('snap',True) else 'Enable')+' center snapping',command=snap_toggle); menu.add_command(label='Change color',command=color); menu.add_command(label='Start with Windows',command=startup); menu.add_command(label='Exit',command=quit_app); menu.tk_popup(e.x_root,e.y_root)
canvas.bind('<Motion>',hover); canvas.bind('<Button-1>',down); canvas.bind('<B1-Motion>',move); canvas.bind('<ButtonRelease-1>',up); canvas.bind('<Button-3>',popup)
canvas.configure(bg='#010203' if cfg['locked'] else '#20202a')
root.attributes('-topmost',not cfg['locked'])
# Suspend for fullscreen or maximized foreground apps on any monitor.
u.GetForegroundWindow.restype=ctypes.c_void_p
u.GetWindowRect.argtypes=[ctypes.c_void_p,ctypes.POINTER(wintypes.RECT)]
u.GetClassNameW.argtypes=[ctypes.c_void_p,wintypes.LPWSTR,ctypes.c_int]
u.MonitorFromWindow.argtypes=[ctypes.c_void_p,wintypes.DWORD]
u.MonitorFromWindow.restype=ctypes.c_void_p
u.IsZoomed.argtypes=[ctypes.c_void_p]
u.IsIconic.argtypes=[ctypes.c_void_p]
def visibility():
    fg=u.GetForegroundWindow(); r=wintypes.RECT(); name=ctypes.create_unicode_buffer(256)
    paused=False
    if fg and fg!=hwnd and not u.IsIconic(fg):
        u.GetClassNameW(fg,name,256)
        if name.value not in ('Progman','WorkerW','Shell_TrayWnd','Shell_SecondaryTrayWnd'):
            info=MONITORINFO(); info.cbSize=ctypes.sizeof(info)
            if u.GetWindowRect(fg,ctypes.byref(r)) and u.GetMonitorInfoW(u.MonitorFromWindow(fg,2),ctypes.byref(info)):
                m=info.rcMonitor
                fullscreen=r.left<=m.left+3 and r.top<=m.top+3 and r.right>=m.right-3 and r.bottom>=m.bottom-3
                paused=bool(fullscreen or u.IsZoomed(fg))
    if paused and cfg['pause_fullscreen'] and cfg['locked']: active.clear()
    else: active.set()
    root.after(250,visibility)
root.after(0,visibility)
was_blank=False
last_tick=time.monotonic()
dot_pool=[]
grid48=np.linspace(0,1,48)

def blank():
    global was_blank
    if not was_blank:
        canvas.delete('all')
        dot_pool.clear()
    was_blank=True
    levels.fill(0)

def tick():
    delay=100
    start=time.monotonic()
    try:
        while not actions.empty():
            try:
                actions.get_nowait()()
            except Exception:
                log(traceback.format_exc())
            if stop.is_set(): return
        delay=render(start)
    except Exception:
        log(traceback.format_exc())
    finally:
        if not stop.is_set():
            root.after(max(1,round(delay-(time.monotonic()-start)*1000)),tick)

def render(now):
    global levels,was_blank,last_tick
    running=active.is_set()
    audio.poll(running)
    if not running:
        blank()
        return 200
    if cfg['locked'] and cfg['hide_silence'] and now-audio.last_sound>=3:
        blank()
        return 80
    dt=min(.12,max(.001,now-last_tick))
    last_tick=now
    latest=np.clip((audio.values*cfg['sensitivity']*8)**0.55,0,1)
    decay=np.where(latest>levels,.35**(dt*30),.84**(dt*30))
    levels=latest+(levels-latest)*decay
    was_blank=False
    w,h=canvas.winfo_width(),canvas.winfo_height()
    if cfg['visual']=='Floating dots':
        canvas.delete('overlay')
        canvas.delete('shape')
        draw_dots(w,h)
    else:
        canvas.delete('all')
        dot_pool.clear()
    if cfg['visual']=='Waveform':
        envelope=np.interp(T,GRID,levels)
        envelope=np.convolve(np.pad(envelope,(4,4),mode='edge'),KERNEL,mode='valid')
        wave=CARRIER*envelope
        coords=np.column_stack((4+T*max(1,w-8),h/2+wave*max(1,h-12)*0.48)).ravel().tolist()
        canvas.create_line(*coords,tags="shape",fill=cfg['color'],width=2,smooth=True,splinesteps=4,capstyle='round',joinstyle='round')
    elif cfg['visual']!='Floating dots':
        thick=max(1,min(5,w/150))
        for i,v in enumerate(np.interp(grid48,GRID,levels)):
            x=4+(i+.5)*max(1,w-8)/48
            length=max(2,float(v)*(h-12))
            y=h/2 if cfg['visual']=='Symmetrical spectrum' else h-5
            canvas.create_line(x,y-length/2 if cfg['visual']=='Symmetrical spectrum' else y-length,x,y+length/2 if cfg['visual']=='Symmetrical spectrum' else y,fill=cfg['color'],width=thick,capstyle='round',tags='shape')
    if not cfg['locked']:
        canvas.create_rectangle(1,1,w-2,h-2,tags='overlay',outline=cfg['color']); canvas.create_text(w/2,10,text='Drag center to move • Drag edges to resize',tags='overlay',fill=cfg['color'])
        x0,y0=root.winfo_x(),root.winfo_y()
        l,t,r,b=monitor(x0+w//2,y0+h//2)
        ax=abs(x0-(l+r-w)//2)<=1; ay=abs(y0-(t+b-h)//2)<=1
        if ax: canvas.create_line(w/2,22,w/2,h-16,tags='overlay',fill='#54e6b0',dash=(4,4))
        if ay: canvas.create_line(2,h/2,w-2,h/2,tags='overlay',fill='#54e6b0',dash=(4,4))
        if ax or ay: canvas.create_text(w/2,h-9,text='CENTERED '+('X + Y' if ax and ay else 'HORIZONTALLY' if ax else 'VERTICALLY'),tags='overlay',fill='#54e6b0',font=('Segoe UI',8,'bold'))
        for x in (1,w-9):
            for y in (1,h-9): canvas.create_rectangle(x,y,x+8,y+8,tags='overlay',fill=cfg['color'],outline='')
    return 1000/cfg['fps']

def draw_dots(w,h):
    # Static dot coordinates. Change only the visible portion of each column.
    key=(w,h,cfg['color'])
    if not dot_pool or dot_pool[0]!=key:
        canvas.delete('dot')
        dot_pool[:]=[key]+[[] for _ in range(48)]
    for i,v in enumerate(np.interp(grid48,GRID,levels)):
        column=dot_pool[i+1]
        count=int(max(2,float(v)*(h-12))/7)+1
        x=4+(i+.5)*max(1,w-8)/48
        while len(column)>count:
            canvas.delete(column.pop())
        while len(column)<count:
            y=h-5-7*len(column)
            column.append(canvas.create_oval(x-1.5,y-1.5,x+1.5,y+1.5,fill=cfg['color'],outline='',tags='dot'))
# Reapply bottom placement periodically, without activating or moving the widget.
def bottom():
    if cfg['locked']: u.SetWindowPos(hwnd,1,0,0,0,0,0x0013)
    root.after(1500,bottom)
def hotkeys():
    global previous
    now=all(u.GetAsyncKeyState(code)&0x8000 for code in (0x11,0x12,0x56))
    if now and not previous: toggle()
    previous=now
    root.after(75,hotkeys)
previous=False
root.report_callback_exception=lambda *exc:log(''.join(traceback.format_exception(*exc)))
if testing:
    root.withdraw()
    result = 1
    def smoke():
        global result, audio
        try:
            from audio_engine import spectrum, SIZE, RATE
            signal = np.sin(np.arange(SIZE)*2*np.pi*440/RATE)
            assert spectrum(np.zeros(SIZE)).max()==0
            values=spectrum(np.column_stack((signal,-signal)))
            assert values.max()>.1
            if '--check-audio' in sys.argv:
                end=time.monotonic()+12
                while time.monotonic()<end:
                    audio.poll(True)
                    if audio.last_frame>0 and not LOG.exists(): break
                    time.sleep(.05)
                assert audio.last_frame>0 and not LOG.exists()
                audio.close()
            audio.poll=lambda enabled: None
            active.set()
            audio.values=values
            audio.last_sound=time.monotonic()
            cfg['locked']=False
            for style_name in STYLES:
                cfg['visual']=style_name
                render(time.monotonic())
                assert canvas.find_all()
            cfg['locked']=True
            audio.last_sound=time.monotonic()-4
            render(time.monotonic())
            assert not canvas.find_all()
            settings()
            settings_win.withdraw()
            root.update_idletasks()
            settings_win.destroy()
            FILE.write_text('{"x":"bad","color":"bad","fps":0,"width":-1}')
            assert load_settings()==DEFAULT
            assert not LOG.exists()
            result=0
        except Exception:
            if sys.stderr: traceback.print_exc()
        finally:
            quit_app()
    root.after(300,smoke)
else:
    root.after(75,hotkeys)
    root.after(100,tick)
    root.after(1500,bottom)
root.mainloop()
if testing:
    test_dir.cleanup()
    sys.exit(result)

