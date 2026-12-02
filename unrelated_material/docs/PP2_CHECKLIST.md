# PP2 Öncesi Kontrol Listesi (PP2: 10. hafta, 30 Kas – 4 Ara)

PP2'de beklenenler (PLAN.md + hocanın notları): **gerçek donanımla uçtan uca canlı demo**, **uzman değerlendirmesi sonuçları**, **bu sonuçlardan çıkan tasarım değişikliği**, **çalışmayı bitirme planı**. Hoca bunlara ek olarak şunları da soracak:
- Jüri "şunu değiştir" derse donanım gerçek zamanlı tepki veriyor mu?
- Her iddianın kanıtı ve geçerli ölçekler var mı?
- Her üye anlattığını savunabiliyor mu?

## A. Olmazsa olmaz (bunlar yoksa PP2 zayıf kalır) — *Güncelleme: 27 Kas 2026*

| # | İş | Kim | Son gün | Bitti mi? |
|---|---|---|---|---|
| 1 | Devreyi rehbere göre kur, `donanim_test` ile her parçayı dene | P1 | 22 Kas | ☑ (27 Kas) |
| 2 | Firmware v2'yi derle ve yükle, uygulamayla uçtan uca çalıştır (buton → ipucu, teklif → titreşim, Defer/Silence) | P1 + P3 | 24 Kas | ☑ (27 Kas) |
| 3 | Canlı değişiklik senaryolarını prova et (protokol §5.2: titreşim deseni, Defer süresi, Wi-Fi↔USB geçişi, Silence iken teklif reddi) | P1 | 27 Kas | ☑ (V4 9/9 + V5 GEÇTİ) |
| 4 | Gecikme testi (V1) ve buton testi (V2): sayılar slayta girecek (`docs/VERIFICATION_RESULTS.md`) | P1 | 27 Kas | ☑ (V1 14.91 ms medyan / p95 16.10 ms; V2 150/150) |
| 5 | **Uzman değerlendirmesi:** 3–5 dış değerlendirici (IF100 TA + CS201/IF100 LA/TA) ile kutulu cihaz testi (+ V3 kutu altı titreşim) — form hazır (`docs/expert_eval_sheet.html`) | P4 + P1 | 30 Kas (Pzt) | ☐ **ACİL** |
| 6 | En önemli 1–2 uzman bulgusunu düzelt ve 7 donanım/UX iterasyonuyla birlikte belgele: *sorun → kanıt → değişiklik → neden* | P2 + P3 + P1 | 1 Ara | ☐ (7 donanım/UX hazır, TA eklenecek) |
| 7 | Etik onayı yazılı al. Gelmediyse hocaya ve TA'ya tekrar yaz | P4 | Hemen | ☐ **BLOKER** |
| 8 | Slaytlar (8 slayt) + konuşma metni + Q&A + rubrik (`PP2_Calibrated_AI_Feedback.pptx`, `PP2_SPEECH.md`, `RUBRIC.md`) | P5 lead, herkes kendi bölümü | 2 Ara | ☑ İskelet & veriler hazır (28 Kas); Pzt TA verisi eklenecek |
| 9 | 2 tam prova + canlı demo + soru-cevap hazırlığı (`docs/PP2_SPEECH.md`) | Herkes | PP2'den önceki gün | ☐ |

## B. Olursa iyi olur (PP2'yi güçlendirir)

| # | İş | Kim | Durum / Not |
|---|---|---|---|
| 10 | 3D baskı kutu + montaj (`frame_dual.stl`, `lid_dual.stl`, `knob_pins.stl`) | P1 | ☑ **TAMAMLANDI** — kutulu ESP32 ile V1, V2, V4, V5 geçti |
| 11 | Pilot (2–3 kişi): tam oturum + anketler + V3 titreşim çalışıyor mu? | P4 | ☐ Etik onay gelmeden **ekip dışından kimseyle** yapmayın |
| 12 | Frozen ladder modu + incelenmiş ipucu merdivenleri | P3 + P5 | ☐ 11. hafta ana çalışma için şart, PP2 için değil |
| 13 | LCQ α + NASA-TLX + C1–C11 kaynak doğrulaması (`QUESTIONNAIRES.md`, `EVALUATION_PROTOCOL.md`) | P4 + P5 | ☑ **TAMAMLANDI (28 Kas)** — Williams & Deci (.96), Black & Deci (.93, N=289), Prather başlığı düzeltildi |
| 14 | 2 dakikalık yedek demo videosu (ekran + kutulu ESP32 aynı kadrajda) | P1 | ☐ Canlı demo bozulursa sigorta + Final paketinde zorunlu |

## PP2'ye Kalan Kritik İşler (27 Kas – 3 Ara)
1. **P1 (10 dk):** Ekran + kutulu ESP32 aynı kadrajda 2 dakikalık yedek demo videosunu çek.
2. **P4 + P1 (EN ACİL — %20 puan):** 3–5 CS201/IF100 TA ile uzman değerlendirmesini yap (V3 kutu altı titreşim algısını da kontrol et). Etik onay mailini takip et; `QUESTIONNAIRES.md`'deki LCQ-6 orijinal `α` boşluğunu doldur.
3. **P2 + P3 + P1:** TA değerlendirmesinden çıkan en kritik 1–2 bulguyu düzelt ve `VERIFICATION_RESULTS.md`'deki 7 donanım/UX iterasyonuyla birleştir.
4. **P5 + Herkes:** Kaynak/iddia doğrulamasını (C1–C11) bitir, 8 slaytlık PP2 sunumunu hazırla ve 5 kişiyle 2 tam prova (canlı demo + 11 Q&A) yap.
