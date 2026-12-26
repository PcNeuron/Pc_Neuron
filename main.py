import os, sys, json, time, platform, subprocess, threading, datetime, urllib.request, urllib.error
import tkinter as tk
from tkinter import ttk, messagebox, filedialog
from ram_diagnostics import RamTool
from fps_estimator import FpsEstimator

APP = "PC_Neuron AI Technician"
BG, PANEL, ACCENT, FG, MUTED = "#080d16", "#101a2a", "#18d6b3", "#e7eef8", "#91a2b9"

STR = {
 "uz": {
  "subtitle":"Professional kompyuter diagnostikasi",
  "start":"AVTOMATIK DIAGNOSTIKANI BOSHLASH","save":"HISOBOTNI SAQLASH",
  "settings":"AI SOZLAMALARI","ready":"Tayyor. Tekshiruvni boshlashingiz mumkin.",
  "running":"Tekshiruv bajarilmoqda...","finished":"Diagnostika yakunlandi.",
  "offline":"OFFLINE DIAGNOSTIKA","online":"ONLINE AI TAHLIL",
  "chat":"AI ga savol yozing...","send":"YUBORISH","no_report":"Avval diagnostika bajaring.",
  "saved":"Hisobot saqlandi.","settings_title":"AI sozlamalari",
  "endpoint":"OpenAI-compatible API URL","key":"API kalit","model":"Model nomi",
  "save_settings":"Saqlash","no_key":"AI chat uchun API URL va kalitni sozlang.",
  "disclaimer":"Offline tekshiruvlar internet talab qilmaydi. AI chat uchun internet va o‘zingizning API kalitingiz kerak. Stress-test avtomatik ishga tushmaydi.",
  "summary":"XULOSA","details":"TEKSHIRUV NATIJALARI","chat_title":"AI TECHNICIAN",
  "ok":"YAXSHI","warn":"DIQQAT","unknown":"ANIQLANMADI",
 },
 "ru": {
  "subtitle":"Профессиональная диагностика компьютера",
  "start":"НАЧАТЬ АВТОДИАГНОСТИКУ","save":"СОХРАНИТЬ ОТЧЁТ",
  "settings":"НАСТРОЙКИ AI","ready":"Готово. Можно начать проверку.",
  "running":"Выполняется проверка...","finished":"Диагностика завершена.",
  "offline":"ОФЛАЙН ДИАГНОСТИКА","online":"ОНЛАЙН AI АНАЛИЗ",
  "chat":"Введите вопрос для AI...","send":"ОТПРАВИТЬ","no_report":"Сначала выполните диагностику.",
  "saved":"Отчёт сохранён.","settings_title":"Настройки AI",
  "endpoint":"URL API, совместимый с OpenAI","key":"API ключ","model":"Название модели",
  "save_settings":"Сохранить","no_key":"Для AI-чата укажите URL API и ключ.",
  "disclaimer":"Офлайн-проверки не требуют интернета. Для AI-чата нужны интернет и ваш API-ключ. Стресс-тесты автоматически не запускаются.",
  "summary":"ИТОГ","details":"РЕЗУЛЬТАТЫ ПРОВЕРКИ","chat_title":"AI TECHNICIAN",
  "ok":"НОРМА","warn":"ВНИМАНИЕ","unknown":"НЕ ОПРЕДЕЛЕНО",
 }
}

def ps(cmd, timeout=15):
    if os.name != "nt": return ""
    try:
        p = subprocess.run(["powershell","-NoProfile","-ExecutionPolicy","Bypass","-Command",cmd],
            capture_output=True,text=True,timeout=timeout,
            creationflags=getattr(subprocess,"CREATE_NO_WINDOW",0))
        return p.stdout.strip() if p.returncode == 0 else ""
    except Exception: return ""

def diag():
    r={"created":datetime.datetime.now().isoformat(timespec="seconds"),"host":platform.node(),
       "os":platform.platform(),"checks":[]}
    def add(name,status,detail): r["checks"].append({"name":name,"status":status,"detail":detail})
    add("OS", "OK", f"{platform.system()} {platform.release()} ({platform.machine()})")
    cpu=ps("(Get-CimInstance Win32_Processor | Select-Object -First 1 -ExpandProperty Name)")
    add("CPU","OK" if cpu else "UNKNOWN",cpu or "CPU ma’lumoti olinmadi")
    vals=ps("$m=Get-CimInstance Win32_ComputerSystem; [math]::Round($m.TotalPhysicalMemory/1GB,1)")
    try: add("RAM","OK",f"{float(vals):.1f} GB installed")
    except: add("RAM","UNKNOWN","RAM hajmi aniqlanmadi")
    memuse=ps("$o=Get-CimInstance Win32_OperatingSystem; $free=[math]::Round($o.FreePhysicalMemory/1MB,1); $total=[math]::Round($o.TotalVisibleMemorySize/1MB,1); \"Free: $free GB / Total: $total GB\"")
    if memuse: add("RAM usage","OK",memuse)
    ds=ps("Get-CimInstance Win32_DiskDrive | ForEach-Object { \"$($_.Model) | $([math]::Round($_.Size/1GB,1)) GB | Status: $($_.Status)\" }")
    if ds:
        for line in ds.splitlines(): add("DISK","OK" if "OK" in line.upper() else "WARN",line)
    else: add("DISK","UNKNOWN","Disk ma’lumoti olinmadi")
    vols=ps("Get-Volume | Where-Object DriveLetter | ForEach-Object { \"$($_.DriveLetter): $([math]::Round($_.SizeRemaining/1GB,1)) GB free / $([math]::Round($_.Size/1GB,1)) GB\" }")
    if vols: add("VOLUME SPACE","OK",vols.replace("\n","; "))
    gpus=ps("Get-CimInstance Win32_VideoController | ForEach-Object { \"$($_.Name) | Driver: $($_.DriverVersion)\" }")
    if gpus:
        for line in gpus.splitlines(): add("GPU","OK",line)
    else: add("GPU","UNKNOWN","GPU aniqlanmadi")
    battery=ps("Get-CimInstance Win32_Battery | ForEach-Object { \"Battery: $($_.Status), charge: $($_.EstimatedChargeRemaining)%\" }")
    if battery: add("BATTERY","OK",battery)
    net=ps("Test-NetConnection -ComputerName 1.1.1.1 -Port 443 -InformationLevel Quiet",10)
    add("INTERNET","OK" if net.lower()=="true" else "WARN","Internet mavjud" if net.lower()=="true" else "Internet yo‘q yoki tekshiruv bloklangan")
    # Read-only Windows event log sample
    errs=ps("Get-WinEvent -FilterHashtable @{LogName='System'; Level=1,2; StartTime=(Get-Date).AddDays(-1)} -MaxEvents 8 -ErrorAction SilentlyContinue | ForEach-Object { \"$($_.TimeCreated): $($_.ProviderName) - $($_.Id)\" }")
    add("SYSTEM EVENTS","WARN" if errs else "OK",errs or "Oxirgi 24 soatda System logida critical/error yozuv topilmadi")
    r["note"]="Bu natijalar dastlabki skrining. RAM xatosini tasdiqlash uchun alohida bootable MemTest, SSD SMART uchun ishlab chiqaruvchi/SMART vositasi, harorat uchun sensor drayveri kerak."
    return r

class App:
 def __init__(self,root):
    self.root=root; self.lang="uz"; self.report=None; self.cfg=self.load_cfg()
    root.title(APP); root.geometry("1050x760"); root.minsize(820,650); root.configure(bg=BG)
    self.style=ttk.Style(); self.style.theme_use("clam")
    self.style.configure("TProgressbar",troughcolor="#1b2940",background=ACCENT,bordercolor="#1b2940")
    header=tk.Frame(root,bg="#0d1727",height=100); header.pack(fill="x")
    tk.Label(header,text="PC_NEURON",font=("Segoe UI",23,"bold"),fg=ACCENT,bg="#0d1727").pack(anchor="w",padx=24,pady=(15,0))
    self.sub=tk.Label(header,text="",font=("Segoe UI",10),fg=MUTED,bg="#0d1727"); self.sub.pack(anchor="w",padx=27)
    top=tk.Frame(root,bg=BG); top.pack(fill="x",padx=22,pady=14)
    self.langbtn=tk.Button(top,text="O‘zbekcha / Русский",command=self.toggle,bg=PANEL,fg=FG,relief="flat",padx=12,pady=8); self.langbtn.pack(side="left")
    self.rambtn=tk.Button(top,text="RAM TESTI / ТЕСТ RAM",command=self.open_ram,bg="#1b3047",fg=FG,relief="flat",padx=12,pady=8); self.rambtn.pack(side="left",padx=8)
    self.fpsbtn=tk.Button(top,text="FPS / GRAFIKA PROGNOZI",command=self.open_fps,bg="#1b3047",fg=FG,relief="flat",padx=12,pady=8); self.fpsbtn.pack(side="left",padx=4)
    self.setbtn=tk.Button(top,text="",command=self.settings,bg=PANEL,fg=FG,relief="flat",padx=12,pady=8); self.setbtn.pack(side="right")
    self.startbtn=tk.Button(root,text="",command=self.start,bg=ACCENT,fg="#041019",font=("Segoe UI",12,"bold"),relief="flat",pady=14); self.startbtn.pack(fill="x",padx=22)
    self.progress=ttk.Progressbar(root,mode="indeterminate"); self.progress.pack(fill="x",padx=22,pady=10)
    self.status=tk.Label(root,text="",bg=BG,fg=MUTED); self.status.pack(anchor="w",padx=24)
    body=tk.Frame(root,bg=BG); body.pack(fill="both",expand=True,padx=22,pady=12)
    left=tk.Frame(body,bg=PANEL); left.pack(side="left",fill="both",expand=True,padx=(0,8))
    self.result=tk.Text(left,bg=PANEL,fg=FG,insertbackground=FG,font=("Consolas",10),relief="flat",wrap="word",padx=14,pady=14)
    self.result.pack(fill="both",expand=True)
    right=tk.Frame(body,bg=PANEL,width=330); right.pack(side="right",fill="y"); right.pack_propagate(False)
    tk.Label(right,text="AI TECHNICIAN",bg=PANEL,fg=ACCENT,font=("Segoe UI",12,"bold")).pack(anchor="w",padx=12,pady=12)
    self.chatlog=tk.Text(right,bg="#0b1320",fg=FG,font=("Segoe UI",9),relief="flat",wrap="word",height=20,padx=10,pady=10)
    self.chatlog.pack(fill="both",expand=True,padx=10)
    self.chatinput=tk.Entry(right,bg="#18263a",fg=FG,insertbackground=FG,relief="flat")
    self.chatinput.pack(fill="x",padx=10,pady=8,ipady=8)
    self.sendbtn=tk.Button(right,text="",command=self.ask_ai,bg="#1b3047",fg=FG,relief="flat",pady=8); self.sendbtn.pack(fill="x",padx=10,pady=(0,10))
    bottom=tk.Frame(root,bg=BG); bottom.pack(fill="x",padx=22,pady=(0,14))
    self.disc=tk.Label(bottom,text="",bg=BG,fg="#7e90a9",wraplength=780,justify="left"); self.disc.pack(side="left",fill="x",expand=True)
    self.savebtn=tk.Button(bottom,text="",command=self.save,bg=PANEL,fg=FG,relief="flat",padx=12,pady=8); self.savebtn.pack(side="right")
    self.refresh()
 def open_ram(self):
    w=tk.Toplevel(self.root)
    RamTool(w)
 def open_fps(self):
    FpsEstimator(self.root)
 def t(self,k): return STR[self.lang][k]
 def refresh(self):
    self.sub.config(text=self.t("subtitle")); self.startbtn.config(text=self.t("start"))
    self.setbtn.config(text=self.t("settings")); self.savebtn.config(text=self.t("save"))
    self.sendbtn.config(text=self.t("send")); self.disc.config(text=self.t("disclaimer"))
    if not self.report: self.status.config(text=self.t("ready"))
 def toggle(self):
    self.lang="ru" if self.lang=="uz" else "uz"; self.refresh()
    if self.report:self.show_report()
 def start(self):
    self.startbtn.config(state="disabled"); self.status.config(text=self.t("running")); self.progress.start(12)
    threading.Thread(target=self.worker,daemon=True).start()
 def worker(self):
    try: self.report=diag(); self.root.after(0,self.finish)
    except Exception as e: self.root.after(0,lambda: messagebox.showerror(APP,str(e)))
 def finish(self):
    self.progress.stop(); self.startbtn.config(state="normal"); self.status.config(text=self.t("finished")); self.show_report()
 def show_report(self):
    self.result.delete("1.0","end"); r=self.report
    self.result.insert("end",f"{APP}\n{r['created']}\nPC: {r['host']}\n{r['os']}\n\n")
    self.result.insert("end",self.t("details")+"\n"+"─"*62+"\n")
    for c in r["checks"]:
        st=self.t("ok") if c["status"]=="OK" else (self.t("warn") if c["status"]=="WARN" else self.t("unknown"))
        self.result.insert("end",f"[{st}] {c['name']}\n  {c['detail']}\n\n")
    self.result.insert("end",self.t("summary")+"\n"+r["note"]+"\n")
 def save(self):
    if not self.report: messagebox.showinfo(APP,self.t("no_report")); return
    p=filedialog.asksaveasfilename(defaultextension=".json",filetypes=[("JSON","*.json"),("Text","*.txt")])
    if p:
        with open(p,"w",encoding="utf-8") as f:json.dump(self.report,f,ensure_ascii=False,indent=2)
        messagebox.showinfo(APP,self.t("saved"))
 def load_cfg(self):
    p=os.path.join(os.path.dirname(os.path.abspath(__file__)),"ai_settings.json")
    try:
        with open(p,encoding="utf-8") as f:return json.load(f)
    except:return {"endpoint":"","api_key":"","model":"gpt-4o-mini"}
 def settings(self):
    w=tk.Toplevel(self.root); w.title(self.t("settings_title")); w.configure(bg=BG); w.geometry("520x300")
    entries={}
    for i,(key,label) in enumerate([("endpoint","endpoint"),("api_key","key"),("model","model")]):
        tk.Label(w,text=self.t(label),bg=BG,fg=FG).pack(anchor="w",padx=18,pady=(12,2))
        e=tk.Entry(w,bg=PANEL,fg=FG,insertbackground=FG,relief="flat",show="*" if key=="api_key" else "")
        e.pack(fill="x",padx=18,ipady=7); e.insert(0,self.cfg.get(key,"")); entries[key]=e
    def savecfg():
        self.cfg={k:e.get().strip() for k,e in entries.items()}
        with open(os.path.join(os.path.dirname(os.path.abspath(__file__)),"ai_settings.json"),"w",encoding="utf-8") as f:json.dump(self.cfg,f)
        w.destroy()
    tk.Button(w,text=self.t("save_settings"),command=savecfg,bg=ACCENT,fg="#041019",relief="flat",pady=9).pack(fill="x",padx=18,pady=18)
 def ask_ai(self):
    q=self.chatinput.get().strip()
    if not q:return
    self.chatinput.delete(0,"end"); self.chatlog.insert("end",f"\nSiz: {q}\n")
    if not self.cfg.get("endpoint") or not self.cfg.get("api_key"):
        self.chatlog.insert("end",self.t("no_key")+"\n"); return
    payload={"model":self.cfg.get("model","gpt-4o-mini"),"messages":[
      {"role":"system","content":"You are PC_Neuron AI Technician, a careful PC diagnostics assistant. Do not claim hardware faults without evidence. Explain safe diagnostic steps. Reply in Uzbek or Russian matching the user."},
      {"role":"user","content":q+"\n\nDiagnostic report:\n"+json.dumps(self.report,ensure_ascii=False) if self.report else q}]}
    def req():
      try:
        data=json.dumps(payload).encode()
        req=urllib.request.Request(self.cfg["endpoint"],data=data,headers={"Content-Type":"application/json","Authorization":"Bearer "+self.cfg["api_key"]},method="POST")
        with urllib.request.urlopen(req,timeout=45) as res: ans=json.loads(res.read().decode())
        answer=ans["choices"][0]["message"]["content"]
      except Exception as e: answer="AI ulanish xatosi / Ошибка AI: "+str(e)
      self.root.after(0,lambda:self.chatlog.insert("end","AI: "+answer+"\n"))
    threading.Thread(target=req,daemon=True).start()

if __name__=="__main__":
 if os.name!="nt":
    print("Windows 10/11 uchun mo‘ljallangan.")
 root=tk.Tk(); App(root); root.mainloop()
