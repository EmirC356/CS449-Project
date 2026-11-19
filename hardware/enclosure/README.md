# Cihaz Kutusu (3D baskı)

## Hafif versiyon (önerilen): tek kapak, ~45 g, kabaca 1,5–2 saat

Breadboard masada durur, üstüne altı açık **tek parça bir kapak** oturur. Kapak breadboard'u da yerinde tutar, böylece delikler parçaların tam üstüne gelir. ESP32 kapağın arkasında kalır, jumperlar arka duvardaki açıklıktan çıkar. ESP32 ve kablolar bantla gizlenir. Titreşim modülü kapağın iç tavanına bantlanır, kablosu sağ uçtaki küçük açıklıktan çıkar.

Yazıcıya sadece **2 dosya** gider:

| Dosya | Ne | Not |
|---|---|---|
| `stl/cover.stl` | Kapak, 170 × 60 × 25 mm | Ters basılır (üst yüzü tablada), destek gerekmez |
| `stl/cover_small_parts_plate.stl` | 5 küçük parça tek tablada: Request başlığı, 2 küçük başlık, knob, LED tüpü | Mümkünse beyaz PLA |

Basmadan önce 3 şeyi ölçün: breadboard boyutları, pot milinin yeri, buton yüksekliği (aşağıdaki §1). Varsayılanlardan farklıysa `enclosure.py` dosyasının başındaki değerleri düzeltip `python hardware/enclosure/cover.py` çalıştırın. Emin değilseniz önce `fit_template.stl` dosyasını bastırın (~15 dk).

Aşağıdaki **tam kutu** (taban + vidalı kapak, ESP32 içeride) isteğe bağlı. Kabaca 5–8 saat sürer.

---

## Tam kutu (isteğe bağlı)

![Kesitler](preview.png)

Breadboard + ESP32 + titreşim modülü kutunun içinde. Kapakta 3 buton başlığı (Request büyük, Defer ve Silence küçük), LED penceresi ve güven düğmesi (knob) var. Avuç içi ön şeritte duruyor, titreşim modülü tam onun altında, kapağın iç yüzünde. Kapaktaki halka titreşimin hissedildiği yeri gösteriyor.

**Dış ölçü:** 176 × 127 × 32 mm. 220 × 220 tablalı her yazıcıya sığar.

## Yazıcıya ne gönderilecek? (sırayla)

| Adım | Dosya | Süre | Not |
|---|---|---|---|
| 1 | `fit_template.stl` | ~15 dk | Breadboard'un üstüne koy, delikler parçalarla örtüşüyor mu bak. **Örtüşmüyorsa durun**, ölçüleri düzeltip yeniden üretin |
| 2 | `small_parts_plate.stl` | ~1 sa | 5 parça tek tablada: Request başlığı, 2 küçük başlık, knob, LED tüpü. Mümkünse beyaz PLA |
| 3 | `lid.stl` | ~4–5 sa | Mümkünse beyaz PLA (LED ışığı ve görünüm için) |
| 4 | `base.stl` | ~7–9 sa | Her renk olur. Gece baskısına uygun |

Yazıcı sorumlusuna not: *PLA, 0,2 mm katman, %20 dolgu, destek yok, dosyalar zaten doğru yönde.* 2–4. adımları birlikte götürebilirsiniz; tek zip'e sadece bu üç dosyayı koyun.

## Dosyalar (`stl/`, hepsi mm ve baskı yönünde)

| Dosya | Adet | Not | Tahmini süre* |
|---|---|---|---|
| `fit_template.stl` | 1 | **Önce bunu bas.** Kapaktaki deliklerin breadboard üzerindeki yerini kontrol eder | ~15 dk |
| `base.stl` | 1 | Taban kutu, USB yuvası sağ duvarda | ~7–9 sa |
| `lid.stl` | 1 | Ters basılır (üst yüzü tablada) | ~4–5 sa |
| `plunger_request.stl` | 1 | Büyük buton başlığı | ~15 dk |
| `plunger_small.stl` | **2** | Defer + Silence | ~15 dk |
| `knob.stl` | 1 | Pot miline geçer, kapaktan aşağı uzanır | ~30 dk |
| `led_tube.stl` | 1 | Beyaz/şeffaf filamentle bas: LED'in ışığı kapakta parlayan bir nokta olur | ~5 dk |

*Süreler 0,2 mm katman, %20 dolgu, PLA tahminidir. Gerçek süreyi slicer söyler. Destek (support) gerekmez.

## 1. Ölç (10 dk), gerekirse değiştir

Ölçüler `enclosure.py` dosyasının en üstünde. Kumpas yoksa cetvel de olur.

| Ölç | Parametre | Varsayılan |
|---|---|---|
| Breadboard uzunluk × genişlik × yükseklik | `BB_L, BB_W, BB_H` | 165,1 × 54,6 × 8,5 |
| Breadboard sol kenarından 1. sütun deliklerinin merkezine | `BB_COL1_X` | 4,4 |
| Breadboard üstünden buton sapının tepesine | `BTN_H` | 5,0 (6×6 buton) |
| Pot mili ile pot bacak sırası arası (bacaklar f satırında) | `POT_SHAFT_DY` | −7,5 (kullanıcıya doğru) |
| Breadboard üstünden pot mili ucuna | `POT_SHAFT_TOP` | 22 |
| ESP32 kartı | `ESP_L, ESP_W` | 51,5 × 28,5 (30 pin) |
| Titreşim modülü kartı | `VIB_L, VIB_W` | 31 × 22 |

Değiştirdiysen dosyaları yeniden üret:
```
pip install manifold3d trimesh numpy matplotlib
python hardware/enclosure/enclosure.py
```
Script çakışma kontrolü yapar (`clearance check … OK`) ve `preview.png` kesitlerini yeniler.

## 2. Şablon testi (fit_template)

1. Parçaları **rehberdeki deliklere** tak (`docs/donanim_baglanti_rehberi.html`). Kutu bu düzene göre çizildi.
2. Şablonu breadboard'un üstüne koy. Köşelerdeki küçük deliklerden (a1, j63) iki jumper ucu geçirip breadboard'a sabitle.
3. Büyük delikler butonların, LED'in ve pot milinin tam üstünde mi? Kayma 1 mm'den azsa sorun yok. Fazlaysa `BB_COL1_X` veya `POT_SHAFT_DY` değerini düzelt ve yeniden üret.

## 3. Tinkercad'de açmak / üzerine yazı eklemek

1. tinkercad.com → *Create* → *3D Design* → sağ üstte **Import** → STL dosyasını seç (birim: mm, ölçek 100%).
2. Buton etiketleri için: *Text* şeklini sürükle, "R", "D", "S" yaz. Yüksekliği 0,6 mm yap, deliğin yanına koy, *Hole* yapıp kapağa gömersen oyma yazı olur. Kapak ters basıldığı için yazıyı **aynalı** koy, ya da kapağı Tinkercad'de düz çevirip yazıyı ekledikten sonra tekrar çevir.
3. Tinkercad STL'deki delikleri sonradan taşıyamaz. Ölçü değişirse scripti yeniden çalıştırıp yeni STL'i import et.

## 4. Montaj

1. Breadboard'u tabandaki kılavuzlar arasına yerleştir (sol uçta iki tırnak, önde ve arkada iki ray). Yapışkan bandını kullanabilirsin.
2. ESP32'yi **pinleri yukarı bakacak şekilde** arka bölmeye koy, USB ucu sağ duvardaki yuvaya gelsin. Dişi jumperlar yukarıdan takılır.
3. Titreşim modülünü kapağın altındaki çerçeveye çift taraflı bantla yapıştır. Kablosu çerçevenin yan açıklığından çıkar.
4. LED tüpünü LED'in üstüne geçir. Tüp LED'in alt kenarına (5,8 mm halka) oturur.
5. Buton başlıklarını alttan kapaktaki deliklere sok: büyük olan Request (sol), küçükler Defer ve Silence.
6. Kapağı kapat (iç eteği duvarların içine oturur). Dört köşeye **M3 × 10 sac vidası** tak.
7. Knob'u kapaktaki delikten pot miline bastır. Yarığı tırtıllı mili sıkıca kavrar.
8. `firmware/donanim_test` ile her butonu, LED'i, titreşimi ve knob'u kutu kapalıyken test et.

## Bilinen varsayımlar / riskler
- Kapak yüksekliği (iç 28 mm) breadboard'daki erkek jumperlar ve ESP32'deki dişi jumper başlıkları için seçildi. Kablolar sığmazsa `INNER_H` değerini artır. Knob ve buton başlıkları otomatik uzar.
- 12 × 12 buton kullanıyorsan `BTN_H` değerini ölç. Başlıklar otomatik kısalır.
- Pot tipi farklıysa (mil aşağıdan değil yandan çıkıyorsa) knob deliğinin yeri kayar. Bunu şablon testi yakalar.
- Ön izleme ve çakışma kontrolü bilgisayarda yapıldı. **Henüz hiçbir parça basılmadı.**
