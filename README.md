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
  da e-postaya ikinci kez hazır mesaj verilmez.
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
- Mesaj, yazı kutusundan çıkıp sohbette saat simgesi olmadan (sunucuya ulaşmış olarak)
  görününce gönderilmiş sayılır. Gönderilemezse bir sonraki başlatmada yeniden denenir ve
  kaybolmaz. Mesaj sohbete düşmüş ama sunucuya ulaşması gecikiyorsa yeniden gönderilmez;
  böylece aynı mesajın iki kez gitmesi önlenir.
- Mesaj gittikten sonra sohbet okunmadı olarak işaretlenir. Kendinize gönderdiğiniz mesaj
  bildirim üretmediği için telefonda sohbetin yanında yeşil nokta böylece görünür.
- WhatsApp Web oturumu yoksa betik saatte bir dener ve durumu günde bir kez masaüstü
  bildirimiyle haber verir.

## Gereksinimler

- macOS ya da Linux. Windows desteklenmez.
- Google Chrome ya da Chromium. macOS'ta `/Applications` klasöründe, Linux'ta
  `google-chrome`, `google-chrome-stable`, `chromium` ya da `chromium-browser` komutuyla
  bulunur. Başka bir yerdeyse `CHROME_YOLU` ortam değişkeniyle tam yolu verilebilir.
- Python 3.9 ya da üstü (`/usr/bin/python3`). Ek paket gerekmez; yalnızca Python'un kendi
  kütüphanesi kullanılır.
- Linux'ta masaüstü bildirimi için `notify-send` (isteğe bağlı; Debian ve Ubuntu'da
  `libnotify-bin` paketi). Yoksa bildirim atlanır, diğer her şey çalışır.
- WhatsApp mesajı isteniyorsa telefonda WhatsApp
- Yapay zeka analizi için:
  - Apple Silicon işlemcili bir Mac (M1 ya da sonrası). Varsayılan model Qwen3.6-27B'nin
    4 bitlik MLX sürümüdür: diskte 16 GB yer kaplar, çalışırken yaklaşık 17 GB bellek kullanır.
    Bu yüzden en az 24 GB bellek gerekir. Daha az belleğiniz varsa `yapay_zeka.model`
    ayarında daha küçük bir MLX modeli kullanabilirsiniz.
  - Python 3.10 ya da üstü (yalnızca modelin ayrı ortamı için; betiğin kendisi
    `/usr/bin/python3` ile çalışmaya devam eder).
  - Model yalnızca Mac'te denenmiştir. Linux'ta MLX kurulamazsa betik ilanları
    değerlendiremez ve yalnızca değerlendirilemeyen ilanların sayısını bildirir.

## Kurulum: macOS

Betik, launchd şablonunun varsaydığı klasöre kurulur. Başka bir klasöre kurarsanız
`LaunchAgentOrnek.plist` içindeki yolları da ona göre değiştirin.

1. Repoyu klonlayın:

   ```sh
   git clone https://github.com/yasar669/BaroIlanTakibi.git "$HOME/Library/Application Support/BaroIlanTakibi"
   cd "$HOME/Library/Application Support/BaroIlanTakibi"
   ```

2. Ayar dosyasını oluşturun ve kendi bilgilerinizi yazın (ayrıntılar aşağıda):

   ```sh
   cp AyarlarOrnek.json Ayarlar.json
   nano Ayarlar.json
   ```

3. Yapay zeka modelini kurun (ayrıntılar "Yapay zeka modeli" bölümünde). Model yaklaşık
   16 GB indirir:

   ```sh
   python3.12 -m venv ModelOrtami
   ModelOrtami/bin/pip install mlx-lm
   ModelOrtami/bin/hf download mlx-community/Qwen3.6-27B-4bit --revision c000ac2c2057d94be3fa931000c31723aac53282
   ```

4. WhatsApp mesajı istiyorsanız WhatsApp Web'i bir kez bağlayın (ayrıntılar
   "WhatsApp Web'i bağlama" bölümünde):

   ```sh
   python3 BaroIlanTakibi.py --whatsapp-bagla
   ```

5. İsterseniz kendinize bir deneme mesajı gönderin:

   ```sh
   python3 BaroIlanTakibi.py --whatsapp-dene
   ```

6. Zamanlamayı kurun:

   ```sh
   sed "s|KULLANICI_KLASORU|$HOME|g" LaunchAgentOrnek.plist > "$HOME/Library/LaunchAgents/local.baroilantakibi.plist"
   launchctl bootstrap gui/$(id -u) "$HOME/Library/LaunchAgents/local.baroilantakibi.plist"
   ```

   Zamanlama kurulur kurulmaz betik bir kez çalışır ve günün ilk kontrolünü yapar.

## Kurulum: Linux

Betiği normal kullanıcınızla çalıştırın, root olarak çalıştırmayın: Chrome root altında
güvenlik kısıtları nedeniyle açılmaz.

1. Repoyu klonlayın:

   ```sh
   git clone https://github.com/yasar669/BaroIlanTakibi.git "$HOME/.local/share/BaroIlanTakibi"
   cd "$HOME/.local/share/BaroIlanTakibi"
   ```

2. Ayar dosyasını oluşturun ve kendi bilgilerinizi yazın:

   ```sh
   cp AyarlarOrnek.json Ayarlar.json
   nano Ayarlar.json
   ```

3. WhatsApp mesajı istiyorsanız WhatsApp Web'i bir kez bağlayın:

   ```sh
   python3 BaroIlanTakibi.py --whatsapp-bagla
   ```

   Ekranlı bir masaüstünde QR kodu bir pencerede açılır. Ekransız bir cihazda (örneğin SSH
   ile bağlandığınız bir Raspberry Pi'da) pencere açılmaz, QR kodu doğrudan terminale çizilir.

4. İsterseniz kendinize bir deneme mesajı gönderin:

   ```sh
   python3 BaroIlanTakibi.py --whatsapp-dene
   ```

5. Zamanlamayı kurun. Komutları betiğin klasöründeyken çalıştırın; ilk satır servis
   dosyasına o klasörün yolunu yazar:

   ```sh
   mkdir -p "$HOME/.config/systemd/user"
   sed "s|KURULUM_KLASORU|$PWD|g" SystemdOrnek.service > "$HOME/.config/systemd/user/baroilantakibi.service"
   cp SystemdOrnek.timer "$HOME/.config/systemd/user/baroilantakibi.timer"
   systemctl --user daemon-reload
   systemctl --user enable --now baroilantakibi.timer
   ```

6. Sürekli açık duran ekransız bir cihazda betiğin oturum açılmadan da çalışması için:

   ```sh
   sudo loginctl enable-linger "$USER"
   ```

Zamanlamayı `systemctl --user list-timers baroilantakibi.timer` ile görebilirsiniz.

Ubuntu'da snap ile gelen Chromium gizli klasörlere (`~/.local` gibi) erişemez. Bu durumda
Google Chrome'un `.deb` paketini kurun ya da betiği `~/BaroIlanTakibi` gibi gizli olmayan bir
klasöre kurun.

Linux desteği yenidir ve şimdiye kadar macOS üzerinde Linux kipi taklit edilerek
denenmiştir. Gerçek bir dağıtımda karşılaştığınız sorunları GitHub Issues üzerinden
bildirebilirsiniz.

## Yapay zeka modeli

İlanları, betiğin klasöründeki `ModelOrtami` adlı ayrı bir Python ortamında çalışan bir dil
modeli değerlendirir. Betik modeli her kontrolde alt süreç olarak başlatır, yeni ilanları
değerlendirtir ve bitince kapatır; model bellekte sürekli durmaz.

- Model internete çıkmaz. Ağırlıklar Hugging Face önbelleğinden (`~/.cache/huggingface`)
  çevrimdışı kipte ve `yapay_zeka.surum` ayarındaki sabit sürümle yüklenir. Kurulumdaki
  `hf download` komutu modeli bir kez indirir.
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

## Otomatik başvuru

`Ayarlar.json`'da `otomatik_basvuru` `"hepsi"` ya da `"uygunlar"` ise betik hazır mesajı
ilanı verene WhatsApp'tan kendisi gönderir. Varsayılan `"kapali"`dır; bu durumda betik
ilanı verenlere hiçbir mesaj göndermez ve yalnızca dokunarak açacağınız bağlantıyı verir.

- `"hepsi"`: cep telefonu olan her işveren ilanına gönderir. `"uygunlar"`: yalnızca modelin
  "uygun" ya da "belki" dediği ilanlara gönderir.
- Her numaraya en fazla bir kez gönderilir. Aynı büronun ikinci ilanına ikinci mesaj gitmez.
- Mesajlar yalnızca hafta içi 09.00-18.00 arasında gider. Sabah 05.00'teki kontrolde
  bulunan ilanlar sıraya alınır; mesajınızda "Otomatik başvuru: ... gönderilecek" yazar.
- Her başlatmada en fazla bir mesaj gönderilir, yani iki mesaj arasında en az 15 dakika
  olur. Bir günde en fazla 5 mesaj gönderilir; kalanlar ertesi iş gününe kalır.
- Gönderilen her başvuru kendi sohbetinize "Otomatik başvuru gönderildi" diye bildirilir.
- Numara WhatsApp'ta kayıtlı değilse ya da mesaj üç denemede gönderilemezse başvuru bırakılır
  ve kendi sohbetinize, elle göndermeniz için `wa.me` bağlantısıyla bildirilir.
- Otomatik başvuruyu kapatırsanız sırada bekleyen başvurular gönderilmez; kendi sohbetinize
  bağlantılarıyla bildirilir.
- İlanı verenin sohbeti okunmadı olarak işaretlenmez ve kendi sohbetinize yapılan işaret
  değişmez.

Gönderim durumu `BaglantiVerilenler.json`'da, her numaranın kaydındaki `basvuru` alanında
tutulur (`bekliyor`, `gonderildi`, `birakildi`, `iptal`).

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

`Ayarlar.json` beş anahtar içerir. `yapay_zeka` dışındakiler isteğe bağlıdır.

| Anahtar | Açıklama |
| --- | --- |
| `whatsapp_numara` | Mesajın gönderileceği numara: ülke koduyla, `+` işareti ve boşluk olmadan (örneğin `905XXXXXXXXX`). Boş bırakılırsa WhatsApp mesajı gönderilmez. Otomatik başvuru kapalıyken betik yalnızca bu numaraya mesaj gönderir. |
| `kayit_dosyasi` | Yeni işveren ilanlarının ekleneceği Markdown dosyasının tam yolu. Dosya yoksa oluşturulur. Boş bırakılırsa kayıt tutulmaz. |
| `hazir_mesaj` | İlanı verene gönderilecek hazır mesajın metni; `{ilan_basligi}` ilanın başlığıyla değiştirilir. Boş bırakılırsa hazır mesaj eklenmez. Metin kişisel bilgi içerebileceği için betikte değil bu dosyada durur. |
| `otomatik_basvuru` | `"kapali"` (varsayılan), `"uygunlar"` ya da `"hepsi"`. Açıksa hazır mesaj ilanı verene betik tarafından gönderilir; ayrıntılar "Otomatik başvuru" bölümünde. `hazir_mesaj` ve `whatsapp_numara` da verilmiş olmalıdır. |
| `yapay_zeka` | İlanları değerlendiren model. `model`: Hugging Face'teki MLX modelinin adı. `surum`: modelin sabitlenen sürümü (commit kimliği). `profil`: ilanların kimin için değerlendirildiğini anlatan metin (okul, sınıf, mezuniyet durumu, yaşadığı yer, yapabileceği işler); uygunluk kararı buna göre verilir. `python`: modelin Python'u, verilmezse betiğin klasöründeki `ModelOrtami/bin/python`. |

## Komutlar

| Komut | Ne yapar |
| --- | --- |
| `python3 BaroIlanTakibi.py` | Zamanlayıcının çalıştırdığı hâli: yapılacak iş varsa yapar, yoksa hemen çıkar |
| `python3 BaroIlanTakibi.py --simdi` | Saati beklemeden ilan tahtasını hemen kontrol eder |
| `python3 BaroIlanTakibi.py --whatsapp-bagla` | WhatsApp Web'i QR koduyla bağlar |
| `python3 BaroIlanTakibi.py --whatsapp-bagla --terminal` | Pencere açmadan QR kodunu terminale çizer |
| `python3 BaroIlanTakibi.py --whatsapp-dene` | Kendinize kısa bir deneme mesajı gönderir |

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
| `Durum.json` | Görülen ilanların listesi; işveren ilanlarında ilanı verenin adı, iletişim bilgileri ve modelin değerlendirmesi |
| `ModelOrtami/` | Modelin ayrı Python ortamı (mlx-lm) |
| `WhatsAppProfili/` | WhatsApp Web oturumu (Chrome profili) |
| `Gunluk.log` | Çalışma günlüğü |
| `SonMesaj.txt` | Son oluşturulan mesajın metni |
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
- Modele verilen talimat `TALIMAT` sabitindedir; Konya'nın merkez ilçelerini ve uygunluk
  kurallarını içerir. Kendi durumunuz talimatta değil, `Ayarlar.json`'daki
  `yapay_zeka.profil` metninde anlatılır.
- Başka bir model kullanmak için `yapay_zeka.model` ve `yapay_zeka.surum` ayarlarını
  değiştirin ve modeli `hf download` ile indirin. Model `mlx-lm` ile yüklenebilen bir sohbet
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
  kapatılabilir. Günlük sınır, mesai saati ve her numaraya tek mesaj kuralı bu riski azaltır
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
