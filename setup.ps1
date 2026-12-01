$ErrorActionPreference = 'Stop'
$root = $PSScriptRoot
$app = Join-Path $root 'release\SifreKasasi.exe'
$source = Join-Path $root 'installer.cs'
$compiler = Join-Path $env:WINDIR 'Microsoft.NET\Framework64\v4.0.30319\csc.exe'
if (-not (Test-Path -LiteralPath $compiler)) {
    $compiler = Join-Path $env:WINDIR 'Microsoft.NET\Framework\v4.0.30319\csc.exe'
}
if (-not (Test-Path -LiteralPath $app)) { throw 'release\SifreKasasi.exe bulunamadı.' }
if (-not (Test-Path -LiteralPath $source)) { throw 'installer.cs bulunamadı.' }
if (-not (Test-Path -LiteralPath $compiler)) { throw 'Windows .NET Framework derleyicisi bulunamadı.' }
$arguments = @('/nologo', '/target:winexe', '/optimize+', ('/out:' + (Join-Path $root 'Setup.exe')),
    ('/resource:' + $app + ',VaultApp.exe'), '/reference:System.Windows.Forms.dll',
    '/reference:System.Drawing.dll', $source)
& $compiler @arguments
if ($LASTEXITCODE -ne 0) { throw 'Kurulum dosyası oluşturulamadı.' }
Write-Host "Kurulum dosyası hazır: $(Join-Path $root 'Setup.exe')"

