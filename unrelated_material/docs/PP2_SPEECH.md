# PP2 Konuşma Metni, Canlı Demo Akışı & Jüri Q&A Rehberi (~7 Dakika)

> **Sunum dosyası:** `docs/PP2_Calibrated_AI_Feedback.pptx` (8 slayt)
> **Süre hedefi:** 6.5 – 7.5 dakika (5 üyenin tamamı konuşuyor — Handbook §5.2 zorunlu kuralı)
> **Pazartesi/Salı doldurulacak alanlar:** Slayt 1 (`Emir [Soyadı]`), Slayt 2 (gerçek kutu fotoğrafı), Slayt 4 (`V3`), Slayt 5 (`E1–E3` bulguları), Slayt 6 (`TA-1` düzeltmesi).

---

## Slayt Slayt Konuşma Akışı

### Slayt 1 — Kapak, Problem & 3 Koşul (**P5 · 30–35 sn**)
> "Hello everyone, we are Group 18, presenting Progress Presentation II for *Calibrated AI Feedback for Novice Programmers*.
>
> Research shows unrestricted AI answers can help during practice while harming later independent performance (Bastani et al., 2025), and novice programmers struggle to regulate AI code assistants (Prather et al., 2023). Existing guardrailed tools like CodeHelp, CodeAid, and CS50 Duck withhold direct code, but they remain reactive text chats without real-time learner-state calibration or eyes-free physical control.
>
> We compare three conditions within-subjects on IF100/CS201 Python debugging tasks: **A (Full Answer)**, **B (Fixed Hint-Only)**, and **C (Calibrated)** — where hint depth (L1 to L4) adapts to stated confidence and run history, controlled via a physical Request / Defer / Silence box."

### Slayt 2 — Aktif Donanım & Mimari (**P1 · 45–50 sn**)
> "Our hardware is a 3D-printed boxed ESP32 controller with three physical buttons, a confidence dial, an RGB LED, and a vibration motor. Crucially, it is **not** a passive remote control.
>
> First, the ESP32 **owns the help state**: Silence and the 120-second Defer timer run on the microcontroller, updating the LED immediately and re-syncing automatically after reconnects. Second, it **filters AI interruptions in hardware**: if a proactive offer arrives while deferred or silenced, the ESP32 rejects it locally (`offer_blocked`) with zero vibration and zero popup, grounded in interruption management literature (McFarlane, 2002; Adamczyk & Bailey, 2004). Third, it communicates **eyes-free** via a yellow breathing LED and a 4-pulse burst tacton (Brewster & Brown, 2004), and supports **live reconfiguration** of vibration, Defer duration, and USB-to-Wi-Fi transport mid-task."

### Slayt 3 — CANLI DEMO (**P1 cihazda + P2 ekranda · 2 dk**)
*(Önceden hazır tut: `server.py` + `serial_bridge.py` + local Ollama açık, tarayıcı `app.html` Condition C, T1 Longest rising run yüklü, kutulu ESP32 USB bağlı, hotspot hazır, 2 dk yedek video açık sekmede.)*
- **P2 (15 sn):** "Here is our working browser IDE running Python live via Pyodide with local Ollama hints. Let's run T1 (*Longest rising run*) in Condition C."
- **P1 (20 sn):** *(Potansiyometreyi 2'ye çevirir)* "I set my confidence to 2 on the physical dial — the IDE updates immediately." *(P2 Run'a basar — testler fail olur)* "Because confidence is low and the run failed, the policy sends a proactive offer: you can see the yellow breathing LED and hear/feel the 4-pulse burst vibration."
- **P1 + P2 (25 sn):** *(P1 REQUEST'e basar)* "Pressing Request gives an **L1** location hint, not the solution. Pressing Request again escalates to **L2** conceptual, then **L3** targeted — and L4 full fix stays locked until the learner tries running code once."
- **P1 (25 sn):** *(DEFER'e basar — yeşil LED yanar; tekrar basar — toggle ile söner; sonra SILENCE'a basar — mavi LED yanar)* "Notice Defer toggles cleanly. Now with Silence ON, if we trigger another offer, the ESP32 blocks it locally — no vibration, no popup, and `offer_blocked` is logged."
- **P1 (35 sn — Canlı Değişiklik):** "And if the jury wants to change device behaviour right now, we can adjust Defer to 10 seconds or switch vibration patterns live from Settings (or hold DEFER + SILENCE for 2 seconds on the box), switch live between USB Serial and Wi-Fi WebSocket without resetting the task, and run the built-in Latency Test."

### Slayt 4 — Donanım Doğrulama Sonuçları V1–V5 (**P1 · 45 sn**)
> "We ran our pre-registered hardware verification suite (`verify_hardware.py`) on the boxed ESP32 on November 27:
> - **V1 Latency:** 100/100 USB pings gave a median of **14.91 ms** (p95 **16.10 ms**, max 25.58 ms); over 2.4 GHz Wi-Fi, 50/50 pings gave a median of **14.98 ms** (p95 **30.06 ms**, max 86.18 ms) — every single packet stayed well under the 100 ms perceptual immediacy threshold (Miller, 1968; Nielsen, 1993).
> - **V2 Debounce:** 150 physical presses across all three buttons produced **150/150 events, 0 bounces, and 0 packet loss**.
> - **V4 State & AI Filter:** **9/9 scripted checks passed**, including hardware `offer_blocked` and autonomous 4.79 s Defer expiration.
> - **V5 Live Failover:** Mid-task USB→Wi-Fi took **2.25 s** and Wi-Fi→USB took **0.09 s** with zero resets and continuous sequence numbers (`seq 5 → 84`).
> - **V3 Haptic:** *[Pazartesi E1–E3 kutu altı titreşim sonucunu 1 cümleyle söyle]*"

### Slayt 5 — Yapılandırılmış Uzman Değerlendirmesi (**P4 · 55–60 sn**)
> "Before recruiting students — because we are waiting for written low-risk ethics confirmation — we ran a structured expert evaluation with **[3]** external teaching staff (**[E1: IF100 TA, E2: CS201 LA, E3: ...]**), independent of Group 18.
>
> Each evaluator completed a 15-minute think-aloud cognitive walkthrough on Condition C without pre-explaining the buttons, followed by independent **Nielsen H1–H10** heuristic tagging, **0–4 severity ratings**, the **V3 under-case vibration check**, and an **L1–L4 pedagogical audit**.
>
> *[Pazartesi akşamı gelen en önemli 2 bulguyu, severity puanlarını ve 1 kısa alıntıyı burada oku.]*"

### Slayt 6 — Kanıta Dayalı Tasarım İterasyonları (**P2 + P3 · 60 sn**)
- **P2 (30 sn — UX & TA düzeltmesi):** "Every design change is backed by logged evidence. First, our live boxed tests revealed **I-1** (Defer couldn't be cancelled → turned into a clean toggle across firmware and UI), **I-2** (green LED leaked across finished tasks → state reset added in `finishTask()`), and **I-3** (an `updateVibration()` cutoff bug plus PLA case dampening → fixed the firmware bug and added a full-power 4×220 ms burst default). From our expert evaluation, we also implemented **[TA-1 düzeltmesi]**."
- **P3 (30 sn — Sistem & İletişim düzeltmeleri):** "During V2 and V5 stress testing, we caught and fixed three real engineering issues: a rare 1-in-50 Windows CP210x leading-byte corruption (resolved with JSON recovery in `serial_bridge.py` → re-verified 150/150), an ESP32 Wi-Fi brownout reset (resolved via 11 dBm TX power and brief RF-init BOD guard → 0 resets), and a dual-transport `ack` echo storm (resolved via `source != 'esp32'` lock → Wi-Fi p95 dropped from 131.9 ms to **30.06 ms**)."

### Slayt 7 — Doğrulanmış Ölçekler & İstatistik Planı (**P4 + P3 · 50 sn**)
- **P4 (25 sn):** "We removed all self-written scales and use only validated instruments: **SUS** (original α = .91; SUS-TR α = .84), **LCQ-6** adapted to the AI tutor (single underlying factor; 15-item LCQ α = .93 at T1 and .94 at T2 in Black & Deci 2000, p. 745; α = .96 in Williams & Deci 1996), **Raw NASA-TLX** (Hart & Staveland 1988; Hart 2006), and a two-rater blind **Explain-the-bug rubric (0–2)** with target weighted κ ≥ .61 (`docs/RUBRIC.md`). Because published reliability does not guarantee reliability in our sample, we compute Cronbach's α per condition in our own data."
- **P3 (25 sn):** "Our statistical decision tree is pre-registered in `analysis/analyze.py`: within-subjects 6-order Latin square, **Cochran's Q → exact McNemar (Holm)** for binary task success (H1), and **Shapiro-Wilk → RM-ANOVA (Greenhouse-Geisser) or Friedman → Wilcoxon (Holm)** for continuous/scale measures (H2–H4, SUS, TLX). We rewrote H1 as a two-sided test — a non-significant result means *no evidence of a difference*, never equivalence. Target **n = 30** gives **.84 power** for a medium effect (minimum n = 24 gives .74)."

### Slayt 8 — Kalan Plan & Riskler (**P5 · 30 sn**)
> "Once written ethics confirmation arrives, Week 10 covers our final expert-eval fixes, freezing manually audited **L1–L4 hint ladders (JSON)** so live LLM variance cannot leak answers during the study, and a 2–3 student pilot. Weeks 11–12 run our balanced **n = 24–30** IF100/CS201 study, followed by blind rubric scoring, `analyze.py` reporting, Demo Day, and the final report in Weeks 13–14. Thank you — we are ready for your questions and any live hardware changes you'd like to test!"

---

## Jüri Q&A — Herkesin Bilmesi Gereken 11 Kısa Cevap (`EVALUATION_PROTOCOL.md §6`)

1. **Neden within-subjects ve Latin square neyi koruyor?**
   Her katılımcı A, B ve C koşullarının üçünü de deneyerek bireyler arası programlama becerisi farkını kontrol eder (daha az katılımcıyla daha yüksek güç). 6'lı Latin square (3! = 6) öğrenme/yorgunluk sırası etkisini ve görev–koşul eşleşmesini dengeler.
2. **`p < .05` ne demek, `p = .30` ne DEMEK DEĞİL?**
   `p < .05`, H0 doğruyken bu kadar aşırı bir fark gözleme olasılığının %5'ten düşük olduğunu gösterir. `p = .30` iki koşulun **eşit olduğunu kanıtlamaz**; sadece fark olduğunu söylemek için yeterli istatistiksel kanıt olmadığını (*"no evidence of a difference"*) gösterir.
3. **Neden Holm düzeltmesi ve neden sadece anlamlı omnibus test sonrası?**
   3 koşul arasında 3 ikili karşılaştırma yapmak Tip I hata (yanlış pozitif) riskini şişirir; Holm bunu Bonferroni'den daha güçlü biçimde kontrol eder. Önce omnibus (Cochran Q / RM-ANOVA / Friedman) anlamlı çıkmazsa ikili testleri yorumlamayız.
4. **Neden bazı ölçütlerde RM-ANOVA yerine Friedman? Sphericity nedir?**
   Artıklar (residuals) Shapiro-Wilk ile normal dağılmıyorsa veya sıralı (rubrik 0–2) veri varsa parametrik olmayan **Friedman** kullanılır. **Sphericity**, koşul çiftleri arasındaki farkların varyanslarının eşit olmasıdır; Mauchly `p < .05` ise Greenhouse-Geisser düzeltmesi uygulanır.
5. **Neden `α ≥ .70` ve doğrulanmış ölçek neden otomatik güvenilir değil?**
   `α ≥ .70` iç tutarlılık için yaygın eşiktir (Nunnally, 1978). Farklı popülasyonda veya "my instructor → the AI tutor" uyarlamasıyla maddeler farklı çalışabilir (ör. LCQ madde 4), bu yüzden kendi verimizde koşul bazlı `α` hesaplıyoruz.
6. **Neden SUS ve Raw NASA-TLX, her biri neyi ÖLÇMEZ?**
   **SUS** kullanılabilirliği (öğrenme/algılanan özerklik/iş yükü ölçmez); **Raw NASA-TLX** öznel iş yükünü (başarı veya kullanılabilirlik ölçmez; Hint-Only koşulunun aşırı çaba/hüsran yaratıp yaratmadığını yakalar).
7. **Neden iki değerlendirici ve weighted κ nedir?**
   Açık uçlu "hatayı açıkla" cevabı öznel değerlendirmeye açıktır. Koşula kör iki değerlendirici arasındaki şans-düzeltmeli uyumu **quadratic-weighted Cohen's κ** ile ölçüyoruz (0 ile 2 arasındaki farkı 1 ile 2'den daha ağır cezalandırır; hedef κ ≥ .61).
8. **Fiziksel cihaz ekran butonlarının yapamadığı neyi yapıyor?**
   Gözü koddan ayırmadan sarı LED + titreşimle bildirim verir (Brewster & Brown, 2004), kesintiyi donanım seviyesinde müzakere eder ve `offer_blocked` ile AI'ı filtreler (McFarlane, 2002; Adamczyk & Bailey, 2004), durumu kendi tutar ve canlı yeniden yapılandırılabilir.
9. **Görev ortasında Wi-Fi koparsa ne olur?**
   ESP32 Silence/Defer durumunu kendi belleğinde korur; yeniden bağlanınca uygulama cihazın durumunu `sync` ile devralır. Gerekirse USB Serial köprüsüne (`serial_bridge.py`) 0.09 sn'de canlı geçilir (V5'te doğrulandı).
10. **Neden 30 katılımcı? 24'te güç (power) kaç?**
    6 sıralamanın tam katı olduğu için 24 veya 30 seçtik. `analyze.py --power` (G*Power 3 modeli, RM-ANOVA, ρ = .5): orta etki (f = .25) için **n = 30 → .84**, **n = 24 → .74** güç verir (büyük etkide ikisi de ≥ .99).
11. **H1 neden yeniden yazıldı?**
    PP1'de "Calibrated ≥ Full Answer" yazmıştık; bu bir *farksızlık/non-inferiority* iddiasıdır ve standart anlamlılık testi bunu kanıtlayamaz (TOST çok daha büyük örneklem gerektirir). H1'i çift yönlü fark testine çevirdik ve C−A farkının %95 güven aralığını raporluyoruz.
