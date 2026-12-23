# Baro İlan Takibi

Konya Barosu'nun herkese açık ilan tahtasını günde bir kez okuyan ve yalnızca işveren
ilanlarını (bir avukatın ya da hukuk bürosunun eleman aradığı ilanları) bildiren bir betik.
macOS'ta ve Linux'ta çalışır. Bildirim üç yere gider: kısa bir masaüstü bildirimi, isteğe
bağlı bir kayıt dosyası ve kendi numaranıza gönderilen bir WhatsApp mesajı.

Bu proje Konya Barosu ile bağlantılı değildir ve baronun resmî bir aracı değildir.

## Ne yapar

- Her sabah 05.00'ten sonra ilan tahtasının ilk sayfasını başsız (headless) Google Chrome
  ile açar. Betik ilan tahtasına yalnızca bakar: ilan vermez, ilan silmez, form göndermez.
- İlanları türlerine ayırır: işveren ilanı, iş arayan (aday) ilanı ve gider ortağı ilanı.
  Hangisi olduğu ayırt edilemeyen ilanlar "belirsiz" sayılır ve yalnızca sayısı bildirilir.
- Yalnızca yeni işveren ilanlarını bildirir. İş arayanların ve gider ortağı ilanlarının
  ayrıntıları hiçbir yerde gösterilmez ve saklanmaz.
- `hazir_mesaj` ayarı verilmişse her işveren ilanının altına ilanı verene gönderilecek hazır
  bir mesaj ekler. İlanda cep telefonu varsa bu bir `wa.me` bağlantısıdır: telefonda dokununca
  ilanı verenin sohbeti mesaj yazı kutusunda hazır olarak açılır, gönder düğmesine siz
  basarsınız. Cep telefonu yoksa e-posta adresi ve aynı metin yazılır. Aynı cep telefonuna ya
  da e-postaya ikinci kez hazır mesaj verilmez. Betik ilanı verenlere kendisi hiçbir zaman
  mesaj göndermez.
- Ağ yoksa (örneğin bilgisayar uykudan yeni uyanmışsa) ya da site yanıt vermezse
  kendiliğinden yeniden dener; başarısız bir gün ertesi sabaha kalmaz.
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

3. WhatsApp mesajı istiyorsanız WhatsApp Web'i bir kez bağlayın (ayrıntılar
   "WhatsApp Web'i bağlama" bölümünde):

   ```sh
   python3 BaroIlanTakibi.py --whatsapp-bagla
   ```

4. İsterseniz kendinize bir deneme mesajı gönderin:

   ```sh
   python3 BaroIlanTakibi.py --whatsapp-dene
   ```

5. Zamanlamayı kurun:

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

`Ayarlar.json` üç anahtar içerir. Üçü de isteğe bağlıdır.

| Anahtar | Açıklama |
| --- | --- |
| `whatsapp_numara` | Mesajın gönderileceği numara: ülke koduyla, `+` işareti ve boşluk olmadan (örneğin `905XXXXXXXXX`). Boş bırakılırsa WhatsApp mesajı gönderilmez. Betik yalnızca bu numaraya mesaj gönderir. |
| `kayit_dosyasi` | Yeni işveren ilanlarının ekleneceği Markdown dosyasının tam yolu. Dosya yoksa oluşturulur. Boş bırakılırsa kayıt tutulmaz. |
| `hazir_mesaj` | İlanı verene gönderilecek hazır mesajın metni; `{ilan_basligi}` ilanın başlığıyla değiştirilir. Boş bırakılırsa hazır mesaj eklenmez. Metin kişisel bilgi içerebileceği için betikte değil bu dosyada durur. |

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
- Gönderilmemiş bir WhatsApp mesajı varsa her başlatmada gönderilmeye çalışılır.

Zamanlayıcıyla çalışırken betiğin çıktısı `Gunluk.log` dosyasına yazılır. Elle
çalıştırdığınızda çıktı terminalde görünür.

## Çalışırken oluşan dosyalar

| Dosya | İçerik |
| --- | --- |
| `Ayarlar.json` | Telefon numaranız ve kayıt dosyasının yolu |
| `Durum.json` | Görülen ilanların listesi; işveren ilanlarında ilanı verenin adı ve iletişim bilgileri |
| `WhatsAppProfili/` | WhatsApp Web oturumu (Chrome profili) |
| `Gunluk.log` | Çalışma günlüğü |
| `SonMesaj.txt` | Son oluşturulan mesajın metni |
| `BaglantiVerilenler.json` | Hazır mesaj verilen cep telefonları ve e-postalar; aynı kişiye ikinci kez hazır mesaj verilmemesi için |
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
- İlanların türü, `siniflandir()` içindeki düzenli ifadelerle (`ISVEREN`, `ADAY`, `GIDER`)
  belirlenir.
- `uygunluk()`, yazarın kendi aradığı pozisyonlara (kâtip, sekreter, büro personeli ya da
  öğrenci arayan ilanlar) ve Konya'nın merkez ilçelerine göre ayarlıdır. Mesajdaki sıralama
  ve "Sana uygun olabilir" notu buna göre oluşur; kendi durumunuza göre değiştirin.

## Sınırlar ve uyarılar

- Betik WhatsApp'ın resmî bir arayüzünü kullanmaz; WhatsApp Web'i bir tarayıcıda otomatik
  olarak kullanır. WhatsApp'ın kullanım koşulları otomatik erişimi kısıtlar. Betik yalnızca
  kendi numaranıza, günde bir mesaj gönderecek şekilde tasarlanmıştır; başka bir numaraya
  gönderim istenirse Chrome'u hiç açmadan reddeder. Hazır mesaj bağlantılarını açıp
  göndermek her zaman size kalır. Hesabınızla ilgili sorumluluk size aittir.
- İlan tahtasının ya da WhatsApp Web'in sayfa yapısı değişirse betiğin ilgili kısımlarının
  güncellenmesi gerekir. Betik böyle bir durumda hatayı günlüğe yazar ve masaüstü
  bildirimiyle haber verir.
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
