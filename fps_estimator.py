import tkinter as tk
from tkinter import ttk, messagebox

BG, PANEL, ACCENT, FG, MUTED = '#080d16', '#101a2a', '#18d6b3', '#e7eef8', '#91a2b9'

# Rough GPU tiers for an initial estimate, not benchmark measurements.
GPU_TIERS = [
 (12, ['RTX 5090']), (11, ['RTX 5080','RTX 4090']), (10, ['RTX 5070 TI','RTX 4080','RX 7900 XTX']),
 (9, ['RTX 5070','RTX 4070 TI','RX 9070 XT','RX 7900 XT']),
 (8, ['RTX 4070','RTX 5060 TI','RX 9070','RX 7800 XT']),
 (7, ['RTX 4060 TI','RTX 5060','RX 7700 XT','RX 6800']),
 (6, ['RTX 4060','RTX 3060 TI','RX 7600 XT','RX 6750 XT']),
 (5, ['RTX 3060','RTX 2070 SUPER','RX 7600','RX 6700 XT']),
 (4, ['RTX 2060 SUPER','RTX 2060','GTX 1660 SUPER','RX 6600']),
 (3, ['GTX 1660','GTX 1650 SUPER','RX 6500 XT','RX 580']),
 (2, ['GTX 1650','GTX 1060','RX 570']),
 (1, ['UHD 770','UHD 730','VEGA 7','VEGA 8'])]

GAMES = {
 'CS2': (1.9, 1.00), 'Valorant': (2.7, 0.95), 'GTA V': (1.8, 0.85),
 'GTA V RP / FiveM': (1.15, 0.78), 'PUBG': (1.25, 0.95), 'Fortnite': (1.5, 0.90),
 'Cyberpunk 2077': (0.62, 1.05), 'Red Dead Redemption 2': (0.72, 1.00),
 'Warzone': (0.72, 0.78), 'Dota 2': (2.2, 0.90), 'Minecraft (shadersiz)': (2.4, 0.70)
}

class FpsEstimator:
 def __init__(self, parent):
  self.w=tk.Toplevel(parent); self.w.title('PC_Neuron — FPS prognozi'); self.w.geometry('680x700'); self.w.configure(bg=BG)
  tk.Label(self.w,text='FPS & GRAFIKA PROGNOZI',font=('Segoe UI',17,'bold'),fg=ACCENT,bg=BG).pack(anchor='w',padx=20,pady=(18,4))
  tk.Label(self.w,text='Komponentalarni kiriting — natija taxminiy hisoblanadi, real benchmark emas.',fg=MUTED,bg=BG,wraplength=620).pack(anchor='w',padx=20,pady=(0,12))
  form=tk.Frame(self.w,bg=PANEL); form.pack(fill='x',padx=18,pady=6)
  self.fields={}
  for key,label,default in [('cpu','CPU modeli','Intel Core i5-12400F'),('gpu','GPU modeli','NVIDIA GeForce RTX 4060'),('ram','RAM (GB)','16')]:
   row=tk.Frame(form,bg=PANEL); row.pack(fill='x',padx=12,pady=7)
   tk.Label(row,text=label,width=18,anchor='w',bg=PANEL,fg=FG).pack(side='left')
   e=tk.Entry(row,bg='#18263a',fg=FG,insertbackground=FG,relief='flat'); e.pack(side='left',fill='x',expand=True,ipady=7); e.insert(0,default); self.fields[key]=e
  self.game=self._choice(form,'O‘yin',['CS2','Valorant','GTA V','GTA V RP / FiveM','PUBG','Fortnite','Cyberpunk 2077','Red Dead Redemption 2','Warzone','Dota 2','Minecraft (shadersiz)'],'CS2')
  self.res=self._choice(form,'Ruxsat',['1920×1080 (1080p)','2560×1440 (1440p)','3840×2160 (4K)'],'1920×1080 (1080p)')
  tk.Button(self.w,text='FPS NI HISOBLASH',command=self.calculate,bg=ACCENT,fg='#041019',font=('Segoe UI',11,'bold'),relief='flat',pady=12).pack(fill='x',padx=18,pady=12)
  self.out=tk.Text(self.w,bg=PANEL,fg=FG,insertbackground=FG,relief='flat',wrap='word',font=('Consolas',10),height=16,padx=12,pady=12); self.out.pack(fill='both',expand=True,padx=18,pady=(0,16))
 def _choice(self,parent,label,values,default):
  row=tk.Frame(parent,bg=PANEL); row.pack(fill='x',padx=12,pady=7)
  tk.Label(row,text=label,width=18,anchor='w',bg=PANEL,fg=FG).pack(side='left')
  v=tk.StringVar(value=default); cb=ttk.Combobox(row,textvariable=v,values=values,state='readonly'); cb.pack(side='left',fill='x',expand=True); return v
 def calculate(self):
  gpu=self.fields['gpu'].get().upper(); cpu=self.fields['cpu'].get().upper()
  tier=None
  for t,names in GPU_TIERS:
   if any(n in gpu for n in names): tier=t; break
  if tier is None:
   messagebox.showwarning('GPU aniqlanmadi','GPU nomini to‘liqroq kiriting (masalan RTX 3060 yoki RX 6600).'); return
  try: ram=float(self.fields['ram'].get().replace(',','.'))
  except: messagebox.showwarning('RAM','RAM hajmini GB da kiriting.'); return
  game=self.game.get(); gpu_load,cpu_load=GAMES[game]
  # Anchor: approximate 1080p High FPS for a midrange GPU tier, then scale by tier.
  base={1:22,2:32,3:45,4:62,5:82,6:105,7:130,8:155,9:185,10:220,11:260,12:310}[tier]
  cpu_factor=1.0
  if any(x in cpu for x in ['I3-','RYZEN 3','PENTIUM','ATHLON']): cpu_factor=.72
  elif any(x in cpu for x in ['I5-','RYZEN 5']): cpu_factor=.95
  elif any(x in cpu for x in ['I7-','I9-','RYZEN 7','RYZEN 9']): cpu_factor=1.08
  if ram < 8: cpu_factor*=.65
  elif ram < 16: cpu_factor*=.82
  elif ram < 32 and game in ['Warzone','Cyberpunk 2077','GTA V RP / FiveM']: cpu_factor*=.92
  res=self.res.get(); res_factor=1 if '1080p' in res else (.68 if '1440p' in res else .38)
  # Game profile multipliers are intentionally broad.
  quality={'Low':1.45,'Medium':1.18,'High':1.0,'Ultra':.78}
  lines=[f'GPU tier: {tier}/12',f'O‘yin: {game}',f'Ruxsat: {res}','', 'TAXMINIY FPS (oddiy raster, RT o‘chiq):']
  for q,m in quality.items():
   avg=base*gpu_load*res_factor*cpu_factor*m
   lo=max(5,int(avg*.78)); hi=max(lo+3,int(avg*1.22))
   lines.append(f'{q:7}  {lo}–{hi} FPS')
  lines += ['', 'Grafika sifati bo‘yicha tavsiya:']
  high=base*gpu_load*res_factor*cpu_factor
  rec='Ultra' if high>=110 else ('High' if high>=65 else ('Medium' if high>=35 else 'Low'))
  lines.append(f'{rec} — boshlang‘ich tavsiya; sozlamani o‘yinda moslang.')
  if ram<16: lines.append('DIQQAT: 16 GB dan kam RAM ayrim yangi o‘yinlarda qotish/stutter keltirishi mumkin.')
  if any(x in cpu for x in ['I3-','PENTIUM','ATHLON']) and tier>=7: lines.append('CPU bottleneck ehtimoli bor: protsessor GPU imkoniyatini to‘liq ochmasligi mumkin.')
  lines += ['', 'ESLATMA: Bu dastlabki taxmin. Aniq FPS CPU modeli/generatsiyasi, GPU quvvati, sovitish, RAM dual-channel, drayver, o‘yin xaritasi va yangilanishlarga bog‘liq. DLSS/FSR/Frame Generation natijaga alohida ta’sir qiladi; bu hisobga kiritilmagan. Ishonchlilik: past–o‘rta.']
  self.out.delete('1.0','end'); self.out.insert('end','\n'.join(lines))
