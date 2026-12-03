# Kalan İş Yükü ve Plan (19 Kasım 2026 itibarıyla)

> Saatler **kaba tahmindir**, ölçüme dayanmaz. Sunumlarda ve Demo Day'de orada bulunmak iş olarak sayılmadı; sadece birinin oturup yapması gereken işler sayıldı.
> Ayrıntılı görev listesi: `docs/roadmap.html` · Değerlendirme: `docs/EVALUATION_PROTOCOL.md` · Kutu: `hardware/enclosure/`

## Kısa cevap

İş iki parçaya ayrılıyor:

1. **Hazırlık sprinti, 1–2 gün, ekipçe ~50 saat.** Takvime bağlı değil, hemen yapılabilir. Bittiğinde elimizde kutusunda çalışan cihaz, çalışmaya hazır uygulama, doğrulanmış anketler ve kaynaklar olur.
2. **Takvime bağlı işler, 9.–14. hafta, ekipçe ~80–90 saat.** Kişi başı ~17 saat, yani **haftada ~3 saat**. Burada zorlayan iş miktarı değil, bekleme süreleri.

Asıl riskler:
1. **Etik onay** henüz yazılı değil. Onay gelmeden 11. haftada oturumlar başlayamaz.
2. **Firmware v2** hiç derlenmedi. İlk derlemede hata çıkabilir.
3. **30 katılımcı** (en az 24): tek cihaz olduğu için oturumlar sırayla yapılır, 2 haftada günde ~3 oturum.

## 1. Hazırlık sprinti (~50 saat)

| Kişi | İşler | ~Saat |
|---|---|---|
| P1 | Parça sayımı · devreyi kurma + `donanim_test` · firmware v2 derleme/yükleme/hata düzeltme · uçtan uca çalıştırma · V1–V5 testleri · ölçü + şablon baskısı · kutu baskısını başlatma · montaj | ~16 |
| P2 | Anket akışı testi (LCQ-6 + SUS + TLX) · cihaz paneli cilası · klavye/ekran okuyucu geçişi | ~7 |
| P3 | Frozen ladder modu (ipuçları JSON'dan) · ipucu merdivenlerini üretme · firmware'de P1'e destek | ~10 |
| P4 | LCQ α'yı bulma · akış şeması kontrolü · etik takibi + onam formu · katılımcı duyurusu | ~6 |
| P5 | Kaynak/iddia kontrolü · rubrik + örnek cevaplar · ipucu merdivenlerini inceleyip dondurma | ~11 |

P1'in işleri sıralı (önce devre, sonra firmware, sonra testler), bu yüzden P3 onun yanında olsun. Kutu baskısı ~13 saat yazıcı süresi tutar; bu iş saati değil, bekleme.

## 2. Takvime bağlı işler (~80–90 saat)

| İş | Ekip toplamı | Ne zaman |
|---|---|---|
| Uzman değerlendirmesi (3–5 TA) + düzeltmeler | ~8 | 9. hafta |
| Pilot (3–5 kişi) + düzeltmeler | ~6 | 10. hafta |
| PP2 + final slaytları ve provalar | ~15–20 | 10. ve 14. hafta |
| Kullanıcı oturumları (her oturumu tek kişi yürütür, 30 × 50 dk) | ~25 | 11–12. hafta |
| Analiz (script hazır) + açıklamaları iki kişinin puanlaması | ~6–8 | 13. hafta |
| Rapor (herkes kendi bölümü + birleştirme) | ~20 | 13–14. hafta |

Oturumları P2, P4 ve P5 dönüşümlü yürütür (~8 saat/kişi). Raporu herkes kendi bölümü kadar yazar.

## Hafta hafta

| Hafta | Tarih | Odak | Bitmesi gereken (kontrol noktası) | Kişi başı (kaba) |
|---|---|---|---|---|
| **8** | 16–20 Kas (vize) | **Hazırlık sprinti (1–2 gün)** | Parça sayımı · **şablonu bas** · devre + firmware v2 · LCQ α bulundu · etik maili tekrar gönderildi | ~10 sa (sprint boyunca) |
| **9** | 23–27 Kas | **Donanım + uzman değerlendirmesi** | Devre kuruldu, firmware v2 çalışıyor · V1–V5 ölçüldü · kutu basıldı ve monte edildi · frozen ladder modu hazır · 3–5 TA ile uzman değerlendirmesi yapıldı | ~3 sa (P1 montaj yüzünden biraz fazla) |
| **10** | 30 Kas–4 Ara | **PP2 (%8)** | Uzman bulgularından tasarım değişikliği yapıldı ve belgelendi · pilot (3–5 kişi) · PP2'de kutudaki cihazla canlı demo · jüri "şunu değiştir" derse senaryolar hazır (protokol §5.2) | ~3–4 sa |
| **11–12** | 7–18 Ara | **Kullanıcı çalışması** | 30 katılımcı (en az 24), 3 kişi dönüşümlü oturum yapar · günlük log yedeği | ~4 sa/hafta (oturum yürütenler) |
| **13** | SUCourse | Prototip paketi | Analiz (`analysis/analyze.py`) · açıklama puanlama + κ · repo, kurulum rehberi, donanım listesi, mimari şeması, yedek video | ~3 sa |
| **14** | SUCourse | Final (%10 + %15) | Rapor · final sunumu · Demo Day | ~4 sa (+ Demo Day günü orada bulunmak) |

## Kutu (3D baskı) zaman çizelgesi

| Ne zaman | Ne | Kim | Süre |
|---|---|---|---|
| Bu hafta | Parçaları ölç, `fit_template.stl` bas (15 dk) ve breadboard'a koyup kontrol et | P1 | 30 dk + baskı |
| Bu hafta | Okulun yazıcısından 9. hafta için **2 slot** ayır: taban ~8 sa, kapak ~5 sa (gece baskısı uygun) | P1 | 10 dk |
| 9. hafta başı | Gerekirse ölçüleri düzelt, STL'leri yeniden üret, küçük parçaları (başlıklar, knob, LED tüpü) bas | P1 (+P3) | 1 sa + ~1 sa baskı |
| 9. hafta ortası | Taban + kapak baskısı | P1 | ~13 sa baskı |
| 9. hafta sonu | Montaj + kutu kapalıyken `donanim_test` + V1–V5 | P1 | 3 sa |

Gerekenler: ~170 g PLA (kapak ve LED tüpü için mümkünse beyaz), 4 adet M3 × 10 sac vidası, çift taraflı bant.

## Haftalık rutin
- Her hafta aynı gün 20 dakikalık toplantı. Herkes roadmap'teki kendi kutucuklarını toplantıdan önce günceller.
- 2 günden uzun takılırsan grup sohbetine yaz.
- Oturum haftalarında (11–12) her akşam log'u dışa aktar (Settings → Export JSON) ve ortak klasöre koy.
