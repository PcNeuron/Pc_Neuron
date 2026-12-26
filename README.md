# PC_Neuron AI Technician v0.4

Windows 10/11 uchun Python 3 talab qilinadi. Python o‘rnatilgach `Start_PC_Neuron.bat` faylini ishga tushiring.

## Imkoniyatlar
- Windows, CPU, RAM, disk, GPU, tarmoq va System event log bo‘yicha dastlabki diagnostika.
- RAM diagnostikasi: Windows Memory Diagnostic va MemTest86 bo‘yicha yo‘riqnoma.
- FPS / grafika prognozi: CPU, GPU, RAM, o‘yin va ruxsatni kiritib Low/Medium/High/Ultra uchun taxminiy FPS diapazonini olish.
- O‘zbekcha/ruscha interfeys, JSON hisobot, ixtiyoriy OpenAI-compatible AI chat.

## Muhim cheklovlar
FPS prognozi soddalashtirilgan apparat sinflari va o‘yin koeffitsiyentlariga asoslangan. U benchmark emas va kafolatlangan natija bermaydi. Aniq natija uchun aynan shu konfiguratsiyada o‘yin ichidagi benchmark yoki 3DMark/Unigine kabi test kerak. DLSS/FSR/Frame Generation va ray tracing hisobga olinmaydi.

RAM chuqur testi uchun MemTest86 alohida rasmiy manbadan olinadi: https://www.memtest86.com/ . Bootable USB tayyorlash uning ichidagi ma’lumotlarni o‘chirishi mumkin.

AI chat uchun foydalanuvchining o‘z API endpointi va API kaliti kerak. Dastur hali Windows kompyuterda amaliy sinovdan o‘tkazilmagan; avtomatik EXE emas.
