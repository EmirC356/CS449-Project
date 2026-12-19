# PP2: Slayt 3, 4, 8 Konuşma Metni ve Soru-Cevap Hazırlığı

> **Sunum:** 3 Aralık 2026 · `unrelated_material/docs/PP2_Calibrated_AI_Feedback.pptx`
> **Senin süren:** yaklaşık 3,5 dk (slayt 3 ≈ 2 dk, slayt 4 ≈ 40 sn, slayt 8 ≈ 60 sn)
> **Kaynak:** Metinler slaytlardaki konuşmacı notlarından (en güncel sürüm) alındı. Slaytlardaki her iddia kodda ve belgelerde kontrol edildi. Kontrolde düzeltilmesi gereken bir ifade çıktı, o yer **⚠** ile işaretli.
>
> Konuşma ve cevap cümleleri İngilizce (sunumun dili). Açıklamalar Türkçe.

---

## 0. Demodan önce kontrol listesi (sunumdan 10 dk önce)

1. `demo/start_demo.bat` dosyasına çift tıkla. İki pencere açılır (Relay ve USB bridge), ikisi de açık kalsın.
   Elle başlatmak istersen: `set PYTHONIOENCODING=utf-8`, sonra `python demo/server.py` ve ayrı pencerede `python demo/serial_bridge.py`.
2. **Ollama açık olsun** (`ollama serve`, model `gpt-oss:20b`). İlk ipucu modeli belleğe yüklediği için yavaş gelir. Sunumdan önce bir kez ipucu üret, model ısınsın.
3. Tarayıcıda http://localhost:8765/ adresini aç. **Free demo** seç, üst çubuktan **Task = T1**, **Condition = C**.
4. Kutu USB'ye takılı olsun. Sağ üstteki çipte **"ESP32 ✓"** yazmalı.
5. **Demo başlamadan "Restart task"a bas.** Sarı ışık ve titreşimli ilk teklif (L1) yalnızca görevdeki *ilk* başarısız çalıştırmada gelir (`demo/app.html:1230`). Daha önce Run'a bastıysan teklif gelmez.
6. **Kadranı bir kez 4'e çevir, sonra 2'ye geri getir.** Cihaz güven değerini yalnızca kadran *değişince* gönderir (`calibrated_device.ino:446`). Sayfa açılmadan önce kadran zaten 2'deyse uygulama bunu bilmiyor olabilir. Ekranın en altındaki gri politika satırında `confidence 2` yazdığını kontrol et.
7. Yedek video ayrı bir sekmede açık dursun.
8. Ollama çökerse panik yok: Free demo'da T1 için önceden yazılmış ipuçları otomatik devreye girer (`demo/app.html:500`).

**Demoyu yapan iki kişiye not:** Request'e her bastıktan sonra ipucunun yazılmasının bitmesini bekleyin (yaklaşık 3 sn). Yazma sürerken yeni basış reddedilir ("Still writing the current hint…").

---

## 1. Slayt 3: Live Demo (~2 dk)

Biri kutuda, biri ekranda. Metni okuma, yaparak göster.

**Açılış (10 sn)**
> "Now let's see it working. This is Condition C, our calibrated mode, with task T1: the function should return the length of the longest rising run in a list. The code has exactly one bug."

**Adım 1: Rate & run (20 sn).** *[Kadranı 2'ye çevir → ekranda Run'a bas]*
> "I turn the confidence dial to 2: I'm not very sure. I run the code, and two of the four tests fail. Because my confidence is low and my first run failed, the tutor offers help: the box glows yellow and vibrates, so I don't have to look away from the code."

**Adım 2: Ask for help (35 sn).** *[Yeşil Request; ipucu bitince tekrar, sonra bir kez daha]*
> "Green Request. Level 1 only tells me *where* to look. Again: level 2 names the *concept*, in general terms. Again: level 3 says what is wrong and why, but not the exact fix. The full fix, level 4, stays locked until I run my code once more, so the student always takes the last step."

**Adım 3: Block offers (25 sn).** *[Kırmızı Defer → LED sönük yeşil; sonra siyah Silence → LED mavi]*
> "Red Defer means 'not now': the LED turns dim green and offers pause for two minutes. Black Silence turns offers off completely: blue. This state lives on the ESP32 itself; the app follows the device. From now on no offer reaches me, no light and no vibration, but Request still works whenever *I* want help."

> **⚠ Düzeltme:** Slayttaki not "the box refuses it, `offer_blocked` appears in the log" diyor. **Normal demo akışında bu olmaz.** Silence açıkken uygulama teklifi cihaza hiç göndermez ve logda `offer_suppressed (reason: silenced)` görünür (`demo/app.html:1202`). Cihazın teklifi kendisinin reddetmesi (`offer_blocked`) ikinci bir güvenlik katmanı. Sadece uygulama ile cihaz arasında durum farkı olduğunda devreye girer (örneğin bağlantı koptuğunda). Bunu V4'te doğrudan cihaza teklif göndererek test ettik (9/9). Logda `offer_blocked` aramaya kalkma. Sorulursa şöyle de:
> *"The app already knows the device is silenced, so it doesn't even send the offer. If an offer reaches the device anyway, for example after a reconnect, the ESP32 refuses it itself. We tested that directly on the board in V4, nine out of nine."*

**Adım 4: Change it live (20 sn)**
> "And if you'd like to change the device's behaviour right now, we can: the vibration pattern, the Defer length, or the connection, without restarting the task."

En güvenli seçenekler: **Settings → Device → Haptic pattern / Defer length → Send**. Ya da kutuda **DEFER + SILENCE'ı 2 sn basılı tut**, sonraki titreşim desenine geçer ve mor yanar. Hoca "Wi-Fi'a geç, kabloyu çıkar" derse adımlar 3b bölümünde.

**Kapanış (10 sn)**
> "Implemented: the three conditions, three tasks per condition, live hints and the device. Still in development: the reviewed, frozen hints we will use in the study."

### T1'deki hata (sorulursa)
Satır `return best` olmalıyken `return max(best, current)` olması gerekiyor. `best` sadece `else` dalında güncelleniyor, yani listenin **sonuna kadar süren** artan seri hiç sayılmıyor. `[5,1,2,3]` için 3 yerine 1 döner, `[4,6,8,10]` için 4 yerine 1 döner. Bu yüzden 4 testten 2'si kalıyor.

---

## 2. Slayt 4: Verification (~40 sn)

> "We measured instead of assuming. The median round trip over USB is 14.9 milliseconds, and all 150 measured trips, 100 over USB and 50 over Wi-Fi, stayed under the 100-millisecond limit for an instant response. 150 of 150 button presses arrived, with no double presses. The device blocked offers correctly in 9 of 9 state steps, and switching from USB to Wi-Fi in the middle of a task took 2.25 seconds without a reset. V3: the first two experts found the vibration weak through the case, so we made the burst longer, four times 450 milliseconds; the third expert felt it clearly."

### Bilmen gereken sayılar (`docs/VERIFICATION_RESULTS.md`)

| Test | Sonuç | Detay |
|---|---|---|
| V1 USB | medyan **14.91 ms** | p95 16.10 · max 25.58 · 100/100 ping |
| V1 Wi-Fi | medyan **14.98 ms** | p95 30.06 · max 86.18 · 50/50 ping |
| V2 | **150/150** | butonu başına 50 basış · en kısa aralık 316 ms · firmware debounce 30 ms (`calibrated_device.ino:77`) |
| V3 | **Hissedildi** | E1 ve E2 zayıf buldu → burst 4×220 ms'den **4×450 ms açık / 90 ms kapalı** desene çıkarıldı (`calibrated_device.ino:196`) → E3 net hissetti |
| V4 | **9/9** | silenced/deferred iken red · defer cihazda kendi kendine bitti (4.79 s) · canlı ayar onayı · 17 olayda kesintisiz `seq` |
| V5 | **2.25 s / 0.09 s** | USB → Wi-Fi / Wi-Fi → USB · reset yok · `seq 5 → 84` kesintisiz |

### 14.9 ms tam olarak neyi ölçüyor?
`analysis/verify_hardware.py`, laptoptan bir `ping` gönderir. Yol şöyle: `server.py` → `serial_bridge.py` → USB → ESP32 → ESP32'nin `ack` cevabı aynı yoldan geri. Bu süre **cihaz bağlantısının gidiş-dönüşü**. LLM'in ipucu üretme süresini (~3 s) ve tarayıcının ekrana çizme süresini **içermez**.

### Testlerin yakaladığı gerçek hatalar (iyi bir cevap malzemesi)
- **E-1: Windows'un USB sürücüsü (CP210x) satır başındaki baytları ara sıra bozuyordu.** V2'de 1 basış kayboldu (`seq 387`). Çözüm: `serial_bridge.py:70` içindeki `extract_json_event()` bozuk satırı kurtarıyor. Tekrar testte 50/50.
- **E-2: Wi-Fi açılırken ESP32 voltaj düşüşü yüzünden kendini resetliyordu (brownout).** Çözüm: verici gücü düşürüldü ve kısa koruma eklendi (`calibrated_device.ino:318` civarı, `startWifi`).
- **E-3: Köprü, ESP32'nin kendi `ack` mesajlarını cihaza geri yazıyordu ve sonsuz bir yankı döngüsü oluşuyordu.** Wi-Fi p95 131.9 ms'ye çıkmıştı. Köprüye `source != "esp32"` filtresi eklendi, p95 30.06 ms'ye indi.

---

## 3. Slayt 8: Design Iteration (~60 sn)

> "Since PP1, the breadboard became a 3D-printed box, the wireframes a working IDE, our own autonomy items were replaced by the validated LCQ-6 scale, and the app now logs behaviour metrics, not only surveys. Every change follows the same rule: problem, log evidence, change, re-check.
>
> Two examples. E1 needed 58 seconds to find the Continue button, so it now sits inside the test results, where the eyes already are, and onboarding dropped from 2 minutes 17 seconds to about one minute.
>
> In the event log we saw that clicking Run with unchanged code still counted toward help, 38 of 39 runs in one task, so you could get help just by clicking. Now only edited runs count. Offers also stayed silent at confidence 4 or 5 although the code kept failing, 11 offers suppressed in 36 failed runs. Now, after 6 failed edited attempts, the tutor offers help anyway, but Silence and Defer are always respected.
>
> The last row came from our instructor: with one task per condition, task difficulty was mixed up with the condition, and T3 was much harder for all three experts. Now every condition gets one easy, one medium and one hard task."

> **⚠ Dikkat (HE-9):** Uzman oturumlarında ekip, tekliflerin çalışıp çalışmadığını görmek için **bazen bilerek** yanlış kod çalıştırdı. 38 çalıştırmanın ne kadarının E3'ten, ne kadarının bu testten geldiğinden emin değilsen "E3 pressed Run 38 times" deme. Bunun yerine **"the log showed…"** de. Önemli olan bulgunun kendisi: politika, tıklayarak kandırılabiliyordu. Literatürde buna "gaming the system" deniyor (Baker et al., 2004; kaynakça slaytında var).

### Her satırın kodda karşılığı (hoca "göster" derse)

| Satır | Değişiklik | Nerede |
|---|---|---|
| HE-1 | Ekran renkleri = fiziksel butonlar (yeşil / kırmızı / siyah) | `demo/app.html` içinde `.dot r/d/s` ve offer banner (`app.html:1827`) |
| HE-2 | "Continue" sonuçların içinde, yeşil | `ready-cta`: `app.html:140`, `app.html:1950` |
| HE-3 | 3 adımlı başlangıç | görev öncesi pencere: `app.html:318–339` |
| HE-4 / 10 | Güven 4–5'te 6 başarısız düzenlemeden sonra teklif | `STUCK_ATTEMPTS = 6`: `app.html:626` · kural: `app.html:1242` |
| HE-9 | Değişmemiş kod sayılmaz | `app.html:1209–1216` (`unchanged_code_run_ignored`) |
| HE-7 | Kadran yönü ters çevrildi | `calibrated_device.ino:450`: `4095 - analogRead(POT)` |
| HE-5 / 8 | Daha uzun titreşim | `calibrated_device.ino:196` (burst), `vibMs = 600` (`:85`) |
| Hoca | Her koşulda kolay / orta / zor | `SETS`: `app.html:612` · süreler 5/7/10 dk: `app.html:613` |

**HE-9'u canlı kanıtlamanın en kolay yolu:** Kodu değiştirmeden Run'a iki kez bas. Ekranda "Same code as your last run… this run does not count toward help offers" yazar.

**"16 iterasyon" nasıl sayılıyor:** Uzmanlardan 9 (HE-1, 2, 3, 4, 6, 7, 8, 9, 10) + kendi donanım testlerimizden 7 (I-1, I-2, I-3, E-1, E-2, E-3, E-4) = 16. Hocanın önerisi bunlara ek; pilotta kontrol edilecek.

---

## 3b. Hoca "cihazı çıkar, Wi-Fi'a geç" derse

Firmware artık bağlantı seçimini kaydediyor. Wi-Fi'a geçirilen cihaz USB'den çıkarılıp powerbanka ya da başka bir laptopa takılınca yine Wi-Fi ile bağlanır.

**Bir kez, sunumdan önce (evde)**
1. **Yeni firmware'i yükle.** Cihazı USB ile tak. `start_demo.bat` pencereleri kapalı olsun, köprü portu meşgul eder. Arduino IDE'de `firmware/calibrated_device` → kart: *ESP32 Dev Module* → Upload. Ya da komut satırından (`COMx` yerine cihazın portu):
   `arduino-cli compile --upload -p COMx --fqbn esp32:esp32:esp32 firmware/calibrated_device`
2. Telefonda hotspotu aç: ad `AndroidAP036a`, bant **2.4 GHz**. ESP32 5 GHz ağları göremez.
3. Laptopu hotspota bağla → `ipconfig` → Wi-Fi IPv4 adresi. `wifi_config.h`'deki `SERVER_IP` (şu an `10.243.137.146`) farklıysa düzelt ve firmware'i yeniden yükle.
4. Windows: Ayarlar → Ağ ve İnternet → Wi-Fi → `AndroidAP036a` → Ağ profili: **Özel (Private)**. `server.py` ilk çalıştığında izin sorarsa **Özel ağlar** kutusunu işaretle.
5. Aşağıdaki sınıf adımlarını evde bir kez baştan sona dene.

**Sınıfta**
1. Laptopu baştan hotspota bağla, Ethernet kablosu varsa çıkar, `ipconfig` ile IP'nin aynı olduğunu kontrol et. **Hotspotu kapatıp açma**, IP değişebilir.
2. `start_demo.bat` → demo normal şekilde USB ile.
3. Hoca isteyince: **Settings → Device → Transport: Wi-Fi → Send.** Birkaç saniye içinde sağ üstte yine "ESP32 ✓" yazmalı ve LED kırmızı yanıp sönmemeli.
4. **Cihazı USB'den çıkar, powerbanka ya da başka bir laptopa tak.** Cihaz baştan açılır ve birkaç saniye içinde Wi-Fi ile tekrar bağlanır. Uygulamayı yeniden başlatma.

> "Now I switch the connection to Wi-Fi from the settings, and unplug the cable. The device remembers its connection, so on a power bank it reconnects wirelessly in a few seconds, and everything keeps working."

**2 Aralık'ta bulunan ve düzeltilen sorun (slayt 8 için de iyi bir örnek)**
Wi-Fi açılırken radyonun çektiği ani akım, kutunun USB beslemesini voltaj düşüşü eşiğinin altına indiriyordu (brownout) ve cihaz döngü hâlinde resetleniyordu. Kanıt: koruma açıkken her Wi-Fi açılışında `Brownout detector was triggered`.
- **Önce:** Wi-Fi kayıtlıyken 6 açılıştan 1'i bağlanıyordu. Canlı geçiş 3 denemede 5, 1 ve 0 kez resetlendi.
- **Düzeltme:** Radyo açılırken işlemci 80 MHz'de çalışıyor (`calibrated_device.ino:327`). Tek başına koruma kapatma 1/6, tek başına 80 MHz 2/6 verdi; ikisi birlikte 6/6.
- **Sonra:** 12 açılıştan 11'i bağlandı (4,4–7,2 sn; biri 20 sn içinde bağlanmadı ama çökmedi). Canlı geçiş 3/3. Hiç reset yok.

> "When we tested Wi-Fi start on the boxed device, the radio's current spike pulled the supply below the brownout threshold and the ESP32 kept resetting. Running the CPU at 80 MHz while the radio starts fixed it: 11 of 12 cold boots and 3 of 3 live switches connected, without a single reset. The real fix is a capacitor or a separate supply in enclosure v2."

**⚠ Bilmen gerekenler**
- **Powerbank ile bu akşam bir kez dene.** Testlerin hepsi laptopun USB gücüyle yapıldı. Powerbankın gücü daha zayıfsa sonuç farklı olabilir. LED düzensiz beyaz/yeşil yanıp sönüyorsa cihaz yine resetleniyor demektir; o zaman güç için başka bir laptop kullan.
- **Wi-Fi bağlanmazsa** (LED 2 saniyede bir kırmızı yanıp söner): cihazı sunum yapan laptopa geri tak. Köprü portu açınca cihaza `transport serial` gönderiyor (`serial_bridge.py:165`), cihaz kendiliğinden USB'ye döner ve demo devam eder.
- Aynı sebeple **Wi-Fi'dayken cihazı güç için sunum yapan laptopa takma**, köprü onu USB'ye geri çeker.
- Kabloyu çıkarınca cihaz yeniden başlar: **Silence ve Defer sıfırlanır.** Bu normal. "Durum korunur" deme.
- Bazı powerbanklar az akım çekilince kendini kapatır. Cihaz bir süre sonra kararırsa sebep bu.
- Demodan sonra cihaz Wi-Fi modunda kayıtlı kalır. Bir dahaki USB kullanımında `start_demo.bat` çalışan laptopa takman yeterli.

**"What if Wi-Fi drops in the middle of a task?"**
> "The device retries every two seconds. If Wi-Fi doesn't come back, we plug it into the laptop and the bridge switches it back to USB within a few seconds, without restarting the task."

---

## 4. Olası sorular ve kısa cevaplar

### Slayt 3 (demo)
**"What if the AI gives away the answer at level 1?"**
> "That's a known limitation of live generation: the 20B local model sometimes says too much at L1 or L2. The level rules are in the prompt, but for the study we will use reviewed, frozen hints, so participants never see live-generated text."
(Kurallar: `LEVEL_RULES`, `app.html:690`)

**"Why is level 4 locked?"**
> "So the student tries once more after the targeted hint. Otherwise they could jump straight to the answer, which is Condition A."
(`app.html:1329`)

**"Why does the tutor offer help at confidence 2 but not at 4?"**
> "At 4 or 5 the learner says they're confident, so offers pause. But self-report can be wrong, so after 6 failed edited attempts it offers anyway. Request always works."
(`offersBlocked`: `app.html:1177`)

**"What does the device do that on-screen buttons can't?"**
> "Three things: eyes-free cues, light and vibration while the eyes stay on the code (Brewster & Brown, 2004); it owns the help state and refuses interruptions (McFarlane, 2002); and a physical dial for confidence."

**"What happens if the cable comes out?"**
> "The bridge waits for the port and reconnects by itself. The device keeps its Silence and Defer state, sends a hello, and the app adopts it."
(`serial_bridge.py:144`, `app.html:1080`)

**"Which model, and is student code sent anywhere?"**
> "A local model, gpt-oss 20B through Ollama, about 3 seconds per hint. It runs on the laptop, so no code leaves the machine."

### Slayt 4 (doğrulama)
**"Is 14.9 ms the time until the hint appears?"**
> "No. It's the device round trip: laptop to ESP32 and back. Generating a hint takes about 3 seconds. 'Real time' here means the device reacts and keeps its state instantly."

**"Why 100 ms and why p95?"**
> "Under about 100 ms a response feels instantaneous (Miller, 1968; Nielsen, 1993). Our pre-set target was p95 under 200 ms. We look at the 95th percentile because users notice the slow cases, not the average."

**"Is one expert enough for V3?"**
> "No. It's a signal, not proof. The protocol's V3 test, 5 pilot users identifying the offers with their eyes on the code, is still to be done in the pilot."

> **⚠ V3'te zayıf nokta:** Varsayılan `burst` desen **her seviyede aynı** 4 darbeyi veriyor, yani seviyeyi dokunuşla kodlamıyor. Seviyeyi kodlayan desen `pulses` (L1 = 1 darbe … L4 = 4 darbe), ama kutunun içinden zayıf kalıyordu. Sorulursa:
> *"We traded level encoding for noticeability: the level pulses were too weak through the case, so the default is a strong burst that says 'an offer is waiting', and the level is shown on screen. The pulses pattern is still selectable live."*
> Ayrıca slayttaki "Targets were fixed before testing" ifadesi V1, V2, V4 ve V5 için doğru. V3'ün hedefi protokolde farklıydı (seviyeyi tanıma, ≥ %90). V3'ü "önceden sabitlendi" diye savunma.

**"How did you detect double presses?"**
> "Every event has a sequence number. We pressed each button 50 times and checked for exactly 50 events and no two within 100 ms. The shortest gap was 316 ms."

### Slayt 8 (iterasyon)
**"Are these improvements proven?"**
> "They are re-checked, not proven. The next expert or a replay of the log confirmed each fix, but these are single evaluators. The pilot with students will check them properly."
(Örneğin 2:17 → 62 s, farklı iki kişiden ölçüldü, n = 1. Kontrollü bir karşılaştırma değil.)

**"Why 6 attempts?"**
> "It's a design choice, not derived from data. It's one constant in the code, and the pilot will tell us if it's too early or too late."
(Dürüst cevap bu. Gerekçe uydurma.)

**"Doesn't offering help at confidence 5 hurt autonomy?"**
> "It's only an *offer*: nothing is shown until the learner presses Request, and Silence and Defer are never overridden."
(Kodda yalnızca `high_confidence` engeli aşılabiliyor: `app.html:1201`)

**"Why keep T3 if it's so hard?"**
> "It's now the hard task, and every condition gets one easy, one medium and one hard task, so difficulty no longer favours one condition. Our difficulty labels are still an estimate; the pilot checks the solve rates."

---

## 5. Hoca "şunu değiştir" derse

`app.html` değişiklikleri için sunucuyu yeniden başlatmak gerekmez. Kaydet ve tarayıcıda **F5** yap: `server.py` dosyayı her istekte yeniden okuyor (`server.py:60`, `no-store`). F5 açık görevi sıfırlar; Free demo'da görevi tekrar seç.
Firmware değişiklikleri Arduino IDE'den yeniden yükleme ister (~1 dk). Derste mümkünse **canlı ayarları** öner.

| İstek | Kod yazmadan (canlı) | Kodda nerede |
|---|---|---|
| Defer süresi | Settings → Device → Defer length → Send | firmware `deferS = 120` (`calibrated_device.ino:88`) · uygulama `DEFER_MS` (`app.html:658`) |
| Titreşim deseni / süresi / şiddeti | Settings → Device · ya da kutuda DEFER + SILENCE 2 sn basılı | `vibrateLevel` (`calibrated_device.ino:192`) |
| LED parlaklığı | Settings → Device | `updateLed` (`calibrated_device.ino:217`) |
| LED renkleri | yok | `calibrated_device.ino:222` (sarı), `:225` (mavi), `:226` (yeşil). Yeniden yükleme gerekir |
| USB ↔ Wi-Fi | Settings → Device → Transport | hotspot ve `wifi_config.h` gerekir |
| "6 yerine 3 denemede teklif gelsin" | yok | `STUCK_ATTEMPTS` (`app.html:626`) → F5 |
| "Aynı sonuç 3 yerine 2 kez yetsin" | yok | `S.streak >= 3` (`app.html:1233`). Metinler de "3" diyor: `app.html:633` ve `app.html:1919` |
| "Güven eşiği 4 değil 5 olsun" | yok | `app.html:1181` ve `app.html:1242` |
| "L4 kilidi olmasın" | yok | `app.html:1329` (ayrıca `:1235`, `:1244`) |
| "İpucu seviyelerini değiştir" | yok | `LEVEL_RULES` (`app.html:690`) |
| Kadran yönü | yok | `calibrated_device.ino:450` |

Değişiklikten sonra testler hâlâ geçiyor mu diye göstermek istersen (~10 sn):
```
node --test tests/*.test.mjs
python -m pytest -q tests
```
