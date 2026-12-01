using System;
using System.Drawing;
using System.IO;
using System.Reflection;
using System.Runtime.InteropServices;
using System.Runtime.InteropServices.ComTypes;
using System.Diagnostics;
using System.Security.Cryptography;
using System.Windows.Forms;

namespace SifreKasasiSetup
{
    internal static class Program
    {
        [STAThread]
        private static void Main()
        {
            Application.EnableVisualStyles();
            Application.SetCompatibleTextRenderingDefault(false);
            Application.Run(new SetupWindow());
        }
    }

    internal sealed class SetupWindow : Form
    {
        private readonly Label status;
        private readonly Button installButton;
        private readonly CheckBox launchAfter;

        internal SetupWindow()
        {
            Text = "Şifre Kasası Kurulumu";
            StartPosition = FormStartPosition.CenterScreen;
            FormBorderStyle = FormBorderStyle.FixedDialog;
            MaximizeBox = false;
            MinimizeBox = false;
            ClientSize = new Size(600, 390);
            BackColor = Color.FromArgb(243, 245, 248);
            Font = new Font("Segoe UI", 9F);
            Icon = SystemIcons.Application;

            Panel header = new Panel();
            header.Dock = DockStyle.Top;
            header.Height = 112;
            header.BackColor = Color.FromArgb(23, 36, 59);
            Controls.Add(header);

            Label brand = new Label();
            brand.Text = "Şifre Kasası";
            brand.ForeColor = Color.White;
            brand.Font = new Font("Segoe UI", 21F, FontStyle.Bold);
            brand.AutoSize = true;
            brand.Location = new Point(34, 24);
            header.Controls.Add(brand);

            Label subtitle = new Label();
            subtitle.Text = "Windows için yerel ve şifreli parola kasası";
            subtitle.ForeColor = Color.FromArgb(194, 205, 223);
            subtitle.Font = new Font("Segoe UI", 9F);
            subtitle.AutoSize = true;
            subtitle.Location = new Point(37, 68);
            header.Controls.Add(subtitle);

            Label title = new Label();
            title.Text = "Uygulamayı bilgisayarına kur";
            title.ForeColor = Color.FromArgb(23, 36, 59);
            title.Font = new Font("Segoe UI", 15F, FontStyle.Bold);
            title.AutoSize = true;
            title.Location = new Point(36, 143);
            Controls.Add(title);

            Label detail = new Label();
            detail.Text = "Masaüstüne ve Başlat menüsüne kısayol eklenir.\r\nPython yüklemen gerekmez.";
            detail.ForeColor = Color.FromArgb(102, 112, 133);
            detail.Font = new Font("Segoe UI", 9.5F);
            detail.AutoSize = true;
            detail.Location = new Point(38, 180);
            Controls.Add(detail);

            Label locationTitle = new Label();
            locationTitle.Text = "Kurulum konumu";
            locationTitle.ForeColor = Color.FromArgb(23, 36, 59);
            locationTitle.Font = new Font("Segoe UI", 9F, FontStyle.Bold);
            locationTitle.AutoSize = true;
            locationTitle.Location = new Point(38, 242);
            Controls.Add(locationTitle);

            Label location = new Label();
            location.Text = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "Programs", "SifreKasasi");
            location.ForeColor = Color.FromArgb(102, 112, 133);
            location.AutoEllipsis = true;
            location.Location = new Point(38, 265);
            location.Size = new Size(520, 22);
            Controls.Add(location);

            launchAfter = new CheckBox();
            launchAfter.Text = "Kurulumdan sonra uygulamayı aç";
            launchAfter.Checked = true;
            launchAfter.AutoSize = true;
            launchAfter.Location = new Point(38, 300);
            launchAfter.ForeColor = Color.FromArgb(23, 36, 59);
            Controls.Add(launchAfter);

            status = new Label();
            status.Text = "";
            status.ForeColor = Color.FromArgb(102, 112, 133);
            status.Location = new Point(38, 339);
            status.Size = new Size(320, 25);
            Controls.Add(status);

            installButton = new Button();
            installButton.Text = "Kur";
            installButton.Size = new Size(132, 42);
            installButton.Location = new Point(420, 326);
            installButton.FlatStyle = FlatStyle.Flat;
            installButton.FlatAppearance.BorderSize = 0;
            installButton.BackColor = Color.FromArgb(49, 87, 213);
            installButton.ForeColor = Color.White;
            installButton.Font = new Font("Segoe UI", 9F, FontStyle.Bold);
            installButton.Cursor = Cursors.Hand;
            installButton.Click += InstallClicked;
            Controls.Add(installButton);
        }

        private void InstallClicked(object sender, EventArgs e)
        {
            installButton.Enabled = false;
            status.Text = "Kuruluyor...";
            Refresh();
            try
            {
                byte[] payload;
                using (Stream source = Assembly.GetExecutingAssembly().GetManifestResourceStream("VaultApp.exe"))
                {
                    if (source == null) throw new InvalidOperationException("Uygulama kurulum dosyasının içinde bulunamadı.");
                    using (MemoryStream buffer = new MemoryStream())
                    {
                        source.CopyTo(buffer);
                        payload = buffer.ToArray();
                    }
                }
                string baseDir = Path.Combine(Environment.GetFolderPath(Environment.SpecialFolder.LocalApplicationData), "Programs", "SifreKasasi");
                string payloadHash = HashBytes(payload);
                string installDir = Path.Combine(baseDir, payloadHash.Substring(0, 12));
                string target = Path.Combine(installDir, "SifreKasasi.exe");
                bool existingIsCurrent = false;
                if (File.Exists(target))
                {
                    try { existingIsCurrent = HashFile(target) == payloadHash; }
                    catch { existingIsCurrent = false; }
                }
                if (!existingIsCurrent)
                {
                    if (File.Exists(target))
                    {
                        installDir = Path.Combine(baseDir, payloadHash.Substring(0, 12) + "-" + Guid.NewGuid().ToString("N").Substring(0, 6));
                        target = Path.Combine(installDir, "SifreKasasi.exe");
                    }
                    Directory.CreateDirectory(installDir);
                    File.WriteAllBytes(target, payload);
                }
                string programs = Environment.GetFolderPath(Environment.SpecialFolder.Programs);
                Directory.CreateDirectory(programs);
                string shortcut = Path.Combine(programs, "Şifre Kasası.lnk");
                CreateShortcut(target, installDir, shortcut);
                string desktop = Environment.GetFolderPath(Environment.SpecialFolder.DesktopDirectory);
                CreateShortcut(target, installDir, Path.Combine(desktop, "Şifre Kasası.lnk"));
                status.Text = "Kurulum tamamlandı.";
                if (launchAfter.Checked)
                {
                    Process.Start(target);
                    Close();
                }
                else
                {
                    installButton.Text = "Tamam";
                    installButton.Enabled = true;
                    installButton.Click -= InstallClicked;
                    installButton.Click += delegate { Close(); };
                }
            }
            catch (Exception error)
            {
                installButton.Enabled = true;
                status.Text = "Kurulum tamamlanamadı.";
                MessageBox.Show(this, "Uygulama kurulamadı.\r\n\r\n" + error.Message,
                    "Şifre Kasası Kurulumu", MessageBoxButtons.OK, MessageBoxIcon.Error);
            }
        }

        private static string HashBytes(byte[] data)
        {
            using (SHA256 sha = SHA256.Create())
                return BitConverter.ToString(sha.ComputeHash(data)).Replace("-", "").ToLowerInvariant();
        }

        private static string HashFile(string path)
        {
            using (FileStream file = new FileStream(path, FileMode.Open, FileAccess.Read, FileShare.ReadWrite | FileShare.Delete))
            using (SHA256 sha = SHA256.Create())
                return BitConverter.ToString(sha.ComputeHash(file)).Replace("-", "").ToLowerInvariant();
        }

        private static void CreateShortcut(string target, string workingDirectory, string shortcutPath)
        {
            IShellLinkW link = (IShellLinkW)new ShellLink();
            link.SetPath(target);
            link.SetWorkingDirectory(workingDirectory);
            link.SetDescription("Şifre Kasası uygulamasını aç");
            ((IPersistFile)link).Save(shortcutPath, false);
            Marshal.FinalReleaseComObject(link);
        }
    }

    [ComImport, Guid("000214F9-0000-0000-C000-000000000046"), InterfaceType(ComInterfaceType.InterfaceIsIUnknown)]
    internal interface IShellLinkW
    {
        void GetPath([Out, MarshalAs(UnmanagedType.LPWStr)] System.Text.StringBuilder path, int maxPath, IntPtr findData, uint flags);
        void GetIDList(out IntPtr itemIdList);
        void SetIDList(IntPtr itemIdList);
        void GetDescription([Out, MarshalAs(UnmanagedType.LPWStr)] System.Text.StringBuilder name, int maxName);
        void SetDescription([MarshalAs(UnmanagedType.LPWStr)] string name);
        void GetWorkingDirectory([Out, MarshalAs(UnmanagedType.LPWStr)] System.Text.StringBuilder directory, int maxPath);
        void SetWorkingDirectory([MarshalAs(UnmanagedType.LPWStr)] string directory);
        void GetArguments([Out, MarshalAs(UnmanagedType.LPWStr)] System.Text.StringBuilder arguments, int maxPath);
        void SetArguments([MarshalAs(UnmanagedType.LPWStr)] string arguments);
        void GetHotkey(out short hotkey);
        void SetHotkey(short hotkey);
        void GetShowCmd(out int showCommand);
        void SetShowCmd(int showCommand);
        void GetIconLocation([Out, MarshalAs(UnmanagedType.LPWStr)] System.Text.StringBuilder iconPath, int maxPath, out int iconIndex);
        void SetIconLocation([MarshalAs(UnmanagedType.LPWStr)] string iconPath, int iconIndex);
        void SetRelativePath([MarshalAs(UnmanagedType.LPWStr)] string path, uint reserved);
        void Resolve(IntPtr window, uint flags);
        void SetPath([MarshalAs(UnmanagedType.LPWStr)] string path);
    }

    [ComImport, Guid("00021401-0000-0000-C000-000000000046")]
    internal class ShellLink { }
}

