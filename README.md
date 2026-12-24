# Baro İlan Takibi

Konya Barosu'nun herkese açık ilan tahtasını günde bir kez okuyan ve yalnızca işveren
ilanlarını (bir avukatın ya da hukuk bürosunun eleman aradığı ilanları) bildiren bir betik.
İlanları bilgisayarda yerel olarak çalışan bir yapay zeka modeli değerlendirir. Bildirim üç
yere gider: kısa bir masaüstü bildirimi, isteğe bağlı bir kayıt dosyası ve kendi numaranıza
gönderilen bir WhatsApp mesajı.

Bu proje Konya Barosu ile bağlantılı değildir ve baronun resmî bir aracı değildir.

## Ne yapar

- Her sabah 05.00'ten sonra ilan tahtasının ilk sayfasını başsız (headless) Google Chrome
  ile açar. Betik ilan tahtasına yalnızca bakar: ilan vermez, ilan silmez, form göndermez.
- Her yeni ilanı yerel bir dil modeline (varsayılan: Qwen3.6-27B) değerlendirtir. Model
  ilanın türünü (işveren ilanı, iş arayan ilanı ya da gider ortağı ilanı) belirler; işveren
  ilanlarında `Ayarlar.json`'daki profilinize göre uygunluğu (uygun, belki, uygun değil), tek
  cümlelik gerekçeyi, kısa bir özeti ve ilandaki şartları yazar. Mesajda ilanlar uygunluğa göre
  sıralanır. Model internete çıkmaz; ilanlar hiçbir dış servise gönderilmez.
- Yalnızca yeni işveren ilanlarını bildirir. İş arayanların ve gider ortağı ilanlarının
  ayrıntıları hiçbir yerde gösterilmez ve saklanmaz.
- `hazir_mesaj` ayarı verilmişse her işveren ilanının altına ilanı verene gönderilecek hazır
  bir mesaj ekler. İlanda cep telefonu varsa bu bir `wa.me` bağlantısıdır: telefonda dokununca
  ilanı verenin sohbeti mesaj yazı kutusunda hazır olarak açılır, gönder düğmesine siz
  basarsınız. Cep telefonu yoksa e-posta adresi ve aynı metin yazılır. Aynı cep telefonuna ya
  da e-postaya ikinci kez hazır mesaj verilmez. Model hazır mesajınızı her ilana göre uyarlar;
  ayrıntılar "Kişiye özel başvuru mesajı" bölümünde.
- İsterseniz (`otomatik_basvuru` ayarı; varsayılan olarak kapalı) hazır mesajı cep telefonu
  olan işveren ilanlarında ilanı verene kendisi gönderir. Ayrıntılar "Otomatik başvuru"
  bölümünde.
- Ağ yoksa (örneğin bilgisayar uykudan yeni uyanmışsa), site yanıt vermezse ya da model bir
  ilanı değerlendiremezse kendiliğinden yeniden dener; başarısız bir gün ertesi sabaha kalmaz.
- İlk sayfa yaklaşık dört günlük ilanı tuttuğu için bilgisayar birkaç gün kapalı kalsa da
  ilan kaçmaz. Son kontrolden beri 15'ten fazla ilan gelmiş olabilirse ikinci sayfaya elle
  bakılması için uyarır.

## WhatsApp mesajı nasıl gönderilir

- Mesaj, WhatsApp uygulaması açılmadan, ekranda pencere açmayan başsız bir Chrome'da
  WhatsApp Web üzerinden gönderilir.
- WhatsApp Web oturumu betiğin klasöründeki `WhatsAppProfili` adlı ayrı bir Chrome
  profilinde tutulur. Kendi Chrome'unuza ve oradaki WhatsApp oturumunuza dokunulmaz;
  WhatsApp bu profili telefonunuzdaki "Bağlı cihazlar" listesinde ayrı bir cihaz olarak
  gösterir.
- Chrome, ağ portu açılmadan bir boru (pipe) üzerinden DevTools protokolüyle yönetilir.
  Bu yüzden bilgisayardaki başka bir program bu Chrome'a ve WhatsApp oturumuna bağlanamaz.
- Tuş ve fare olayları işletim sistemine değil doğrudan sayfaya gider. macOS'ta
  Erişilebilirlik ve Otomasyon izni gerekmez; mesaj, bilgisayar kullanılırken ya da ekran
  kilitliyken de işinizi bölmeden gider.
- Mesaj, sohbette Gönderildi, İletildi ya da Okundu işaretiyle görününce gönderilmiş sayılır.
  Gönderilemezse bir sonraki başlatmada yeniden denenir ve kaybolmaz. Sonuç görülemezse tahmin
  edilmez: sohbet yeniden açılıp mesaja bakılır, mesaj yoksa yeniden gönderilir.
- Mesaj gittikten sonra sohbet okunmadı olarak işaretlenir. Kendinize gönderdiğiniz mesaj
  bildirim üretmediği için telefonda sohbetin yanında yeşil nokta böylece görünür.
- WhatsApp Web oturumu yoksa betik saatte bir dener ve durumu günde bir kez masaüstü
  bildirimiyle haber verir.

## Gereksinimler

- **macOS:** Apple Silicon işlemcili bir Mac (M1 ya da daha yeni), en az 24 GB bellek ve
  macOS 15 ya da daha yenisi. Varsayılan model Qwen3.6-27B'nin 4 bitlik MLX sürümüdür:
  diskte 16 GB yer kaplar, çalışırken yaklaşık 17 GB bellek kullanır.
- **Linux:** glibc 2.39 ya da daha yeni bir dağıtım (Ubuntu 24.04, Debian 13, Fedora 40 ya da
  daha yenisi) ve en az 20 GB belleği olan bir NVIDIA ekran kartı. Model ekran kartı
  olmadan işlemcide de çalışabilir ama kullanılamayacak kadar yavaştır: 23 Aralık 2026'daki
  ölçümde bir Apple M2 işlemcide 7 dakikada tek bir kelime yazamadı. Kurulum böyle bir
  bilgisayarda hiçbir şey indirmeden durur.
- Google Chrome ya da Chromium. macOS'ta `/Applications` klasöründe, Linux'ta
  `google-chrome`, `google-chrome-stable`, `chromium` ya da `chromium-browser` komutuyla
  bulunur. Başka bir yerdeyse `CHROME_YOLU` ortam değişkeniyle tam yolu verilebilir.
- Python 3.9 ya da üstü (`python3`). Betiğin kendisi yalnızca Python'un kendi kütüphanesini
  kullanır. Modelin ihtiyaç duyduğu Python'u ve paketleri kurulum ayrı bir ortama kendisi
  kurar.
- Diskte en az 20 GB boş yer.
- Linux'ta masaüstü bildirimi için `notify-send` (isteğe bağlı; Debian ve Ubuntu'da
  `libnotify-bin` paketi). Yoksa bildirim atlanır, diğer her şey çalışır.
- WhatsApp mesajı isteniyorsa telefonda WhatsApp.

Windows desteklenmez.

## Kurulum

Kurulum tek komuttur. macOS'ta:

```sh
git clone https://github.com/yasar669/BaroIlanTakibi.git "$HOME/Library/Application Support/BaroIlanTakibi"
cd "$HOME/Library/Application Support/BaroIlanTakibi"
python3 BaroIlanTakibi.py --kur
```

Linux'ta (normal kullanıcınızla; Chrome root altında açılmaz):

```sh
git clone https://github.com/yasar669/BaroIlanTakibi.git "$HOME/BaroIlanTakibi"
cd "$HOME/BaroIlanTakibi"
python3 BaroIlanTakibi.py --kur
```

`--kur` sırasıyla şunları yapar:

1. Sistemi denetler: işlemci, bellek, işletim sistemi sürümü, Chrome ve Linux'ta ekran
   kartı. Model bu bilgisayarda çalışamayacaksa hiçbir şey indirmeden durur. macOS'ta betik
   Masaüstü, Belgeler, İndirilenler ya da iCloud Drive klasöründeyse de durur, çünkü macOS
   arka planda çalışan programların bu klasörlere erişmesini engeller.
2. `Ayarlar.json` yoksa üç soru sorar (WhatsApp numaranız, kendinizi anlatan birkaç cümle,
   hazır mesajınız) ve dosyayı oluşturur. Dosya varsa dokunmaz; yalnızca eksik yapay zeka
   ayarlarını tamamlar.
3. Model ortamını (`ModelOrtami`) kurar: uv ile Python 3.12'yi ve MLX paketlerini sabit
   sürümleriyle kurar (macOS'ta `mlx`, Linux'ta `mlx[cuda12]` ya da `mlx[cuda13]`).
   Bilgisayarda uv yoksa resmî sürümünü GitHub'dan indirir ve yayımlanan SHA-256 özetiyle
   doğrular (`Araclar/uv`).
4. Modeli (yaklaşık 16 GB) sorarak indirir ve uydurma bir ilanla dener. Örnek
   değerlendirmeyi ve modelin yazdığı örnek başvuru mesajını gösterir.
5. WhatsApp Web'i bağlamayı ve kendinize bir deneme mesajı göndermeyi, ardından istenirse
   Gmail'i bağlamayı önerir.
6. Zamanlayıcıyı kurar: macOS'ta launchd, Linux'ta systemd kullanıcı zamanlayıcısı. Betik
   hemen bir kez çalışıp günün ilk kontrolünü yapar.

Yönetici parolası istenmez; her şey betiğin klasörüne ve kullanıcı zamanlayıcısına kurulur.
Komut yarıda kalırsa yeniden çalıştırın, yapılmış adımlar atlanır. Model yalnızca kurulumda
internete çıkar, sonra çevrimdışı çalışır.

Linux'ta, sürekli açık duran ekransız bir cihazda betiğin oturum açılmadan da çalışması için
bir kez `sudo loginctl enable-linger "$USER"` çalıştırın. Ekransız bir cihazda WhatsApp'ın QR
kodu terminale çizilir.

Kurulum komutu 23 Aralık 2026'da bir M2 Mac'te, boş bir kullanıcı klasörüyle baştan sona
denendi (uv'siz, model ortamsız, ayarsız; model önceden indirilmiş olduğu için yalnızca
indirme adımı atlandı). Linux'ta betiğin kendisi macOS üzerinde Linux kipi taklit edilerek
denendi; yapay zeka modeli ve kurulum gerçek bir Linux'ta henüz denenmedi. Karşılaştığınız sorunları GitHub Issues üzerinden bildirebilirsiniz.

## Elle kurulum

`--kur` yerine adımları elle yapmak isterseniz:

1. Ayar dosyasını oluşturup kendi bilgilerinizi yazın (ayrıntılar "Ayarlar" bölümünde):

   ```sh
   cp AyarlarOrnek.json Ayarlar.json
   ```

2. Model ortamını kurup modeli indirin ([uv](https://docs.astral.sh/uv/) gerekir). Linux'ta
   `mlx==0.33.0` yerine `"mlx[cuda12]==0.33.0"` yazın (sürücünüz CUDA 13'ü destekliyorsa
   `"mlx[cuda13]==0.33.0"`):

   ```sh
   uv venv --python 3.12 ModelOrtami
   uv pip install --python ModelOrtami/bin/python mlx-lm==0.32.2 mlx==0.33.0 \
       transformers==5.27.1 tokenizers==0.23.3 huggingface-hub==2.8.0
   ModelOrtami/bin/hf download mlx-community/Qwen3.6-27B-4bit --revision c000ac2c2057d94be3fa931000c31723aac53282
   ```

3. WhatsApp Web'i bağlayın: `python3 BaroIlanTakibi.py --whatsapp-bagla`

4. Zamanlamayı kurun. macOS'ta (şablon, betiğin
   `~/Library/Application Support/BaroIlanTakibi` klasöründe olduğunu varsayar):

   ```sh
   sed "s|KULLANICI_KLASORU|$HOME|g" LaunchAgentOrnek.plist > "$HOME/Library/LaunchAgents/local.baroilantakibi.plist"
   launchctl bootstrap gui/$(id -u) "$HOME/Library/LaunchAgents/local.baroilantakibi.plist"
   ```

   Linux'ta, betiğin klasöründeyken:

   ```sh
   mkdir -p "$HOME/.config/systemd/user"
   sed "s|KURULUM_KLASORU|$PWD|g" SystemdOrnek.service > "$HOME/.config/systemd/user/baroilantakibi.service"
   cp SystemdOrnek.timer "$HOME/.config/systemd/user/baroilantakibi.timer"
   systemctl --user daemon-reload
   systemctl --user enable --now baroilantakibi.timer
   ```

Zamanlamayı Linux'ta `systemctl --user list-timers baroilantakibi.timer` ile görebilirsiniz.

Ubuntu'da snap ile gelen Chromium gizli klasörlere (`~/.local` gibi) erişemez. Bu durumda
Google Chrome'un `.deb` paketini kurun ya da betiği `~/BaroIlanTakibi` gibi gizli olmayan bir
klasöre kurun.

## Yapay zeka modeli

İlanları, betiğin klasöründeki `ModelOrtami` adlı ayrı bir Python ortamında çalışan bir dil
modeli değerlendirir. Betik modeli her kontrolde alt süreç olarak başlatır, yeni ilanları
değerlendirtir ve bitince kapatır; model bellekte sürekli durmaz.

- Model internete çıkmaz. Ağırlıklar Hugging Face önbelleğinden (`~/.cache/huggingface`)
  çevrimdışı kipte ve `yapay_zeka.surum` ayarındaki sabit sürümle yüklenir. Kurulum modeli
  bir kez indirir.
- Varsayılan model Qwen3.6-27B'dir (Alibaba Qwen ekibi, apache-2.0 lisansı). 23 Aralık
  2026'da 14 gerçek işveren ilanı, 15 güncel ilan ve yanıltıcı ifadeli 10 uydurma ilan
  üzerinde denendi: türlerin hepsini doğru buldu ve kelime kurallarının "uygun" sandığı üç
  stajyer avukat ve avukat ilanını doğru olarak "uygun değil" saydı. Bir ilanı yaklaşık bir
  dakikada değerlendirir.
- Model bir ilanı değerlendiremezse (çökerse, takılırsa ya da geçersiz yanıt verirse) o ilan
  görülmemiş sayılır ve kontrol 45 dakika sonra yeniden denenir. 08.00'de hâlâ
  değerlendirilemeyen ilan kalırsa mesaj onlarsız gider, sayıları mesajda yazılır ve ertesi
  gün yeniden denenir.
- Modelin kararı bir öneridir; yanılabilir. İlanın tamamı ilan tahtasında durur.

## Kişiye özel başvuru mesajı

Model, cep telefonu ya da e-postası olan her yeni işveren ilanı için hazır mesajınızı o ilana
göre uyarlar. Amaç ilanı vereni ikna etmektir: mesaj ilanın aradığı işe değinir, sizi
profilinizdeki bilgilerle anlatır ve büroda çalışıp çalışamayacağınızı açıkça sorar. Dili sade
ve samimidir; "sorumluluk bilincim" gibi kalıp özgeçmiş sözleri kullanılmaz.

- Size uygun ya da belki uygun bir ilanda doğrudan o işe başvurur.
- Şartlarını karşılamadığınız bir ilanda (örneğin mezuniyet isteyen bir avukat ilanında)
  "uygun değilim" demez; durumunuzu gizlemeden söyler ve aynı büroda dosya takibi, kâtiplik ya
  da asistanlık gibi bir görevde çalışıp çalışamayacağınızı sorar.

Mesaj yalnızca "Merhaba," diye başlar, ilanı verenin adı yazılmaz. Hazır mesajınız özgeçmişten
söz etmiyorsa modelin mesajı da etmez.

Bu mesaj hem dokunarak açtığınız bağlantıda hem de otomatik başvuruda kullanılır. Mesajı model
yazdığından her ilanda farklıdır; rastgelelik kapalı olduğu için aynı ilana her seferinde
aynı mesajı yazar. Mesaj yazmak ilan başına yaklaşık bir dakika daha sürer.

Modelin kendinden bilgi eklememesi için her mesaj kullanılmadan önce denetlenir. Mesaj aşağıdaki
durumlardan birinde reddedilir ve nedeni söylenerek modele yeniden yazdırılır. Üç denemede de
geçmezse yerine hazır mesajınız olduğu gibi kullanılır:

- Hazır mesajınızda, profilinizde ya da ilanda geçmeyen bir sayı içeriyorsa (uydurma bir
  telefon numarası, yıl ya da süre gibi).
- Hazır mesajınızdaki adlardan (adınız, okulunuz, baro gibi) biri eksikse.
- Profilinizde ya da hazır mesajınızda geçmeyen bir iddia taşıyorsa ("deneyimliyim",
  "çalıştım", "hakimim" gibi).
- Çalışma isteğini soru olarak sormuyorsa ya da "uygun değilim", "avukat olarak çalışamam" gibi
  sizi baştan eleyen bir ifade içeriyorsa.
- "Sorumluluk bilincim", "değer katmak" gibi yapay duran kalıp sözler içeriyorsa.
- Hazır mesajınızın aynısıysa.
- Bağlantı, e-posta adresi ya da emoji içeriyorsa, "Bey" ya da "Hanım" diye cinsiyet
  varsayarak hitap ediyorsa ya da çok kısa veya çok uzunsa.

Reddedilen mesajın nedeni `Gunluk.log`'a yazılır. Mesajları model yazdığı için otomatik
başvuruyu açmadan önce birkaç gün bağlantılardaki mesajları okuyup üsluptan emin olmanızı
öneririz. Özelliği kapatmak için `yapay_zeka.kisisel_mesaj` ayarını `false` yapın.

## Otomatik başvuru

`Ayarlar.json`'da `otomatik_basvuru` `"hepsi"` ya da `"uygunlar"` ise betik hazır mesajı
ilanı verene WhatsApp'tan kendisi gönderir. Varsayılan `"kapali"`dır; bu durumda betik
ilanı verenlere hiçbir mesaj göndermez ve yalnızca dokunarak açacağınız bağlantıyı verir.

- `"hepsi"`: cep telefonu olan her işveren ilanına gönderir. `"uygunlar"`: yalnızca modelin
  "uygun" ya da "belki" dediği ilanlara gönderir. Bu ayar yalnızca kime gönderileceğini
  belirler; aynı ilana yazılan mesaj ikisinde de aynıdır.
- Her numaraya en fazla bir kez gönderilir. Aynı büronun ikinci ilanına ikinci mesaj gitmez.
- Mesajlar yalnızca hafta içi 09.00-18.00 arasında gider. Sabah 05.00'teki kontrolde
  bulunan ilanlar sıraya alınır; mesajınızda "Otomatik başvuru: ... gönderilecek" yazar.
- Her başlatmada en fazla bir mesaj gönderilir, yani iki mesaj arasında en az 15 dakika
  olur. Günlük sayı sınırı yoktur; 18.00'e kadar sırası gelmeyenler ertesi iş gününe kalır.
- Gönderilen mesaj, modelin o ilan için yazdığı başvuru mesajıdır (denetimden geçmediyse
  hazır mesajınız). Gönderilen her başvuru kendi sohbetinize "WHATSAPP ile başvuru gönderildi"
  ya da "E-POSTA ile başvuru gönderildi" diye, kime gittiği ve gönderilen mesajın kendisiyle
  birlikte bildirilir.
- Numara WhatsApp'ta kayıtlı değilse ya da mesaj sekiz denemede gönderilemezse başvuru bırakılır
  ve kendi sohbetinize, elle göndermeniz için `wa.me` bağlantısıyla bildirilir.
- Otomatik başvuruyu kapatırsanız sırada bekleyen başvurular gönderilmez; kendi sohbetinize
  bağlantılarıyla bildirilir.
- İlanı verenin sohbeti okunmadı olarak işaretlenmez ve kendi sohbetinize yapılan işaret
  değişmez.

Gönderim durumu `BaglantiVerilenler.json`'da, her numaranın kaydındaki `basvuru` alanında
tutulur (`bekliyor`, `gonderildi`, `birakildi`, `iptal`; sonucu henüz bilinmiyorsa `kontrol`).

## E-postayla başvuru

Otomatik başvuru açıkken cep telefonu olmayan ama e-postası olan ilanlara başvurunun Gmail
adresinizden gönderilmesi için Gmail'i bir kez bağlayın:

```sh
python3 BaroIlanTakibi.py --eposta-bagla
```

Komut adresinizi, gönderen olarak görünecek adı, isterseniz özgeçmişinizin PDF'ini ve Google'ın
16 harflik uygulama şifresini sorar. Hesabınızın parolasını yazmayın. Uygulama şifresi için
hesapta 2 Adımlı Doğrulama açık olmalıdır; şifre
[myaccount.google.com/apppasswords](https://myaccount.google.com/apppasswords) sayfasında
oluşturulur. Komut yalnızca size bir deneme e-postası gönderir ve ancak o giderse ayarı kaydeder.

- Cep telefonu olan ilana yalnızca WhatsApp'tan yazılır. WhatsApp'tan gönderilemezse ve
  ilanda e-posta da varsa başvuru e-postayla gönderilir.
- Saatler ve "her adrese bir kez" kuralı WhatsApp ile ortaktır.
- E-posta mektup düzeninde gider: selam, iki kısa paragraf, kapanış ve imza. İmzada adınız,
  `whatsapp_numara` ayarındaki telefon numaranız ve e-posta adresiniz yazar; ilanı veren sizi
  arayabilir ya da e-postayı yanıtlayabilir.
- Özgeçmiş, betiğin klasörüne `Ozgecmis.pdf` olarak kopyalanır ve her başvuruya eklenir;
  mesaja "Özgeçmişimi ekte bulabilirsiniz." cümlesi yazılır. Eklemekten vazgeçmek için
  dosyayı silin.
- Uygulama şifresi `Ayarlar.json`'a yazılmaz: macOS'ta Anahtar Zinciri'nde, Linux'ta yalnızca
  sizin okuyabildiğiniz `EpostaSifresi` dosyasında durur.
- Gmail girişi reddedilirse ya da ağ yoksa başvuru sırada bekler. Bağlantı tam gönderim sırasında
  koparsa betik o e-postayı Gmail'in Gönderilmiş klasöründe arar (klasörü yalnızca okur);
  oradaysa gönderildi sayar, yoksa yeniden gönderir.
- Gmail'in e-postayı kabul etmesi, alıcıya ulaştığını kesinleştirmez: adres yanlışsa hata
  bildirimi Gmail gelen kutunuza düşer.

Bu özellik 24 Aralık 2026'da taklit bir posta sunucusuyla denendi.

## WhatsApp Web'i bağlama

`python3 BaroIlanTakibi.py --whatsapp-bagla` WhatsApp Web'i bir kez bağlar. Telefonda
WhatsApp > Ayarlar > Bağlı cihazlar > Cihaz bağla yolunu izleyip QR kodunu okutun.

- **Pencerede:** Ekranda adres çubuğu olmayan bir Chrome penceresi açılır. macOS'ta ve
  ekranlı Linux'ta varsayılan budur.
- **Terminalde:** Ekran yoksa ya da komuta `--terminal` eklenirse pencere açılmaz, QR kodu
  terminale çizilir. WhatsApp QR kodunu yaklaşık 20 saniyede bir yeniler; yenisi alta
  çizilir, her zaman en alttakini okutun. Terminal en az 70 sütun genişliğinde olmalıdır.

QR kodu okutulduktan sonra sohbetler eşitlenir. Bu sırada pencereyi kapatmayın ya da
komutu durdurmayın ve telefonda WhatsApp açık kalsın: ilk eşitleme yarıda kesilirse
WhatsApp bu cihazın oturumunu kapatır. Sohbet listesi görünüp bir dakika geçince komut
kendiliğinden biter.

## Ayarlar

`Ayarlar.json` altı anahtar içerebilir. `yapay_zeka` dışındakiler isteğe bağlıdır.

| Anahtar | Açıklama |
| --- | --- |
| `whatsapp_numara` | Mesajın gönderileceği numara: ülke koduyla, `+` işareti ve boşluk olmadan (örneğin `905XXXXXXXXX`). Boş bırakılırsa WhatsApp mesajı gönderilmez. Otomatik başvuru kapalıyken betik yalnızca bu numaraya mesaj gönderir. |
| `kayit_dosyasi` | Yeni işveren ilanlarının ekleneceği Markdown dosyasının tam yolu. Dosya yoksa oluşturulur. Boş bırakılırsa kayıt tutulmaz. |
| `hazir_mesaj` | İlanı verene gönderilecek hazır mesajın metni; `{ilan_basligi}` ilanın başlığıyla değiştirilir. Model bu metni her ilana göre uyarlar; adınızı ve okulunuzu bu metne yazın. Boş bırakılırsa hazır mesaj eklenmez. Metin kişisel bilgi içerebileceği için betikte değil bu dosyada durur. |
| `otomatik_basvuru` | `"kapali"` (varsayılan), `"uygunlar"` ya da `"hepsi"`. Açıksa hazır mesaj ilanı verene betik tarafından gönderilir; ayrıntılar "Otomatik başvuru" bölümünde. `hazir_mesaj` ve `whatsapp_numara` da verilmiş olmalıdır. |
| `eposta` | Cep telefonu olmayan ilanlara başvuruların gönderileceği Gmail adresi (`gonderen`) ve görünen ad (`ad`). `--eposta-bagla` komutu yazar; e-postayla başvuruyu kapatmak için silin. |
| `yapay_zeka` | İlanları değerlendiren model. `model`: Hugging Face'teki MLX modelinin adı. `surum`: modelin sabitlenen sürümü (commit kimliği). `profil`: ilanların kimin için değerlendirildiğini anlatan metin (okul, sınıf, mezuniyet durumu, yaşadığı yer, yapabileceği işler); uygunluk kararı buna göre verilir. `python`: modelin Python'u, verilmezse betiğin klasöründeki `ModelOrtami/bin/python`. `kisisel_mesaj`: `false` ise hazır mesaj her ilana göre uyarlanmaz, olduğu gibi kullanılır (varsayılan `true`). |

## Komutlar

| Komut | Ne yapar |
| --- | --- |
| `python3 BaroIlanTakibi.py --kur` | Kurulumu baştan sona yapar; yapılmış adımları atlar |
| `python3 BaroIlanTakibi.py` | Zamanlayıcının çalıştırdığı hâli: yapılacak iş varsa yapar, yoksa hemen çıkar |
| `python3 BaroIlanTakibi.py --simdi` | Saati beklemeden ilan tahtasını hemen kontrol eder |
| `python3 BaroIlanTakibi.py --whatsapp-bagla` | WhatsApp Web'i QR koduyla bağlar |
| `python3 BaroIlanTakibi.py --whatsapp-bagla --terminal` | Pencere açmadan QR kodunu terminale çizer |
| `python3 BaroIlanTakibi.py --whatsapp-dene` | Kendinize kısa bir deneme mesajı gönderir |
| `python3 BaroIlanTakibi.py --eposta-bagla` | Cep telefonu olmayan ilanlara e-postayla başvurmak için Gmail'i bağlar |

Aynı anda betiğin yalnızca bir kopyası çalışır. Elle çalıştırdığınız sırada zamanlayıcı da
başlatırsa zamanlayıcının başlattığı kopya hiçbir şey yapmadan çıkar.

## Zamanlama

macOS'ta launchd, Linux'ta systemd betiği saat 05.00'te, açılışta ve ayrıca her 15 dakikada
bir başlatır. Uzun süre açık kalan bir süreç yoktur; her başlatmada betik yalnızca yapılacak
bir iş olup olmadığına bakar ve yoksa bir saniyeden kısa sürede çıkar. Betik
güncellendiğinde değişiklik bir sonraki başlatmada kendiliğinden geçerli olur.

- Günün kontrolü 05.00'ten sonra bir kez yapılır.
- Ağ yoksa Chrome hiç açılmaz; 15 dakika sonra yeniden bakılır.
- Sayfa okunamazsa 45 dakika sonra yeniden denenir. Kontrol 08.00'den sonra da
  yapılamıyorsa durum günde bir kez masaüstü bildirimiyle bildirilir.
- Model bir ilanı değerlendiremezse de 45 dakika sonra yeniden denenir; 08.00'den sonra
  mesaj değerlendirilebilen ilanlarla gönderilir.
- Gönderilmemiş bir WhatsApp mesajı varsa her başlatmada gönderilmeye çalışılır.
- Otomatik başvuru açıksa hafta içi 09.00-18.00 arasında her başlatmada sıradaki bir başvuru
  gönderilir.

Zamanlayıcıyla çalışırken betiğin çıktısı `Gunluk.log` dosyasına yazılır. Elle
çalıştırdığınızda çıktı terminalde görünür.

## Çalışırken oluşan dosyalar

| Dosya | İçerik |
| --- | --- |
| `Ayarlar.json` | Telefon numaranız, kayıt dosyasının yolu, hazır mesaj ve modelin profil metni |
| `Durum.json` | Görülen ilanların listesi; işveren ilanlarında ilanı verenin adı, iletişim bilgileri, modelin değerlendirmesi ve yazdığı başvuru mesajı |
| `ModelOrtami/` | Modelin ayrı Python ortamı (mlx-lm) |
| `Araclar/uv` | Bilgisayarda uv yoksa kurulumun indirdiği uv |
| `WhatsAppProfili/` | WhatsApp Web oturumu (Chrome profili) |
| `Gunluk.log` | Çalışma günlüğü |
| `SonMesaj.txt` | Son oluşturulan mesajın metni |
| `Ozgecmis.pdf` | Başvuru e-postalarına eklenen özgeçmiş (isteğe bağlı) |
| `EpostaSifresi` | Yalnızca Linux'ta: Gmail uygulama şifresi |
| `BaglantiVerilenler.json` | Hazır mesaj verilen cep telefonları ve e-postalar; aynı kişiye ikinci kez hazır mesaj verilmemesi için. Otomatik başvuruların durumu da burada tutulur. |
| `Kilit` | Aynı anda tek kopya çalışması için kullanılan boş dosya |

Bu dosyalar kişisel veri içerir ve yalnızca sizin bilgisayarınızda kalır. Repodaki
`.gitignore` yalnızca açıkça izin verilen dosyaları repoya alır; bunların hiçbiri repoya
girmez.

`WhatsAppProfili` klasörünü hiç kimseyle paylaşmayın ve hiçbir yere yüklemeyin. Bu klasörü
ele geçiren biri WhatsApp mesajlarınızı okuyabilir ve sizin adınıza mesaj gönderebilir.
Bilgisayarınızı başkasına verirseniz önce telefonunuzdaki "Bağlı cihazlar" listesinden bu
cihazı çıkarın.

## Uyarlama

- `URL` ve `ilanlari_ayir()` Konya Barosu ilan tahtasının sayfa yapısına göre yazılmıştır.
  Başka bir baro için bu ikisinin ve `mesaj_olustur()` içindeki başlığın uyarlanması gerekir.
- Modele verilen talimatlar `TALIMAT` (değerlendirme; Konya'nın merkez ilçelerini ve
  uygunluk kurallarını içerir) ve `MESAJ_TALIMATI` (başvuru mesajı) sabitlerindedir. Kendi durumunuz talimatta değil, `Ayarlar.json`'daki
  `yapay_zeka.profil` metninde anlatılır.
- Başka bir model kullanmak için `yapay_zeka.model` ve `yapay_zeka.surum` ayarlarını
  değiştirin ve `python3 BaroIlanTakibi.py --kur` çalıştırın; kurulum yeni modeli indirir. Model `mlx-lm` ile yüklenebilen bir sohbet
  modeli olmalıdır.

## Sınırlar ve uyarılar

- Betik WhatsApp'ın resmî bir arayüzünü kullanmaz; WhatsApp Web'i bir tarayıcıda otomatik
  olarak kullanır. WhatsApp'ın kullanım koşulları otomatik erişimi kısıtlar. Otomatik
  başvuru kapalıyken betik yalnızca kendi numaranıza, günde bir mesaj gönderir; başka bir
  numaraya gönderim istenirse Chrome'u hiç açmadan reddeder. Hesabınızla ilgili sorumluluk
  size aittir.
- Otomatik başvuru açıkken betik, rehberinizde olmayan numaralara sizin adınıza mesaj
  gönderir. WhatsApp tanımadığı numaralara otomatik gönderilen mesajları istenmeyen mesaj
  sayabilir; alıcılar sizi engeller ya da bildirirse hesabınız kısıtlanabilir veya
  kapatılabilir. Mesai saati, aralıklı gönderim ve her numaraya tek mesaj kuralı bu riski azaltır
  ama ortadan kaldırmaz. Ayrıca `"hepsi"` seçeneği, şartlarını karşılamadığınız ilanlara da
  (örneğin mezuniyet isteyen avukat ilanlarına) mesaj gönderir.
- İlan tahtasının ya da WhatsApp Web'in sayfa yapısı değişirse betiğin ilgili kısımlarının
  güncellenmesi gerekir. Betik böyle bir durumda hatayı günlüğe yazar ve masaüstü
  bildirimiyle haber verir.
- Model çalışırken yaklaşık 17 GB bellek kullanır; aynı anda çok sayıda uygulama açıksa Mac
  bir süre yavaşlayabilir. Kontrol sabah 05.00'te yapıldığı için bu çoğunlukla fark edilmez.
- Yalnızca herkese açık bilgiler okunur; üye girişi gerektiren gizli alanlar okunmaz.
  Siteye günde bir kez, sayfa okunamazsa en sık 45 dakikada bir istek gönderilir.

## Kaldırma

macOS:

```sh
launchctl bootout gui/$(id -u)/local.baroilantakibi
rm "$HOME/Library/LaunchAgents/local.baroilantakibi.plist"
```

Linux:

```sh
systemctl --user disable --now baroilantakibi.timer
rm "$HOME/.config/systemd/user/baroilantakibi.service" "$HOME/.config/systemd/user/baroilantakibi.timer"
systemctl --user daemon-reload
```

Ardından telefonda WhatsApp > Ayarlar > Bağlı cihazlar listesinden bu cihazı çıkarın ve
betiğin klasörünü silin.

## Lisans

MIT. Ayrıntılar için `LICENSE` dosyasına bakın.
