# أصول الحلقة 1 — رجل من ورق: المصعد

- **التاريخ:** 2026-12-31 · 33 ث · 1080×1920 · **الكلفة:** صفر.
- **السكريبت:** `../../scripts/2026-12-31-paper-man-elevator.md` · **الدستور:** `../../series/paper-man.md`
- **الطريقة:** كل الصورة مرسومة بالبرمجة (Three.js)، وكل الصوت مُركَّب بالبرمجة. لا مقاطع ولا موسيقى من الخارج.
- **الخط:** Tajawal (رخصة OFL).
- **الشخصيات:** دالة `person` واحدة ترسم الزملاء والرجل الرمادي، و`poseMan` ترسم البطل، فالشكل نفسه في كل لقطة وكل حلقة.
- **الملف النهائي** خارج Git (في ملفات المشروع: `episodes/paper-man/ep01-elevator.mp4`).

```bash
npm i three@0.170 @fontsource/tajawal     # داخل هذا المجلد، مع Playwright وffmpeg وnumpy
for k in 0 1 2 3; do PORT=820$k K=$k node render.js frames & done; wait
python3 sound.py
ffmpeg -framerate 12 -i frames/%04d.jpg -i s.wav -vf fps=24,format=yuv420p -c:v libx264 -crf 18 \
  -af "loudnorm=I=-15.5:TP=-3:LRA=11,alimiter=limit=0.75:level=false" -ar 44100 -c:a aac -b:a 192k -t 33 ep01.mp4
```
