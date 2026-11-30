# Donanım Doğrulama Sonuçları (V1–V5)

> Tarih: 27 Kasım 2026 · Donanım: Kutulu ESP32 (`calibrated_device.ino` fw 2.0, `COM11` USB serial ↔ `demo/serial_bridge.py` ↔ `demo/server.py`)
> Test aracı: `analysis/verify_hardware.py` · Protokol: `docs/EVALUATION_PROTOCOL.md` §5.3

## Özet Tablo

| Test | Kapsam | Kriter | Ölçülen Sonuç | Durum |
|---|---|---|---|---|
| **V1 · Gecikme (Latency)** | 100 ping (ESP32 ↔ köprü ↔ WebSocket relay) | p95 < 200 ms, tümü < 1000 ms (C8) | 100/100 alındı (0 kayıp) · min 13.65 ms · **medyan 14.91 ms** · ort 15.11 ms · **p95 16.10 ms** · max 25.58 ms | **GEÇTİ** |
| **V2 · Buton Debounce** | Her buton (Request / Defer / Silence) 50 fiziksel basış (toplam 150) | 50/50 olay, 0 çift basış (< 100 ms), 0 `seq` kaybı | **150/150 GEÇTİ (0 çift basış, 0 kayıp)**: Request 50/50 (min 316 ms), Defer 50/50 (min 356 ms), Silence 50/50 (min 398 ms). *(İlk Silence koşusunda 1 kez CP210x USB satır başı bozulması yakalandı → `serial_bridge.py` kurtarma eklendi → tekrar testte 50/50, 0 kayıp doğrulandı)* | **GEÇTİ** |
| **V3 · Haptik / Tacton** | Kutu altı titreşim algılama | Pilot kullanıcılarla kontrol | Kutu altı testte 1 darbe zayıf kaldığı için 4× `burst` (220 ms) varsayılan eklendi; `pulses` canlı seçilebilir | İterasyon #1 |
| **V4 · Durum Tutarlılığı & AI Filtresi** | Gerçek ESP32 üzerinde 9 adımlı durum/filtre/canlı ayar dizisi | Cihaz ve uygulama her adımda uyumlu, 0 olay kaybı | **9/9 geçti** (`offer_blocked` silenced & deferred, 5 sn otonom `defer=ended`, canlı `config` onayı, 17/17 ardışık `seq`) | **GEÇTİ** |
| **V5 · Transport Failover** | Görev ortasında USB serial → Wi-Fi WebSocket → USB serial canlı geçişi | Kopmasız devam, ardışık `seq`, p95 < 200 ms | **GEÇTİ:** USB → Wi-Fi `2.25 s` · Wi-Fi 50/50 ping (**medyan 14.98 ms, p95 30.06 ms, max 86.18 ms**) · Wi-Fi → USB **`0.09 s`** · USB sonrası 10/10 (`14.50 ms`) · reset yok, tek oturumda `seq 5 → 84` *(Brownout + köprü yankı döngüsü yakalanıp düzeltildi)* | **GEÇTİ** |

---

## Ayrıntılı Loglar

### V1 · Latency Test (100 pings, 27 Kas 2026)
```json
{
  "sent": 100,
  "received": 100,
  "lost": 0,
  "min_ms": 13.65,
  "median_ms": 14.91,
  "mean_ms": 15.11,
  "p95_ms": 16.1,
  "max_ms": 25.58,
  "pass": true
}
```
> Not: Maksimum gidiş-dönüş süresi (25.58 ms), Miller (1968) ve Nielsen (1993)'ün "anlık hissedilme" eşiği olan 100 ms'nin oldukça altındadır.

### V4 · Real-Hardware State & AI-Filter Consistency (27 Kas 2026)
1. `[PASS]` Reset to idle (`sync`)
2. `[PASS]` Offer accepted when idle
3. `[PASS]` Offer refused while silenced (`event: "offer_blocked"`, `reason: "silenced"`, `seq: 204`)
4. `[PASS]` Offer refused while deferred (`event: "offer_blocked"`, `reason: "deferred"`, `seq: 207`)
5. `[PASS]` ESP32 autonomously emits `state {defer: "ended"}` (`elapsed = 4.79 s`)
6. `[PASS]` Offer accepted after defer expired
7. `[PASS]` Live config change `defer_s = 10` confirmed by device
8. `[PASS]` Live config restore `defer_s = 120` confirmed by device
9. `[PASS]` Continuous `seq` numbers across 17 events (`gaps = []`)

### V2 · Physical Button Debounce Test (150 presses, 27 Kas 2026)

| Buton | Basış | Çift Basış (< 100 ms) | En Kısa Aralık | `seq` Aralığı | `seq` Kaybı |
|---|---|---|---|---|---|
| **REQUEST** | 50 / 50 | 0 | 316 ms | 217 → 266 | 0 |
| **DEFER** | 50 / 50 | 0 | 356 ms | 268 → 366 (her adımda `ack` ile) | 0 |
| **SILENCE (ilk koşu)** | 50 / 50 | 0 | 376 ms | 370 → 420 | 1 (`seq=387` CP210x satır başı bozulması → köprü düzeltildi) |
| **SILENCE (düzeltme sonrası)** | 50 / 50 | 0 | 398 ms | 5 → 54 | **0** |

> **V2'nin yakaladığı gerçek hata & doğrulanmış düzeltme:** İlk Silence koşusunda 18. basışta (`seq=387`), ESP32 olayı doğru üretti (`...source":"esp32","event":"silence","seq":387,"silenced":false,"ms":1448864}`), ancak Windows CP210x USB-UART sürücüsü satır başındaki `{"` karakterlerini bozduğu için `serial_bridge.py` o satırı atlamıştı. `demo/serial_bridge.py`'ye `extract_json_event()` kurtarma katmanı eklendi; ardından yapılan tekrar testte **Silence 50/50, 0 kayıp, 0 çift basış (`seq 5 → 54`)** ile doğrulandı.

### V5 · Live Transport Failover (USB serial → Wi-Fi WebSocket → USB serial, 27 Kas 2026)

| Aşama | Paket / Geçiş | Medyan | p95 | Max | Sonuç |
|---|---|---|---|---|---|
| **1. USB Serial (öncesi)** | 10 / 10 ping | 14.62 ms | 15.53 ms | 15.53 ms | PASS |
| **2. Canlı geçiş: USB → Wi-Fi WS** | `AndroidAP036a` (2.4 GHz) | — | — | **2.25 s** | PASS (`hello`, `seq=18`) |
| **3. Wi-Fi WebSocket** | **50 / 50 ping (0 kayıp)** | **14.98 ms** | **30.06 ms** | **86.18 ms** | PASS (tümü < 100 ms!) |
| **4. Canlı geçiş: Wi-Fi WS → USB** | Serial geri dönüş | — | — | **0.09 s** | PASS (`hello`, `seq=70`) |
| **5. USB Serial (sonrası)** | 10 / 10 ping | 14.50 ms | 30.65 ms | 30.65 ms | PASS |

> **V5'in yakaladığı 2 gerçek sistem hatası & doğrulanmış düzeltmeleri:**
> 1. **Wi-Fi açılış Brownout reset'i:** İlk V5 koşusunda `WiFi.mode(WIFI_STA)` RF kalibrasyon akım sıçraması USB üzerinden beslenen ESP32'de `BOD` (Brownout) reset'i tetikledi. `startWifi()` içinde LED/motor kapatılıp `WiFi.setTxPower(WIFI_POWER_11dBm)` + `WiFi.setSleep(false)` ayarlanarak ve 10 ms'lik RF açılış anı korunarak sorun tamamen giderildi.
> 2. **Köprü `ack` yankı döngüsü (`serial_bridge.py`):** ESP32 Wi-Fi'dayken `serial_bridge.py` de açıksa, ESP32'nin kendi `ack` mesajları `"cmd"` alanı içerdiği için köprü tarafından tekrar USB'ye yazılıp yankı döngüsü oluşturuyordu (Wi-Fi p95: 131.86 ms, max: 1274 ms). `data.get("source") != "esp32"` filtresi ve `device_on_ws` kilidi eklenince yankı tamamen kesildi ve Wi-Fi gecikmesi **p95 30.06 ms, max 86.18 ms**'ye indi.
> 3. *Not:* USB→Wi-Fi geçişi sırasında Wi-Fi'ın bağlandığı 2.25 sn aralıkta üretilen 2 iç olay (`seq 16` config ack + `seq 17` pot okuması) bağlantı kurulmadan önce gönderildiği için hat üzerinde beklenendi; bağlantı kurulduğu andan itibaren Wi-Fi (50/50) ve USB dönüşünde (10/10) **0 olay kaybı** ve kesintisiz `seq` (`5 → 84`) gözlendi.

---

## Karşılaşılan Zorluklar, Kök Nedenler ve Tasarım İterasyonları (Rapor & PP2 İçin)

> Kutulama sonrası ilk gerçek donanım testleri ve V1–V5 doğrulamaları sırasında toplam **7 somut sorun** (3 etkileşim/UX, 2 firmware/donanım, 2 iletişim/kurulum) tespit edilip düzeltildi ve tekrar testle doğrulandı. Final rapordaki *Design Iteration* ve *Prototype & Hardware Process* bölümleri doğrudan bu tablodan yazılabilir.

### 1. Etkileşim & Kullanılabilirlik (UX) İterasyonları

| # | Sorun / Gözlem | Kanıt | Kök Neden | Yapılan Değişiklik | Doğrulama Sonucu |
|---|---|---|---|---|---|
| **I-1** | **Defer açılınca geri kapatılamıyordu** — kullanıcı Defer'e tekrar bastığında yeşil LED sönmüyor, kontrolü kaybettiğini hissediyordu. | Canlı kutulu testte Defer'e 5 kez peş peşe basıldığında (`seq 101–111`) her basışta `defer_s: 120` gönderildiği ve LED'in yanık kaldığı görüldü. | Firmware'de Defer yalnızca 120 sn sayacı baştan başlatıyordu (toggle yoktu); `app.html`'de `m.defer_s === 0` falsy olduğu için iptal desteklenmiyordu. | Defer hem ESP32'de (`calibrated_device.ino`) hem `app.html` ve `fake_esp32.py`'de **aç/kapa (toggle)** yapıldı; 2. basışta `defer_s: 0` ile iptal olup yeşil LED anında sönüyor, ekrandaki buton *Deferred* durumunu gösteriyor. | V2 Defer 50/50 testinde her basışta LED temiz açılıp kapandı, 0 hata. |
| **I-2** | **Görev bitiminde LED yeşil yanık kalıyordu** — yeni göreve geçilmeden önce cihaz aktifmiş gibi görünüyordu. | `task-21` logunda görev bittikten sonra (`finishTask`) herhangi bir tuşa basıldığında uygulamanın `sync {defer_s: 57, 56, 55...}` geri gönderdiği görüldü. | `finishTask()` fonksiyonu `S.deferUntil` ve `S.silenced` durumlarını sıfırlamıyor, sadece `blink`/`led_off` gönderiyordu. | `finishTask()` içinde `S.silenced = false; S.deferUntil = 0; syncDevice();` eklendi (çözülürse kısa yeşil flash yapıp tamamen sönüyor). | Görev sonu LED temiz sönüyor, görevler arası durum sızıntısı (state carryover) ortadan kalktı. |
| **I-3** | **Titreşim motoru kutu altında hissedilmiyordu** — ilk görev testlerinde kullanıcı titreşimi neredeyse hiç hissetmedi. | İlk testte L1 (1 darbe) ve `single` modunda motor hiç dönmüyormuş gibi davrandı; 3D baskı PLA kutu altında 150 ms'lik tek darbe zayıf kaldı. | **İki neden birden:** (1) Firmware'deki `updateVibration()` içinde `if (vibIndex >= vibCount)` kontrolü `if (now < vibNext)`'ten önce olduğu için **son darbe başladıktan ~0.05 ms sonra anında kesiliyordu** (L1'de 0 darbe, L2'de 1 darbe!). (2) Motor kutu altında kaldığı için tek kısa darbe PLA gövdeyi yeterince titretmiyordu. | (1) `updateVibration()` satır sırası düzeltildi (`now < vibNext` öne alındı). (2) Tam güç (`255`) **4× 220 ms ON / 80 ms OFF** hızlı güçlü **`burst`** deseni eklendi ve varsayılan yapıldı; `pulses` (L1–L4), `single` ve `off` modları canlı seçilebilir bırakıldı (`app.html` + `fake_esp32.py` güncellendi). | Kutu altından 4'lü titreşim net hissedildi; `offer L1/L2` ve `DEFER+SILENCE` 2 sn basılı tutma ile doğrulandı. |

### 2. Donanım, Firmware & İletişim Mühendisliği Zorlukları

| # | Sorun / Gözlem | Kanıt | Kök Neden | Yapılan Değişiklik | Doğrulama Sonucu |
|---|---|---|---|---|---|
| **E-1** | **USB Serial'de nadir satır başı bozulması** — yaklaşık 30–50 olayda bir 1 tuş basımı uygulamaya ulaşmıyordu. | V2 ilk Silence koşusunda (`seq=387`) logda `source":"esp32","event":"silence","seq":387...` satırı yakalandı (ESP32 olayı eksiksiz göndermişti). | Windows CP210x USB-to-UART sürücüsünde 64-byte USB paketi sınırında satır başındaki `{"` baytları nadir olarak bozuluyor; eski `serial_bridge.py` sadece `{` içeren satırları iletiyordu. | `demo/serial_bridge.py`'ye `extract_json_event()` kurtarma katmanı eklendi: `{` bozulsa bile `"event":` alanından geçerli JSON yeniden kurulup `json.loads()` ile doğrulanıyor. | 3 gerçek bozuk satırda unit-test + V2 Silence tekrar testinde **50/50, 0 kayıp (`seq 5 → 54`)**. |
| **E-2** | **Wi-Fi'a geçerken ESP32 Brownout reset'i** — canlı protokol geçişi sırasında cihaz yeniden başlıyordu. | İlk V5 koşusunda `{"cmd":"config","transport":"ws"}` sonrası serial logda `E BOD: Brownout detector was triggered` ve `seq` sıfırlanması (`15 → 1`) görüldü. | USB kablosu üzerinden beslenen ESP32'de `WiFi.mode(WIFI_STA)` RF kalibrasyonu sırasında oluşan ~10 ms'lik yüksek akım sıçraması 3.3V hattını anlık düşürüp Brownout detektörünü tetikledi; üstelik `applyConfig` aynı anda motoru da titretiyordu. | `startWifi()` içinde önce LED ve motor kapatıldı, yakın mesafe hotspot için `WiFi.setTxPower(WIFI_POWER_11dBm)` ve düşük gecikme için `WiFi.setSleep(false)` eklendi; sadece 10 ms'lik RF açılış anında BOD geçici korundu, ardından geri açıldı. Transport değişiminde gereksiz onay titreşimi kaldırıldı. | V5 tekrar testlerinde **0 reset**, Wi-Fi'a canlı geçiş **2.25 sn** (`seq` sıfırlanmadı). |
| **E-3** | **Çift transport açıkken `ack` yankı döngüsü (echo storm)** — Wi-Fi'da gecikme 1.27 saniyeye fırlayıp 5 sn'de 700+ olay üretti. | İlk başarılı Wi-Fi V5 koşusunda `seq 45 → 745` sıçradı, Wi-Fi max gecikmesi `1274.43 ms` ölçüldü; logda köprünün `-> device {"source":"esp32","event":"ack","cmd":"ping"}` gönderdiği yakalandı. | ESP32'nin Wi-Fi üzerinden gönderdiği `ack` mesajı `"cmd"` alanı içeriyordu; açık kalan `serial_bridge.py` yalnızca `if data.get("cmd"):` baktığı için cihazın kendi `ack`'ini USB'den tekrar cihaza yazıp sonsuz yankı döngüsü yarattı. | `serial_bridge.py`'ye `data.get("source") != "esp32"` filtresi ve `# transport = ws` algılandığında normal komutları USB'ye kopyalamayan `device_on_ws` kilidi eklendi. | Tekrar V5 testinde yankı tamamen bitti; Wi-Fi 50/50 ping **medyan 14.98 ms, p95 30.06 ms, max 86.18 ms** oldu. |
| **E-4** | **Windows Güvenlik Duvarı & Ağ Profili engeli** — ESP32 Wi-Fi'a bağlandığı halde WebSocket `[ws] disconnected` döngüsüne girdi. | Firewall kontrolünde `AndroidAP036a` (2.4 GHz) ağının Windows tarafından `Public` (Ortak) sayıldığı ve `python.exe` gelen bağlantılarının engellendiği görüldü. | Windows Güvenlik Duvarı, izin kuralı yoksa TCP 8765 gelen WebSocket bağlantılarını blokluyor. Ayrıca Wi-Fi şifresinin git'e sızmaması gerekiyordu. | Hotspot profili `Private` (Özel) yapıldı, TCP 8765 Private inbound kuralı eklendi; Wi-Fi kimlik bilgileri `.gitignore`'a eklenen `firmware/calibrated_device/wifi_config.h` dosyasına ayrıldı. | Wi-Fi WebSocket 2.25 sn'de bağlandı ve 50/50 ping 0 kayıpla geçti. |

---

## Rapor İçin Kullanılabilir Kısa Özet (İngilizce / Türkçe Not)

- **Donanım yanıt hızı (C8):** Hem USB Serial (**medyan 14.91 ms, p95 16.10 ms, max 25.58 ms**, n = 100) hem yerel 2.4 GHz Wi-Fi WebSocket (**medyan 14.98 ms, p95 30.06 ms, max 86.18 ms**, n = 50) üzerinde tüm ölçümler 100 ms "anlık hissedilme" eşiğinin (Miller, 1968; Nielsen, 1993) altında kaldı.
- **Fiziksel girdi güvenilirliği (V2):** 3 fiziksel butonda toplam 150 basışta **0 çift basış (bounce)** ve köprü kurtarma katmanı sonrası **0 paket kaybı (150/150)** elde edildi.
- **Aktif donanım & canlı yeniden yapılandırma (V4–V5):** ESP32 Silence/Defer durumunu kendi tutuyor, teklifleri donanımda reddediyor (`offer_blocked`), Defer süresini otonom sonlandırıyor (`4.79 s`), canlı ayar değişikliklerini onaylıyor ve görev kesilmeden **USB → Wi-Fi (2.25 s) → USB (0.09 s)** geçişi yapabiliyor.



