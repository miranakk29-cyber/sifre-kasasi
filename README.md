# Şifre Kasası

Windows için Türkçe, yerel çalışan şifre kasası.

## Kurulum ve kullanım

- `Setup.exe` dosyasını çift tıkla. Uygulamayı kullanıcı programlar klasörüne kurar; Başlat menüsüne ve masaüstüne kısayol ekler.
- Kurulum veya uygulama için Python yüklemek gerekmez. Kurulumdan sonra uygulama Başlat menüsünden açılır.
- İlk açılışta Türkçe veya İngilizce seç. Sonradan üst çubuktaki dil menüsünden değiştirebilirsin; tercih `settings.json` dosyasında tutulur.
- İlk açılışta ana şifreni iki kez belirle. Kayıt eklemek için `Yeni kayıt` düğmesini kullan.
- Ana şifreyi değiştirmek için kasayı açtıktan sonra `Ana şifreyi değiştir` düğmesine bas. Mevcut şifre doğrulanır, kayıtların yeni şifreyle yeniden şifrelenir.
- Ana şifre penceresi açıldığında kasa ana penceresi gizli kalır.
- Beklenmeyen bir açılış hatasında ayrıntılar `%LOCALAPPDATA%\SifreKasasi\crash.log` dosyasına yazılır.

## Kasa ve ana şifre

- Şifreli kasa `%LOCALAPPDATA%\SifreKasasi\vault.bin` konumunda AES-256-GCM ile saklanır. Ana şifrenin kendisi kaydedilmez.
- Ana şifre unutulursa mevcut kayıtlar açılamaz. Şifreyi değiştirmek için mevcut şifre gerekir. Eski şifre olmadan kasayı sıfırlamak kayıtları siler.
- Kasa dosyasının yedeğini alabilirsin. Yedek de şifreli olur; ana şifreni ayrıca güvenli tut.
- Bu uygulama bağımsız güvenlik denetiminden geçmemiştir. Kötü amaçlı yazılım bulaşmış ya da başkasının açık erişimi olan bilgisayara karşı mutlak koruma sağlamaz.

## Geliştirici derlemesi

Windows üzerinde Python 3.10+ ve .NET Framework derleyicisi gerekir. Uygulama EXE'sini üretmek için `python -m pip install -r requirements.txt`, ardından `python -m PyInstaller --noconfirm --onefile --windowed --name SifreKasasi --distpath .\release password_vault.py` çalıştır. Son olarak `setup.ps1`, kurulum paketi `Setup.exe` dosyasını oluşturur. Uygulamayı kullanacak bilgisayarda Python gerekmez.

## GitHub Actions ile EXE alma

Depodaki `Actions` sekmesinde `Build Windows installer` akışını `Run workflow` ile çalıştır. İşlem bitince başarılı çalıştırmanın `SifreKasasi-Windows` artifact'ini indir; içinde `Setup.exe` ve uygulama EXE'si bulunur.
