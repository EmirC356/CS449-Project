# Demo taşınabilirliği: otomatik port + LLM'siz yedek ipucu (kısa tasarım)

Tarih: 1 Aralık 2026 · Sunum (MVP / PP2): 3 Aralık 2026

## Amaç ve neden

Sunumda jüri cihazı **başka bir bilgisayara** taktırıp denetebilir. O bilgisayarda:

1. COM numarası bilinmeden cihaz çalışmalı (port otomatik).
2. Ollama / `gpt-oss:20b` büyük ihtimalle yok; canlı demo (**Free demo → C · Calibrated → bir görev**, konuşma metninde T1) yine de ipucu göstermeli.

**Başarı:** Yabancı bir Windows bilgisayarda `start_demo.bat` çift tık → cihaz bağlanır → C koşulunda T1'de dial, Run (fail), teklif (LED + titreşim), Request ile L1→L4 ipuçları görünür; LLM olmasa da.

**Anti-hedef:** Study modundaki veriye önceden yazılmış ipucu karışması (çalışma verisini bozar). Yedek ipucu yalnızca Free demo'da.

## Yaklaşımlar

| Yaklaşım | Artı / eksi | Karar |
|---|---|---|
| Bridge portu USB kimliğinden bulur + tek tık `.bat` | Uygulamaya dokunmaz, küçük, test edilebilir | **Seçildi** |
| Web Serial (tarayıcı doğrudan ESP32'ye bağlanır, bridge yok) | Python gereksinimi azalır ama sunumdan 2 gün önce `app.html`'de büyük değişiklik | Elendi |
| Wi-Fi | Firmware'de laptop IP'si sabit → başka bilgisayarda yeniden flash | Elendi |
| Yedek ipucu: demoyu T0 ile yap | Kod yok ama konuşma metni değişir, görev çok basit | Elendi |
| Yedek ipucu: yalnızca demo görevi (T1), yalnızca Free demo | Konuşma metni aynen kalır, study verisi temiz | **Seçildi** |
| Yedek ipucu: 9 görevin hepsi | 36 ipucu + ekip denetimi; 10. hafta "frozen ladder" işi | Kapsam dışı |

## Tasarım

### 1. `demo/serial_bridge.py`
- Argümansız çalışınca portu kendi bulur: CP210x (`10C4:EA60`) önce; yoksa yaygın ESP32 USB çipleri (CH340 `1A86:7523`/`1A86:55D4`, ESP32 yerleşik USB `303A:*`). Tek aday → onu kullanır; birden fazla → ilkini kullanır ve listeyi yazar; hiç yok → bekler, birkaç saniyede bir tekrar bakar ("ESP32 bulunamadı: kablo veri kablosu mu, Serial Monitor kapalı mı?").
- `python demo/serial_bridge.py COM11` gibi elle port vermek çalışmaya devam eder.
- Kablo çıkarılınca çökmez: bekler, cihazı (başka porttan da olsa) yeniden bulur, bağlanır, `transport serial` + `set dial 1` tekrar gönderir.
- `server.py` henüz açık değilse onu da bekler (bağlantıyı tekrar dener).
- Mevcut davranış (JSON kurtarma, yankı kilidi) aynen korunur.

### 2. `demo/start_demo.bat`
- Python yoksa: açık bir mesaj + python.org linki, durur.
- `websockets` / `pyserial` eksikse kurar.
- `server.py` ve `serial_bridge.py`'yi ayrı pencerelerde başlatır, tarayıcıda `http://localhost:8765/` açar.
- Ollama'yı başlatmaz (gerekmez; yedek ipucu var).

### 3. `demo/app.html`: yedek ipucu
- T1'e `fallback: {1..4}` önceden yazılmış ipuçları eklenir (T0'daki `canned` ile aynı biçim).
- `generateHint`: **Free demo** modunda ve görevin `fallback`'i varsa, LLM hazır değilse ya da LLM isteği hata verirse bu ipucu aynı "akış" animasyonuyla gösterilir.
- Study modunda davranış değişmez ("Help is not available…").
- Log: `hint_request` / `hint_shown` içinde `model: "fallback"`.
- İpucu kartında küçük bir etiket: *"pre-written (LLM offline)"*. Jüriye canlı LLM gibi sunulmasın diye. (Claude'un kararı; istenirse kaldırılır.)

### T1 yedek ipucu taslakları (ekipten biri doğrulamalı)
Hata: döngü bittiğinde hâlâ devam eden son artış serisi `best` ile karşılaştırılmıyor; doğru dönüş `max(best, current)`.

- **L1:** "Look at the last line of longest_rise(), the one that returns the answer after the loop."
- **L2:** "When you keep a running best while scanning a list, the last group still needs one final check after the loop, because nothing after it triggers the update."
- **L3:** "`best` is only updated in the `else` branch, when a run is broken. If the longest run reaches the end of the list (like 1, 2, 3 in [5, 1, 2, 3]), the loop ends before `best` sees it, so the old value is returned. Compare `current` with `best` once more before returning."
- **L4:** tam kod, `return max(best, current)` ile + "With `max(best, current)` the run that is still open when the loop ends is counted too."

## Kapsam dışı
Başka bilgisayarda LLM çalıştırmak, Wi-Fi, firmware değişikliği (flash gerekmez), `.exe` paketleme, diğer 8 görev için yedek ipucu.

## Varsayımlar
Hedef bilgisayar Windows; Python kurulu ya da kurulabilir; internet var (Pyodide CDN'den yükleniyor).

## Test
- Port seçme mantığı: sahte port listeleriyle pytest.
- Yedek ipucu: `tests/app_harness.mjs` ile node testi (demo + LLM yok → fallback metni, `model: "fallback"`; study + LLM yok → `hint_unavailable`).
- Mevcut testler (`node --test tests/`, `pytest tests/`) geçmeli.
- Gerçek cihaz: argümansız başlat, kabloyu çıkar → başka USB girişine tak → tuş basışları uygulamaya ulaşıyor mu.
