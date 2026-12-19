# Uygulama Metrikleri Planı: Hipotezleri Anket Dışında da Desteklemek

> **Tarih:** 1 Aralık 2026 · **Durum:** Uygulandı (1 Aralık 2026). Kod: `demo/app.html`, `analysis/`; protokol v3; testler `tests/`.
> **Aynı gün eklenen tasarım değişikliği:** her koşul artık 3 görevlik bir blok (1 kolay, 1 orta, 1 zor; hocanın önerisi). Metrikler görev başına loglanır, analizde blok başına toplanır (aşağıda §4).
> **Neden:** Hoca: *"Hipotezinizi desteklemek için uygulama tarafından da metrik topluyor olmanız lazım."*
> İlgili dosyalar: `demo/app.html`, `analysis/analyze.py`, `analysis/make_synthetic_log.py`, `docs/EVALUATION_PROTOCOL.md`

---

## 1. Sorun

Ders her kavramın hem **öznel** (anket) hem **nesnel** (log/davranış) ölçümle desteklenmesini istiyor. Bu Week 7'de (slayt 34–36, 48–51: objective vs subjective) ve Week 8'de (slayt 36–39: logging, triangulation) işleniyor. Hocanın Week 7 slaytındaki kaynak da bunu söylüyor: Skulmowski & Rey (2020), *"Subjective cognitive load surveys lead to divergent results for interactive learning media"*.

| Hipotez | Şu anki ölçüm | Uygulama metriği var mı? |
|---|---|---|
| H1 başarı | Testler geçti mi | ✅ |
| H4 süre (C < B) | Saniye | ✅ |
| H2 anlama (C > A) | Açıklama rubriği (iki puanlayıcı) | ⚠️ İnsan puanlıyor, davranış verisi yok |
| H3 özerklik (C > A) | LCQ-6 | ❌ Sadece anket |
| Workload (keşifsel) | Raw TLX | ❌ Sadece anket |
| Usability (keşifsel) | SUS | ❌ Sadece anket |

Şu an `task_end` kaydında yalnızca `outcome`, `seconds`, `runs` ve `hint_levels` var. Editörde ne olduğu hiç loglanmıyor.

---

## 2. Eklenecek metrikler

Hepsi loglardan otomatik hesaplanır; katılımcıya ek soru, ek görev ya da donanım gerekmez. Hepsi **üç koşulda da** ölçülebilir, böylece A/B/C karşılaştırması yapılabilir.

| # | Metrik (log alanı) | Destekler | Tanım | Beklenen yön | Gerekçe |
|---|---|---|---|---|---|
| M1 | **İlk yardıma kadar geçen süre** (`first_help_s`, `first_help_source`) | H3 | `task_start` ile ilk `hint_request` arasındaki saniye. C'de ayrıca kaydedilir: öneriyi kabul mü etti (`offer`), kendisi mi istedi (`self`) | C > A | Help-seeking literatürü yardım istemeden önce geçen süreyi bağımsız çabanın göstergesi olarak kullanıyor (Aleven et al., 2003, 2016) |
| M2 | **Yardımdan sonra kodu değiştirerek yapılan çalıştırmalar** (`edited_runs_after_help`) | H2 + H3 | İlk `hint_shown`'dan sonra, kod bir önceki çalıştırmadan **farklıyken** yapılan `run` sayısı. Değişmeden yapılan çalıştırmalar sayılmaz (HE-9 ile aynı mantık) | C > A | İpucuyla kendisi çalıştı mı, yoksa cevabı alıp bitirdi mi |
| M3 | **Yardımdan yapıştırılan metin** (`copied_from_help_chars`, `pasted_chars`) | H2 + H3 | `#hints` panelinden kopyalanan karakter sayısı ve editöre yapıştırılan karakter sayısı | A > C | Çözümü sahiplenmeme. E3: *"I did not check the error. I just past the answer."* |
| M4 | **Duraksama ve silme oranı** (`pause_s`, `typed_chars`, `deleted_chars`) | Workload | `pause_ratio` = 10 saniye ve üzeri hareketsizlik toplamı / görev süresi. `deletion_ratio` = silinen / (yazılan + yapıştırılan) karakter. Yapıştırma paydaya eklenir; yoksa A'da yapıştırılan tam çözüm eski kodu sildiği için oran şişerdi | B en yüksek | Bilişsel yükün dolaylı göstergesi. Swipe örneğindeki "error rate"in karşılığı |
| M5 *(isteğe bağlı)* | **Etkileşim hataları** (`invalid_actions`) | SUS | Reddedilen eylemler: "Still writing…", "L4 locked", "Start the task first" | Keşifsel | Etkileşimde takılma |

**M3 için uyarı:** A koşulunda tam cevap verildiği için yapıştırma kısmen **tasarım gereği** yüksek çıkar. Bunu tek başına bir bulgu gibi değil, **mekanizma kanıtı** olarak sunun: "A'da anlamanın neden düştüğünü gösteriyor." Jüri sorarsa cevap budur.

**Eşikler veri toplamadan önce sabitlenir:** duraksama eşiği 10 s. Veri görüldükten sonra değiştirilmez.

---

## 3. Analiz planı

1. **Birincil / destekleyici ayrımı.** Her hipotezde anket (veya rubrik) **birincil** ölçümdür, uygulama metriği **destekleyici** ölçümdür. Destekleyici metrikler Holm düzeltmesinde ayrı bir aile olur; böylece birincil testlerin gücü düşmez.
2. **Koşul karşılaştırması.** Her metrik anketlerle aynı yoldan geçer: Shapiro-Wilk, ardından RM-ANOVA ya da Friedman, ardından Holm düzeltmeli ikili karşılaştırmalar ve etki büyüklüğü (protokol §4).
3. **Anket ile davranış ilişkisi.** Repeated-measures correlation kullanılır (rmcorr; Bakdash & Marusich, 2017): aynı kişi içinde anket puanı ile davranış metriği birlikte değişiyor mu? Eşleştirmeler:
   - M1 ile LCQ-6
   - M2 ve M3 ile LCQ-6 ve rubrik puanı
   - M4 ile TLX mental demand ve effort
4. **Rapordaki cümle örneği:**
   > *"Participants reported higher autonomy support in C than in A (LCQ-6, …). Behaviour matched this: after receiving help they made more edited attempts on their own in C (M = …) than in A (M = …), and pasted less help text into their code (…)."*
5. **Anlamsız sonuç** için "no evidence of a difference (p = …)" yazılır, güven aralığı ve etki büyüklüğü verilir. Asla "no difference" denmez.

---

## 4. Yapılanlar (1 Aralık 2026)

**Not:** Editör Monaco değil **CodeMirror 5**. Plandaki `onDidChangeModelContent` / `onDidPaste` yerine `editor.on("change")` kullanıldı. Değişikliğin kaynağı `change.origin` ile ayrılıyor: `"setValue"` = uygulamanın kendisi (görev yükleme, Reset code), sayılmaz; `"paste"` ve `"drop"` = yapıştırma; geri kalan her şey (yazma, silme, undo, cut) = katılımcı düzenlemesi.

### `demo/app.html`
- [x] Görev başında sayaçlar sıfırlanıyor (`S.m = newMetrics()`); duraksama sayacı `task_start` anında başlıyor.
- [x] `trackEdit()`: yazılan, silinen ve yapıştırılan karakterler; programatik değişiklikler yok sayılıyor.
- [x] `#hints` üzerinde `copy` olayı → `copied_from_help_chars`.
- [x] `onRequest()`: ilk yardımda `first_help_s` ve kaynak (`offer` / `self`), `S.offer` temizlenmeden **önce** okunuyor. Hiç yardım yoksa `first_help_s` = görevin süre tavanı, kaynak `none`.
- [x] `runCode()` → `noteRun()`: yardım gösterildikten sonra, kod bir önceki çalıştırmadan farklıysa `edited_runs_after_help++`.
- [x] Reddedilen eylemler (`reject()`): "Still writing…", L4 kilidi, "All help levels…", "already shown / no more help", Defer/Silence bu görevde yok. "Start the task first" sayılmıyor, çünkü görev dışında oluyor. Değişmeyen kod uyarısı da sayılmıyor, çünkü sadece C'de var ve bir politika bildirimi.
- [x] `task_end` kaydına bu alanlar eklendi: `difficulty`, `cap_s`, `first_help_s`, `first_help_source`, `edited_runs_after_help`, `pasted_chars`, `copied_from_help_chars`, `typed_chars`, `deleted_chars`, `pause_s` (görev sonuna kadarki son boşluk dahil), `invalid_actions`.
- [x] Her log kaydına sayısal zaman damgası `t_ms` eklendi (Week 8: "a number, not a date").
- [x] **Gizlilik:** sadece sayılar loglanıyor. *(16 Aralık'ta değişti: kopyalanan/yapıştırılan metin de kaydediliyor, bkz. §9.)*

### `analysis/analyze.py`
- [x] Blok toplama: başarı = 3 görevden çözülenlerin oranı; süre = tavanlı sürelerin toplamı; M1 = ortalama; M2, M3, M5 = toplam; `pause_ratio` = Σduraksama / Σgörev süresi; `deletion_ratio` = Σsilinen / Σ(yazılan + yapıştırılan).
- [x] Destekleyici metrikler (M1–M5) tek bir Holm ailesi; birincil testler ayrı.
- [x] `rmcorr()` ve §3'teki 9 eşleştirme; Holm düzeltmesi bu 9 çift üzerinden.
- [x] Shapiro-Wilk her koşulda ayrı; süre ölçümlerinde log dönüşümü; Cohen's d (dersteki formül) + d_z + yıldızlar.
- [x] H2 testi eklendi (rubrik, blok ortalaması). Daha önce analizde hiç yoktu.

### `analysis/make_synthetic_log.py`
- [x] Katılımcı başına 9 görev, M1–M5 alanları, blok anketleri, sentetik rubrik CSV'si (`--rubric`). Uçtan uca test: `tests/test_analyze.py`.

### `docs/EVALUATION_PROTOCOL.md`
- [x] v3: hipotez tablosuna destekleyici metrik sütunu, §3.1'e M1–M5 satırları, §4'e blok tasarımı, aileler, rmcorr ve pilot kuralı eklendi.

### Pilot (etik onaydan sonra, 2–3 gerçek öğrenci)
- [ ] Yeni alanların loglandığını ve mantıklı değerler verdiğini kontrol et: duraksama sıfır değil, yapıştırma A'da görünüyor, vb.
- [ ] Zorluk etiketlerini kontrol et: çözme oranı kolay > orta > zor olmalı.
- [ ] Pilot verisiyle **etki büyüklüğü tahmin etme**; kişi sayısı bunun için çok az. Pilot katılımcıları ana çalışmaya katılamaz.

---

## 5. Uzman verisiyle ilgili uyarılar

- E01–E03 oturumlarında offer tetiklenip tetiklenmediğini görmek için **bilerek hatalı çalıştırmalar yapıldı.** Bu yüzden uzman loglarındaki çalıştırma sayıları, süreler ve ilk yardıma kadar geçen süre **doğal davranışı yansıtmıyor.** Bu loglar metrik seçmek ya da etki büyüklüğü tahmin etmek için kullanılmaz. Sadece kullanılabilirlik bulguları (HE-1…HE-10) ve loglama altyapısının çalıştığını test etmek için kullanılır.
- Bu durum **H4 (süre)** için de geçerli: uzmanlarda C'nin yavaş görünmesi bu denemelerden kaynaklanıyor olabilir. H4 hakkında uzman verisiyle karar verilmemeli.
- `participant_results/experts/expter02.json` dosyasında E01'in kayıtları da var. Analizde E01 iki kez sayılmamalı.
- PP2'de söylenecek cümle: *"Expert sessions included deliberate failing runs to test the offer policy, so their behavioural numbers are not effect estimates."*

---

## 6. Değerlendirilip elenen seçenekler (jüri sorarsa)

| Seçenek | Ne | Neden şimdilik yok |
|---|---|---|
| Detection Response Task (ISO 17488), titreşimli | Rastgele uyarana (3–5 s'de bir) butona basma süresiyle bilişsel yük ölçümü | Görev başına ~150 kesinti; projenin "gereksiz kesintiyi azalt" fikriyle çelişiyor. Vücuda motor takmak ve ayrı bir tepki butonu gerekiyor. Ana görev ikiye bölündüğü için H1 ve H4 de etkilenir |
| DRT, ışıklı (LED) | Aynı yöntem, LED uyaranıyla | Tepki süresi bakış yönüne bağlı. Koşullar farklı miktarda okuma gerektirdiği için ölçüm karışık olur |
| ISA (Instantaneous Self-Assessment; Tattersall & Foord, 1996) | ~2 dakikada bir cihazın sinyaliyle 1–5 anlık yük puanı | Hâlâ öz bildirim; ek tuş takımı gerekir. **Hoca görev içi workload isterse ilk yedek seçenek** |

---

## 7. PP2 için tek cümle

> *"Each hypothesis is backed by a validated questionnaire (primary) and an app-logged behavioural metric (supporting), e.g. LCQ-6 + time to first help and edited attempts after help; we relate them with repeated-measures correlation."*

---

## 8. Doğrulanacak kaynaklar (kullanmadan önce Google Scholar'dan kontrol edin)

- Aleven, V., Stahl, E., Schworm, S., Fischer, F., & Wallace, R. (2003). Help seeking and help design in interactive learning environments. *Review of Educational Research, 73*(3). *(protokolde zaten var)*
- Aleven, V., Roll, I., McLaren, B. M., & Koedinger, K. R. (2016). Help helps, but only so much. *IJAIED, 26*. *(protokolde zaten var)*
- Baker, R. S., Corbett, A. T., Koedinger, K. R., & Wagner, A. Z. (2004). Off-task behavior in the cognitive tutor classroom: When students "game the system". *CHI 2004*.
- Bakdash, J. Z., & Marusich, L. R. (2017). Repeated measures correlation. *Frontiers in Psychology, 8*, 456.
- Skulmowski, A., & Rey, G. D. (2020). Subjective cognitive load surveys lead to divergent results for interactive learning media. *Human Behavior and Emerging Technologies, 2*(2), 149–157. *(hocanın Week 7 slaytında)*
- Tattersall, A. J., & Foord, P. S. (1996). An experimental evaluation of instantaneous self-assessment as a measure of workload. *Ergonomics, 39*(5). *(sadece elenen seçenekler için)*
- ISO 17488:2016. Detection-response task (DRT) for assessing attentional effects of cognitive load in driving. *(sadece elenen seçenekler için)*

---

## 9. Etkinlik kaydı ve M6 (16 Aralık 2026, veri toplamadan önce eklendi)

Görev sürerken (`task_start` ile `task_end` arasında) uygulama şunları da kaydeder. `task_s` = görevin kaçıncı saniyesi.

| Soru | Kayıt | Alanlar |
|---|---|---|
| Neye, ne zaman tıkladı? | `click` | `target`, `label`, `area`, `task_s` |
| Neyi kopyaladı / yapıştırdı? | `clipboard` | `action`, `area`, `text`, `chars`, `task_s`; yapıştırmada `source`: `help`, `editor`, `task`… ya da `outside` (uygulama dışından, örneğin ChatGPT) |
| Ne kadar süre başka pencereye geçti? | `window_away` | `seconds`, `task_s` |
| Kaç kere hatalı çalıştırdı, kaçıncıda çözdü? | `task_end` | `runs`, `failed_runs`, `attempts_to_solve` (çözülmediyse boş) |
| Görev toplamları | `task_end` | `seconds`, `clicks`, `away_s`, `pasted_from_outside_chars` |

Her çalıştırmanın kodu ve test sonuçları zaten `run` kaydında; cihaz ve klavye basışları `button` kaydında.

- **İstatistik:** sadece `failed_runs` (M6, blok toplamı) test edilir; destekleyici Holm ailesine eklendi. Tıklama, pencere dışı süre ve dışarıdan yapıştırma **betimseldir**. Çok sayıda metriği test edip anlamlı çıkanı seçmek (p-hacking) yasak: test listesi veri toplamadan önce sabittir.
- **Görev tablosu:** `python analysis/analyze.py LOG.json --tasks tasks.csv` her katılımcı ve görev için bir satır yazar (Excel'de açılır).
- **Gizlilik:** kopyalanan ve yapıştırılan metin artık kaydediliyor (en fazla 4000 karakter); consent formunda yazmalı. Ekran videosu ya da ekran görüntüsü alınmaz.
- Testler: `tests/test_app_activity.test.mjs`, `tests/test_analyze.py`, gerçek fare/klavye ile `tests/browser_smoke.mjs`.

---

## 10. Kod sorusu: H2'nin uygulamada puanlanan ana ölçümü (16 Aralık 2026, ana çalışmadan önce)

Hocanın isteği: anlamayı da uygulama ölçsün. M2 ve M3 davranışı gösterir, anlamayı doğrudan göstermez.

- **Akış:** görev → açıklama → **kod sorusu** → (blok sonunda) anketler. Açıklama önce gelir ki ekrandaki kod onu etkilemesin.
- **Soru:** "Bu orijinal kod şu çağrı için ne döndürür?" 4 seçenek + "I am not sure" (yanlış sayılır). Doğru cevap hatalı kodun sonucudur; kodun vermesi gereken sonuç da seçeneklerdedir.
- **Kayıt:** `code_check`: `call`, `options`, `answer`, `key`, `correct` (0/1), `seconds`.
- **Analiz:** koşul başına 3 sorudan doğru oranı = H2'nin birincil ölçümü. Açıklama rubriği destekleyici aileye geçti.
- **Pilotta bakılacak:** herkesin bildiği ya da kimsenin bilemediği soru var mı? Soru değişecekse ana çalışmadan (P03) önce değişir.
