# Şifre Kasası

Windows için tasarlanmış, yerel çalışan ve ana şifreyle korunan kişisel şifre kasası.

> Kayıtlarını tek bir yerde, sade bir arayüzle yönet. Uygulama internete ihtiyaç duymadan çalışır.

## Başlamak için

1. [v1.00 sürüm sayfasını](https://github.com/miranakk29-cyber/sifre-kasasi/releases/tag/v1.00) aç.
2. **SifreKasasi-portable.exe** dosyasını indir ve çift tıkla.
3. İlk açılışta dili seç, ardından ana şifreni iki kez belirle.

Kurulum veya Python yüklemen gerekmez. Taşınabilir EXE doğrudan çalışır; istersen dosyaya sağ tıklayıp masaüstüne kısayol oluşturabilirsin.

### Başka bir bilgisayarda kullanım

Proje klasörünü, Python’u veya `release` klasörünü taşıman gerekmez. Yalnızca sürüm sayfasındaki taşınabilir EXE’yi indirip çalıştırman yeterlidir.

> İndirme konumu: [Şifre Kasası v1.00 → SifreKasasi-portable.exe](https://github.com/miranakk29-cyber/sifre-kasasi/releases/download/v1.00/SifreKasasi-portable.exe)

## Öne çıkan özellikler

| Özellik | Açıklama |
| --- | --- |
| Yerel çalışma | Kasa verileri bilgisayarda tutulur; hesap veya bulut bağlantısı gerekmez. |
| Ana şifre | Kasa tek bir ana şifreyle açılır. Ana şifrenin kendisi kaydedilmez. |
| Şifreli kayıtlar | Kayıtlar AES-256-GCM ile şifrelenmiş kasa dosyasında saklanır. |
| Takma adlar | Kayıtlarını “E-posta”, “Oyun hesabı” gibi adlarla kolayca bulabilirsin. |
| Dil seçimi | Türkçe ve İngilizce arayüz arasında istediğin zaman geçebilirsin. |
| Güvenli pencereler | Ana şifre ekranı açıkken kasa penceresi gizli kalır. |
| Taşınabilir kullanım | Kurulum gerektirmeden doğrudan çalışır. |

## Günlük kullanım

- Yeni kayıt eklemek için **Yeni kayıt** düğmesine bas.
- Her kayda bir takma ad, kullanıcı adı ve şifre verebilirsin.
- Ana şifreyi değiştirmek için kasa açıkken **Ana şifreyi değiştir** seçeneğini kullan. Mevcut şifre doğrulandıktan sonra kayıtlar yeni ana şifreyle yeniden şifrelenir.
- Dil tercihi uygulamanın ayarlarında saklanır ve sonraki açılışta korunur.

## Verilerin nerede tutulur?

Şifreli kasa dosyası şu konumda bulunur:

```text
%LOCALAPPDATA%\\SifreKasasi\\vault.bin
```

Ana şifre unutulursa mevcut kayıtlar açılamaz. Eski ana şifre olmadan kasayı sıfırlamak kayıtları siler. Kasa dosyasının yedeğini alabilirsin; yedek de şifreli olur. Yedeği açmak için ana şifreni ayrıca güvenli tut.

Beklenmeyen bir açılış hatasında ayrıntılar şu dosyaya yazılır:

```text
%LOCALAPPDATA%\\SifreKasasi\\crash.log
```

## Geliştirici derlemesi

Windows üzerinde Python 3.10+ ve .NET Framework derleyicisi gerekir:

```powershell
python -m pip install -r requirements.txt
python -m PyInstaller --noconfirm --onefile --windowed --name SifreKasasi --distpath .\\release password_vault.py
.\\setup.ps1
```

PyInstaller komutu taşınabilir `SifreKasasi.exe` dosyasını oluşturur. Oluşturulan EXE, Python kurulumu olmayan Windows bilgisayarlarında çalışır.

## Güvenlik notu

Bu proje bağımsız bir güvenlik denetiminden geçmemiştir. Ana şifreni kimseyle paylaşma ve bilgisayarını güncel, güvenilir bir Windows hesabıyla kullan. Kötü amaçlı yazılım bulaşmış veya başkasının açık erişimi olan bir bilgisayarda hiçbir yerel uygulama mutlak koruma sağlayamaz.

## Sürüm

Güncel Windows sürümü: [Şifre Kasası v1.00](https://github.com/miranakk29-cyber/sifre-kasasi/releases/tag/v1.00)
