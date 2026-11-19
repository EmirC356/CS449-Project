# PP2 Öncesi Kontrol Listesi (PP2: 10. hafta, 30 Kas – 4 Ara)

PP2'de beklenenler (PLAN.md + hocanın notları): **gerçek donanımla uçtan uca canlı demo**, **uzman değerlendirmesi sonuçları**, **bu sonuçlardan çıkan tasarım değişikliği**, **çalışmayı bitirme planı**. Hoca bunlara ek olarak şunları da soracak:
- Jüri "şunu değiştir" derse donanım gerçek zamanlı tepki veriyor mu?
- Her iddianın kanıtı ve geçerli ölçekler var mı?
- Her üye anlattığını savunabiliyor mu?

## A. Olmazsa olmaz (bunlar yoksa PP2 zayıf kalır)

| # | İş | Kim | Son gün | Bitti mi? |
|---|---|---|---|---|
| 1 | Devreyi rehbere göre kur, `donanim_test` ile her parçayı dene | P1 | 22 Kas | ☐ |
| 2 | Firmware v2'yi derle ve yükle, uygulamayla uçtan uca çalıştır (buton → ipucu, teklif → titreşim, Defer/Silence) | P1 + P3 | 24 Kas | ☐ |
| 3 | Canlı değişiklik senaryolarını prova et (protokol §5.2: titreşim süresi, Defer süresi, USB'ye geçiş, Silence iken teklif reddi) | P1 | 27 Kas | ☐ |
| 4 | Gecikme testi (V1) ve buton testi (V2): sayılar slayta girecek | P1 | 27 Kas | ☐ |
| 5 | **Uzman değerlendirmesi:** 3–5 TA ile randevuyu **bu hafta** al, 9. haftada yap (roadmap'teki plan) | P4 | randevu 21 Kas, yapılış 27 Kas | ☐ |
| 6 | En önemli 1–2 bulguyu düzelt ve belgele: *sorun → değişiklik → neden* | P2 + P3 | 1 Ara | ☐ |
| 7 | Etik onayı yazılı al. Gelmediyse hocaya ve TA'ya tekrar yaz | P4 | 21 Kas'ta tekrar yaz | ☐ |
| 8 | Slaytlar: iddia → kaynak (protokol §1), ölçekler + α (QUESTIONNAIRES.md), analiz planı, V1–V5 sonuçları, takvim | P5 lead, herkes kendi bölümü | 2 Ara | ☐ |
| 9 | 2 tam prova + soru-cevap hazırlığı (protokol §6'daki 11 soru) | Herkes | PP2'den önceki gün | ☐ |

## B. Olursa iyi olur (PP2'yi güçlendirir)

| # | İş | Kim | Not |
|---|---|---|---|
| 10 | Kapak (hafif versiyon): `cover.stl` + `cover_small_parts_plate.stl`, kabaca 1,5–2 saat baskı (`hardware/enclosure/README.md`) | P1 | Kutusuz breadboard demosu da kabul edilir, ama kapakla çok daha iyi görünür |
| 11 | Pilot (2–3 kişi): tam oturum + anketler çalışıyor mu? | P4 | Etik onay gelmeden **ekip dışından kimseyle** yapmayın |
| 12 | Frozen ladder modu + incelenmiş ipucu merdivenleri | P3 + P5 | Çalışma için şart, PP2 için değil |
| 13 | LCQ α değerini orijinal makaleden bul | P4 | Ölçek slaytında "orijinal α = …" yazabilmek için |
| 14 | Yedek demo videosu | P1 | Canlı demo bozulursa diye |

## Bu hafta (19–22 Kas) hemen yapılacaklar
1. **P1:** Parçaları say, eksikleri söyle. Breadboard boyutlarını, pot milinin yerini ve buton yüksekliğini ölç, sonra `cover.stl` ile `cover_small_parts_plate.stl` dosyalarını bastır.
2. **P4:** TA'lardan uzman değerlendirmesi randevusu al. Etik maili tekrar gönder.
3. **P1 + P3:** Devreyi kurup firmware v2'yi bir kez derle. Derlemede hata çıkarsa hata mesajını bana yapıştırın.
