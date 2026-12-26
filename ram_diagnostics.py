import tkinter as tk
from tkinter import messagebox
import subprocess, webbrowser, os, platform

BG="#080d16"; PANEL="#101a2a"; ACCENT="#18d6b3"; FG="#e7eef8"; MUTED="#91a2b9"

class RamTool:
    def __init__(self, root):
        self.root=root
        root.title("PC_Neuron | RAM Diagnostics")
        root.geometry("760x570")
        root.configure(bg=BG)
        tk.Label(root,text="PC_NEURON",font=("Segoe UI",23,"bold"),fg=ACCENT,bg=BG).pack(anchor="w",padx=25,pady=(22,0))
        tk.Label(root,text="RAM DIAGNOSTICS  •  QUICK + DEEP TEST",font=("Segoe UI",11,"bold"),fg=FG,bg=BG).pack(anchor="w",padx=28,pady=(0,18))
        self.card(tk.Frame(root,bg=PANEL), "1. WINDOWS MEMORY DIAGNOSTIC",
                  "Windows ichidagi tezkor tekshiruv. Kompyuter qayta yuklanadi va test boshlanadi. Ishingizni avval saqlang.")
        self.button("WINDOWS RAM TESTNI ISHGA TUSHIRISH",self.windows_test)
        self.card(tk.Frame(root,bg=PANEL), "2. MEMTEST86 — USB DEEP TEST",
                  "Windows'dan tashqarida yuklanadigan chuqur test. Rasmiy MemTest86 USB image kerak bo‘ladi.")
        self.button("MEMTEST86 RASMIY SAYTINI OCHISH",self.open_memtest)
        self.button("USB TEST BO‘YICHA YO‘RIQNOMA",self.instructions,secondary=True)
        self.card(tk.Frame(root,bg=PANEL), "3. TEST NATIJASINI TALQIN QILISH",
                  "Qizil ERROR — RAM, XMP/EXPO, CPU memory controller yoki plata bilan bog‘liq beqarorlik belgisi bo‘lishi mumkin. Bitta modulni alohida, standart JEDEC tezligida qayta tekshiring.")
        tk.Label(root,text="Eslatma: ushbu modul testlarni yashirincha ishga tushirmaydi. Windows testi restart qiladi; USB yaratish esa fleshkani o‘chirishi mumkin.",wraplength=700,justify="left",fg=MUTED,bg=BG,font=("Segoe UI",9)).pack(anchor="w",padx=25,pady=18)

    def card(self, frame, title, desc):
        frame.pack(fill="x",padx=22,pady=(8,5))
        tk.Label(frame,text=title,font=("Segoe UI",11,"bold"),fg=ACCENT,bg=PANEL).pack(anchor="w",padx=15,pady=(12,5))
        tk.Label(frame,text=desc,font=("Segoe UI",9),fg=FG,bg=PANEL,wraplength=680,justify="left").pack(anchor="w",padx=15,pady=(0,12))
    def button(self,label,fn,secondary=False):
        tk.Button(self.root,text=label,command=fn,bg="#1b3047" if secondary else ACCENT,fg=FG if secondary else "#041019",
                  activebackground="#284766",relief="flat",font=("Segoe UI",10,"bold"),pady=11).pack(fill="x",padx=22,pady=5)
    def windows_test(self):
        if os.name!="nt":
            messagebox.showerror("Windows only","Bu funksiya Windows 10/11 uchun.")
            return
        ok=messagebox.askyesno("Restart talab qilinadi",
             "Windows Memory Diagnostic kompyuterni qayta yuklashni taklif qiladi. Barcha ishlaringizni saqladingizmi?\n\nDavom etilsinmi?")
        if ok:
            try: subprocess.Popen(["mdsched.exe"])
            except Exception as e: messagebox.showerror("Xatolik",str(e))
    def open_memtest(self):
        webbrowser.open("https://www.memtest86.com/")
    def instructions(self):
        messagebox.showinfo("USB Deep Test",
          "1) Rasmiy MemTest86 saytidan USB image yuklab oling.\n"
          "2) Bo‘sh USB fleshka ishlating — yaratish jarayoni undagi barcha fayllarni o‘chirishi mumkin.\n"
          "3) Rasmiy USB Image Writer yo‘riqnomasiga amal qiling.\n"
          "4) Kompyuterni USB’dan boot qiling va testni kamida 4 pass bajaring.\n"
          "5) Xato chiqsa, XMP/EXPO’ni o‘chirib, RAM modullarini bittadan tekshiring.\n\n"
          "MemTest86 dasturi ushbu paketga kiritilmagan; rasmiy manbadan olinadi.")

if __name__=="__main__":
    root=tk.Tk(); RamTool(root); root.mainloop()
