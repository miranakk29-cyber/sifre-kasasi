"""Sifre Kasasi: a small, local encrypted password vault for Windows."""
import json
import hmac
import ctypes
import os
import secrets
import traceback
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

from cryptography.hazmat.primitives import hashes
from cryptography.hazmat.primitives.ciphers.aead import AESGCM
from cryptography.hazmat.primitives.kdf.pbkdf2 import PBKDF2HMAC

APP_NAME = "Şifre Kasası"
MAGIC = b"SVLT1"
ITERATIONS = 600_000
VAULT_PATH = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "SifreKasasi" / "vault.bin"
SETTINGS_PATH = VAULT_PATH.parent / "settings.json"
BG, PANEL, INK, MUTED = "#f3f5f8", "#ffffff", "#17243b", "#667085"
BLUE, BLUE_HOVER, BORDER = "#3157d5", "#2748b8", "#dce2eb"
LANGUAGES = {"Türkçe": "tr", "English": "en"}
ENGLISH = {
    "Şifre Kasası": "Password Vault", "İptal": "Cancel", "Devam et": "Continue",
    "Uygulama dili": "App language", "Dil": "Language",
    "Hesap bilgilerin tek bir şifreli kasada": "Your account details in one encrypted vault",
    "Kasayı kilitle": "Lock vault", "Kayıtların": "Your entries", "＋  Yeni kayıt": "＋  Add entry",
    "HESAP / SİTE": "ACCOUNT / SITE", "TAKMA AD": "ALIAS", "KULLANICI ADI": "USERNAME",
    "Şifreyi göster": "Show password", "Kaydı sil": "Delete entry",
    "Ana şifreyi değiştir": "Change master password", "Kasana ana şifre koy": "Set your master password",
    "Bu şifre kasanı korur. Unutursan kayıtlarını kurtarmak mümkün olmaz.":
        "This password protects your vault. If you forget it, your entries cannot be recovered.",
    "Ana şifre · en az 12 karakter": "Master password · at least 12 characters",
    "Ana şifreyi tekrar yaz": "Re-enter master password", "Kasayı oluştur": "Create vault",
    "Ana şifre en az 12 karakter olmalı.": "The master password must be at least 12 characters.",
    "İki şifre eşleşmiyor. Tekrar dene.": "The passwords do not match. Try again.",
    "Kasayı aç": "Unlock vault", "Tekrar hoş geldin": "Welcome back",
    "İlk kullanım": "First use", "Yeni kayıt": "New entry",
    "Kayıtlarını açmak için ana şifreni gir.": "Enter your master password to unlock your entries.",
    "Ana şifre": "Master password", "Şifre doğru değil ya da kasa dosyası okunamıyor.":
        "The password is incorrect or the vault file cannot be read.",
    "Bu cihazda şifreli": "Encrypted on this device", "Hesap ekle": "Add an account",
    "Hesap bilgilerini doldur.": "Enter the account details.", "Hesap veya site adı": "Account or website",
    "Takma ad": "Alias", "Kullanıcı adı / e-posta": "Username / email", "Şifre": "Password",
    "Kaydet": "Save", "Hesap adı ve şifre boş bırakılamaz.": "Account name and password cannot be blank.",
    "Önce listeden bir kayıt seç.": "Select an entry first.", "Kayıt bilgileri": "Entry details",
    "Kullanıcı adı": "Username", "Kopyala": "Copy", "Şifre panoya kopyalandı": "Password copied",
    "Seçilen kaydı silmek istiyor musun?": "Delete the selected entry?",
    "Ana şifreyi değiştir": "Change master password",
    "Önce mevcut şifreni doğrula, sonra yeni şifreni iki kez gir.":
        "Verify your current password, then enter your new password twice.",
    "Mevcut ana şifre": "Current master password", "Yeni ana şifre · en az 12 karakter":
        "New master password · at least 12 characters", "Yeni ana şifreyi tekrar yaz": "Re-enter new master password",
    "Şifreyi değiştir": "Change password", "Yeni şifreler eşleşmiyor.": "The new passwords do not match.",
    "Mevcut ana şifre doğru değil.": "The current master password is incorrect.",
    "Yeni şifre kaydedilemedi: ": "Could not save the new password: ",
    "Ana şifren değiştirildi.": "Your master password has been changed.",
    "Kasa kaydedilemedi: ": "Could not save the vault: ",
    "Bir hata oluştu. Ayrıntılar şu dosyaya yazıldı:\n":
        "An error occurred. Details were saved to:\n",
    "Ana şifre penceresi": "Master password window",
}


def load_language():
    try:
        language = json.loads(SETTINGS_PATH.read_text(encoding="utf-8")).get("language")
        return language if language in ("tr", "en") else None
    except (OSError, ValueError, AttributeError):
        return None


def save_language(language):
    SETTINGS_PATH.parent.mkdir(parents=True, exist_ok=True)
    SETTINGS_PATH.write_text(json.dumps({"language": language}), encoding="utf-8")


def choose_language(parent, current="tr"):
    """Show a first-run bilingual language chooser without revealing the vault."""
    window = tk.Toplevel(parent)
    window.title("Uygulama dili / App language")
    window.configure(bg=BG)
    window.resizable(False, False)
    panel = tk.Frame(window, bg=PANEL, padx=26, pady=24, highlightthickness=1, highlightbackground=BORDER)
    panel.pack(fill="both", expand=True, padx=12, pady=12)
    tk.Label(panel, text="Uygulama dili / App language", bg=PANEL, fg=INK,
             font=("Segoe UI", 15, "bold")).pack(anchor="w")
    tk.Label(panel, text="Daha sonra uygulama içinden değiştirebilirsin. / You can change this later in the app.",
             bg=PANEL, fg=MUTED, font=("Segoe UI", 9), wraplength=350, justify="left").pack(anchor="w", pady=(5, 16))
    selected = tk.StringVar(value="English" if current == "en" else "Türkçe")
    choice = ttk.Combobox(panel, textvariable=selected, values=list(LANGUAGES), state="readonly", width=28)
    choice.pack(fill="x", ipady=4)
    result = {"language": None}
    def continue_to_app():
        result["language"] = LANGUAGES[selected.get()]
        window.destroy()
    buttons = tk.Frame(panel, bg=PANEL)
    buttons.pack(fill="x", pady=(20, 0))
    tk.Button(buttons, text="Devam / Continue", command=continue_to_app, width=17, cursor="hand2",
              relief="flat", bg=BLUE, fg="white", activebackground=BLUE_HOVER,
              activeforeground="white", font=("Segoe UI", 9, "bold"), pady=9).pack(side="right")
    window.protocol("WM_DELETE_WINDOW", window.destroy)
    window.update_idletasks()
    x = (window.winfo_screenwidth() - window.winfo_width()) // 2
    y = (window.winfo_screenheight() - window.winfo_height()) // 2
    window.geometry(f"+{max(0, x)}+{max(0, y)}")
    window.wait_visibility()
    window.grab_set()
    parent.wait_window(window)
    return result["language"]


def derive(password: str, salt: bytes) -> bytes:
    return PBKDF2HMAC(algorithm=hashes.SHA256(), length=32, salt=salt,
                      iterations=ITERATIONS).derive(password.encode("utf-8"))


def save_vault(key: bytes, salt: bytes, records: list[dict]) -> None:
    nonce = secrets.token_bytes(12)
    payload = json.dumps(records, ensure_ascii=False).encode("utf-8")
    encrypted = AESGCM(key).encrypt(nonce, payload, MAGIC + salt)
    VAULT_PATH.parent.mkdir(parents=True, exist_ok=True)
    tmp = VAULT_PATH.with_suffix(".tmp")
    tmp.write_bytes(MAGIC + salt + nonce + encrypted)
    os.replace(tmp, VAULT_PATH)


def load_vault(password: str) -> tuple[bytes, bytes, list[dict]]:
    raw = VAULT_PATH.read_bytes()
    if len(raw) < 50 or raw[:5] != MAGIC:
        raise ValueError("Kasa dosyası geçersiz.")
    salt, nonce, ciphertext = raw[5:21], raw[21:33], raw[33:]
    key = derive(password, salt)
    data = AESGCM(key).decrypt(nonce, ciphertext, MAGIC + salt)
    records = json.loads(data.decode("utf-8"))
    if not isinstance(records, list):
        raise ValueError("Kasa içeriği geçersiz.")
    return key, salt, records


class Form(tk.Toplevel):
    """Consistent, centered form dialog with predictable field/button alignment."""
    def __init__(self, parent, title, heading, description, fields, primary="Devam et", language="tr"):
        super().__init__(parent)
        translate = lambda value: ENGLISH.get(value, value) if language == "en" else value
        self.result = None
        self.title(translate(title))
        self.configure(bg=BG)
        self.resizable(False, False)
        # A hidden owner can hide its transient window too. During startup and
        # locking the vault root is intentionally withdrawn, so make this a
        # standalone top-level window until the vault is unlocked.
        if parent.winfo_viewable():
            self.transient(parent)
        outer = tk.Frame(self, bg=PANEL, padx=28, pady=24, highlightthickness=1, highlightbackground=BORDER)
        outer.pack(fill="both", expand=True, padx=14, pady=14)
        tk.Label(outer, text=translate(heading), bg=PANEL, fg=INK, font=("Segoe UI", 17, "bold")).pack(anchor="w")
        tk.Label(outer, text=translate(description), bg=PANEL, fg=MUTED, font=("Segoe UI", 9), wraplength=390,
                 justify="left").pack(anchor="w", pady=(5, 18))
        self.entries = []
        for label, masked in fields:
            tk.Label(outer, text=translate(label), bg=PANEL, fg=INK, font=("Segoe UI", 9, "bold")).pack(anchor="w", pady=(5, 5))
            entry = tk.Entry(outer, show="●" if masked else "", relief="solid", bd=1,
                             highlightthickness=1, highlightcolor=BLUE, highlightbackground=BORDER,
                             font=("Segoe UI", 10), insertbackground=INK)
            entry.pack(fill="x", ipady=8)
            self.entries.append(entry)
        row = tk.Frame(outer, bg=PANEL)
        row.pack(fill="x", pady=(22, 0))
        tk.Button(row, text=translate("İptal"), command=self.cancel, width=12, cursor="hand2", relief="flat",
                  bg="#edf0f5", fg=INK, activebackground="#e2e7ef", font=("Segoe UI", 9, "bold"),
                  pady=9).pack(side="right", padx=(8, 0))
        tk.Button(row, text=translate(primary), command=self.submit, width=15, cursor="hand2", relief="flat",
                  bg=BLUE, fg="white", activebackground=BLUE_HOVER, activeforeground="white",
                  font=("Segoe UI", 9, "bold"), pady=9).pack(side="right")
        self.bind("<Return>", lambda _e: self.submit())
        self.bind("<Escape>", lambda _e: self.cancel())
        self.protocol("WM_DELETE_WINDOW", self.cancel)
        self.update_idletasks()
        x = parent.winfo_rootx() + (parent.winfo_width() - self.winfo_width()) // 2
        y = parent.winfo_rooty() + (parent.winfo_height() - self.winfo_height()) // 2
        if not parent.winfo_viewable():
            x = (self.winfo_screenwidth() - self.winfo_width()) // 2
            y = (self.winfo_screenheight() - self.winfo_height()) // 2
        self.geometry(f"+{max(0, x)}+{max(0, y)}")
        self.wait_visibility()
        self.grab_set()
        if self.entries:
            self.entries[0].focus_set()
        parent.wait_window(self)

    def submit(self):
        self.result = [entry.get() for entry in self.entries]
        self.destroy()

    def cancel(self):
        self.result = None
        self.destroy()


class VaultApp:
    def __init__(self, root: tk.Tk):
        self.root = root
        # Hide the vault until the password prompt succeeds.
        root.withdraw()
        self.language = load_language() or choose_language(root)
        if self.language is None:
            root.destroy()
            return
        save_language(self.language)
        root.title(self.t(APP_NAME))
        root.geometry("860x570")
        root.minsize(720, 480)
        root.configure(bg=BG)
        self.records: list[dict] = []
        self.key = self.salt = None
        self.setup_styles()
        self.build_ui()
        root.protocol("WM_DELETE_WINDOW", self.close)
        self.unlock()

    def t(self, value):
        return ENGLISH.get(value, value) if self.language == "en" else value

    def change_language(self, event=None):
        choice = self.language_selector.get()
        new_language = LANGUAGES.get(choice)
        if not new_language or new_language == self.language:
            return
        self.language = new_language
        save_language(new_language)
        for child in self.root.winfo_children():
            child.destroy()
        self.root.title(self.t(APP_NAME))
        self.build_ui()
        self.refresh()

    def setup_styles(self):
        style = ttk.Style()
        style.theme_use("clam")
        style.configure("Vault.Treeview", background="white", fieldbackground="white", foreground=INK,
                        rowheight=39, font=("Segoe UI", 10), borderwidth=0)
        style.configure("Vault.Treeview.Heading", background="#f5f7fa", foreground=MUTED,
                        font=("Segoe UI", 9, "bold"), relief="flat", padding=(12, 11))
        style.map("Vault.Treeview", background=[("selected", "#e8edff")],
                  foreground=[("selected", INK)])

    def build_ui(self):
        header = tk.Frame(self.root, bg=INK, padx=30, pady=22)
        header.pack(fill="x")
        title_block = tk.Frame(header, bg=INK)
        title_block.pack(side="left")
        tk.Label(title_block, text=self.t("Şifre Kasası"), bg=INK, fg="white",
                 font=("Segoe UI", 20, "bold")).pack(anchor="w")
        tk.Label(title_block, text=self.t("Hesap bilgilerin tek bir şifreli kasada"), bg=INK, fg="#bdc8dc",
                 font=("Segoe UI", 9)).pack(anchor="w", pady=(3, 0))
        self.lock_button = tk.Button(header, text=self.t("Kasayı kilitle"), command=self.lock, cursor="hand2",
                                     relief="flat", bg="#293954", fg="white", activebackground="#3a4a66",
                                     activeforeground="white", font=("Segoe UI", 9, "bold"), padx=15, pady=9)
        self.lock_button.pack(side="right", anchor="center")
        language_box = tk.Frame(header, bg=INK)
        language_box.pack(side="right", padx=(0, 15))
        tk.Label(language_box, text=self.t("Dil"), bg=INK, fg="#bdc8dc",
                 font=("Segoe UI", 9)).pack(side="left", padx=(0, 6))
        self.language_selector = ttk.Combobox(language_box, values=list(LANGUAGES), state="readonly", width=10)
        self.language_selector.set("English" if self.language == "en" else "Türkçe")
        self.language_selector.pack(side="left")
        self.language_selector.bind("<<ComboboxSelected>>", self.change_language)

        content = tk.Frame(self.root, bg=BG, padx=26, pady=22)
        content.pack(fill="both", expand=True)
        tools = tk.Frame(content, bg=BG)
        tools.pack(fill="x", pady=(0, 14))
        tk.Label(tools, text=self.t("Kayıtların"), bg=BG, fg=INK, font=("Segoe UI", 14, "bold")).pack(side="left")
        self.add_button = tk.Button(tools, text=self.t("＋  Yeni kayıt"), command=self.add_record, cursor="hand2",
                                    relief="flat", bg=BLUE, fg="white", activebackground=BLUE_HOVER,
                                    activeforeground="white", font=("Segoe UI", 9, "bold"), padx=16, pady=9)
        self.add_button.pack(side="right")

        table_card = tk.Frame(content, bg=PANEL, highlightthickness=1, highlightbackground=BORDER)
        table_card.pack(fill="both", expand=True)
        columns = ("site", "alias", "user")
        self.table = ttk.Treeview(table_card, columns=columns, show="headings", selectmode="browse",
                                  style="Vault.Treeview")
        self.table.heading("site", text=self.t("HESAP / SİTE"), anchor="w")
        self.table.heading("alias", text=self.t("TAKMA AD"), anchor="w")
        self.table.heading("user", text=self.t("KULLANICI ADI"), anchor="w")
        self.table.column("site", width=260, minwidth=170, stretch=True, anchor="w")
        self.table.column("alias", width=180, minwidth=120, stretch=True, anchor="w")
        self.table.column("user", width=300, minwidth=180, stretch=True, anchor="w")
        scroll = ttk.Scrollbar(table_card, orient="vertical", command=self.table.yview)
        self.table.configure(yscrollcommand=scroll.set)
        self.table.pack(side="left", fill="both", expand=True, padx=(1, 0), pady=1)
        scroll.pack(side="right", fill="y", pady=1)
        self.table.bind("<Double-1>", lambda _e: self.show_password())

        actions = tk.Frame(content, bg=BG)
        actions.pack(fill="x", pady=(14, 0))
        self.action_button(actions, self.t("Şifreyi göster"), self.show_password).pack(side="left")
        self.action_button(actions, self.t("Kaydı sil"), self.delete_record, muted=True).pack(side="left", padx=(9, 0))
        self.action_button(actions, self.t("Ana şifreyi değiştir"), self.change_master_password, muted=True).pack(side="left", padx=(9, 0))
        self.status = tk.Label(actions, text="", bg=BG, fg=MUTED, font=("Segoe UI", 9))
        self.status.pack(side="right")

    @staticmethod
    def action_button(parent, text, command, muted=False):
        bg = "#e9edf4" if muted else "white"
        return tk.Button(parent, text=text, command=command, cursor="hand2", relief="flat", bg=bg,
                         fg=INK, activebackground="#dce3ed", font=("Segoe UI", 9, "bold"),
                         padx=14, pady=9, highlightthickness=1, highlightbackground=BORDER)

    def unlock(self):
        if not self.root.winfo_exists():
            return
        if not VAULT_PATH.exists():
            while self.root.winfo_exists():
                values = Form(self.root, "İlk kullanım", "Kasana ana şifre koy",
                              "Bu şifre kasanı korur. Unutursan kayıtlarını kurtarmak mümkün olmaz.",
                              [("Ana şifre · en az 12 karakter", True), ("Ana şifreyi tekrar yaz", True)],
                              "Kasayı oluştur", language=self.language).result
                if values is None:
                    self.root.destroy()
                    return
                if len(values[0]) < 12:
                    messagebox.showerror(self.t(APP_NAME), self.t("Ana şifre en az 12 karakter olmalı."))
                    continue
                if values[0] != values[1]:
                    messagebox.showerror(self.t(APP_NAME), self.t("İki şifre eşleşmiyor. Tekrar dene."))
                    continue
                self.salt = secrets.token_bytes(16)
                self.key = derive(values[0], self.salt)
                self.records = []
                save_vault(self.key, self.salt, self.records)
                self.refresh()
                self.root.deiconify()
                return
        else:
            while self.root.winfo_exists():
                values = Form(self.root, "Kasayı aç", "Tekrar hoş geldin",
                              "Kayıtlarını açmak için ana şifreni gir.", [("Ana şifre", True)], "Kasayı aç",
                              language=self.language).result
                if values is None:
                    self.root.destroy()
                    return
                try:
                    self.key, self.salt, self.records = load_vault(values[0])
                    self.refresh()
                    self.root.deiconify()
                    return
                except Exception:
                    messagebox.showerror(self.t(APP_NAME), self.t("Şifre doğru değil ya da kasa dosyası okunamıyor."))

    def refresh(self):
        self.table.delete(*self.table.get_children())
        for i, record in enumerate(self.records):
            self.table.insert("", "end", iid=str(i), values=(record["site"], record["alias"], record["username"]))
        if self.language == "en":
            self.status.config(text=f"{len(self.records)} entries · Encrypted on this device")
        else:
            self.status.config(text=f"{len(self.records)} kayıt · Bu cihazda şifreli")

    def add_record(self):
        values = Form(self.root, "Yeni kayıt", "Hesap ekle", "Hesap bilgilerini doldur.",
                      [("Hesap veya site adı", False), ("Takma ad", False),
                       ("Kullanıcı adı / e-posta", False), ("Şifre", True)], "Kaydet",
                      language=self.language).result
        if not values:
            return
        site, alias, username, password = [value.strip() for value in values]
        if not site or not password:
            messagebox.showerror(self.t(APP_NAME), self.t("Hesap adı ve şifre boş bırakılamaz."), parent=self.root)
            return
        self.records.append({"site": site, "alias": alias, "username": username, "password": password})
        self.persist()

    def selected(self):
        selection = self.table.selection()
        if not selection:
            messagebox.showinfo(self.t(APP_NAME), self.t("Önce listeden bir kayıt seç."), parent=self.root)
            return None
        return int(selection[0])

    def show_password(self):
        i = self.selected()
        if i is None:
            return
        record = self.records[i]
        win = tk.Toplevel(self.root)
        win.title(self.t("Kayıt bilgileri"))
        win.configure(bg=PANEL)
        win.resizable(False, False)
        win.transient(self.root)
        win.grab_set()
        box = tk.Frame(win, bg=PANEL, padx=24, pady=22)
        box.pack(fill="both", expand=True)
        tk.Label(box, text=record["site"], bg=PANEL, fg=INK, font=("Segoe UI", 16, "bold")).pack(anchor="w")
        alias_label = "Alias" if self.language == "en" else "Takma ad"
        tk.Label(box, text=f"{alias_label}: {record['alias'] or '—'}", bg=PANEL, fg=MUTED,
                 font=("Segoe UI", 9)).pack(anchor="w", pady=(3, 15))
        tk.Label(box, text=self.t("Kullanıcı adı"), bg=PANEL, fg=INK, font=("Segoe UI", 9, "bold")).pack(anchor="w")
        username = tk.Entry(box, relief="solid", bd=1, font=("Segoe UI", 10), width=45)
        username.insert(0, record["username"])
        username.configure(state="readonly")
        username.pack(fill="x", ipady=8, pady=(5, 13))
        tk.Label(box, text=self.t("Şifre"), bg=PANEL, fg=INK, font=("Segoe UI", 9, "bold")).pack(anchor="w")
        row = tk.Frame(box, bg=PANEL)
        row.pack(fill="x", pady=(5, 0))
        password = tk.Entry(row, relief="solid", bd=1, font=("Segoe UI", 10), width=34)
        password.insert(0, record["password"])
        password.configure(state="readonly")
        password.pack(side="left", fill="x", expand=True, ipady=8)
        def copy():
            self.root.clipboard_clear()
            self.root.clipboard_append(record["password"])
            self.status.config(text=self.t("Şifre panoya kopyalandı"))
        tk.Button(row, text=self.t("Kopyala"), command=copy, cursor="hand2", relief="flat", bg=BLUE, fg="white",
                  activebackground=BLUE_HOVER, activeforeground="white", font=("Segoe UI", 9, "bold"),
                  padx=14, pady=9).pack(side="left", padx=(8, 0))

    def delete_record(self):
        i = self.selected()
        if i is not None and messagebox.askyesno(self.t(APP_NAME), self.t("Seçilen kaydı silmek istiyor musun?"), parent=self.root):
            self.records.pop(i)
            self.persist()

    def change_master_password(self):
        values = Form(self.root, "Ana şifre", "Ana şifreyi değiştir",
                      "Önce mevcut şifreni doğrula, sonra yeni şifreni iki kez gir.",
                      [("Mevcut ana şifre", True), ("Yeni ana şifre · en az 12 karakter", True),
                       ("Yeni ana şifreyi tekrar yaz", True)], "Şifreyi değiştir",
                      language=self.language).result
        if not values:
            return
        old_password, new_password, confirmation = values
        if len(new_password) < 12:
            messagebox.showerror(self.t(APP_NAME), self.t("Yeni ana şifre en az 12 karakter olmalı."), parent=self.root)
            return
        if new_password != confirmation:
            messagebox.showerror(self.t(APP_NAME), self.t("Yeni şifreler eşleşmiyor."), parent=self.root)
            return
        verified_key = derive(old_password, self.salt)
        if not hmac.compare_digest(verified_key, self.key):
            messagebox.showerror(self.t(APP_NAME), self.t("Mevcut ana şifre doğru değil."), parent=self.root)
            return
        new_salt = secrets.token_bytes(16)
        new_key = derive(new_password, new_salt)
        try:
            save_vault(new_key, new_salt, self.records)
        except OSError as error:
            messagebox.showerror(self.t(APP_NAME), self.t("Yeni şifre kaydedilemedi: ") + str(error), parent=self.root)
            return
        self.key, self.salt = new_key, new_salt
        messagebox.showinfo(self.t(APP_NAME), self.t("Ana şifren değiştirildi."), parent=self.root)

    def persist(self):
        try:
            save_vault(self.key, self.salt, self.records)
            self.refresh()
        except OSError as error:
            messagebox.showerror(self.t(APP_NAME), self.t("Kasa kaydedilemedi: ") + str(error), parent=self.root)

    def lock(self):
        self.records = []
        self.key = self.salt = None
        self.root.withdraw()
        self.root.after(100, self.reopen)

    def reopen(self):
        self.unlock()

    def close(self):
        self.records = []
        self.key = self.salt = None
        self.root.destroy()


if __name__ == "__main__":
    crash_log = Path(os.environ.get("LOCALAPPDATA", str(Path.home()))) / "SifreKasasi" / "crash.log"

    def report_error(error_text):
        try:
            crash_log.parent.mkdir(parents=True, exist_ok=True)
            crash_log.write_text(error_text, encoding="utf-8")
        except Exception:
            pass

    root = None
    try:
        root = tk.Tk()

        def report_callback_exception(exc_type, exc_value, exc_tb):
            report_error("".join(traceback.format_exception(exc_type, exc_value, exc_tb)))
            messagebox.showerror(APP_NAME, "Bir hata oluştu. Ayrıntılar şu dosyaya yazıldı:\n" + str(crash_log))

        root.report_callback_exception = report_callback_exception
        VaultApp(root)
        root.mainloop()
    except Exception:
        report_error(traceback.format_exc())
        try:
            if root is not None and root.winfo_exists():
                root.destroy()
        except Exception:
            pass
        ctypes.windll.user32.MessageBoxW(
            None,
            "Uygulama açılırken bir hata oluştu. Ayrıntılar şu dosyaya yazıldı:\n" + str(crash_log),
            APP_NAME,
            0x10,
        )

