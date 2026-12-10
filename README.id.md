<p align="center">
  <img src="assets/skyX⁵.svg" alt="skyX⁵, made with 🖤" width="100%">
</p>

### Framework Penetrasi Web Profesional 🐞

[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Platform](https://img.shields.io/badge/Platform-Kali%20Linux-557C94?style=for-the-badge&logo=linux&logoColor=white)](https://kali.org)
[![License](https://img.shields.io/badge/License-MIT-22c55e?style=for-the-badge)](LICENSE)
[![Version](https://img.shields.io/badge/Version-1.0.0-6366f1?style=for-the-badge)]()

> Satu tools. Setiap fase. Laporan skyX⁵ .

**⚠️ HANYA UNTUK UJI PENETRASI YANG BERIZIN ⚠️**

<p align="center">
  <a href="#bahasa-indonesia"><img alt="Bahasa Indonesia" src="https://img.shields.io/badge/Bahasa_Indonesia-id-6366f1?style=for-the-badge"></a>
  <a href="#english"><img alt="English" src="https://img.shields.io/badge/English-en-3d7fd6?style=for-the-badge"></a>
</p>

**Bahasa lain:** [English](README.en.md)

---

<p align="center">
  <img src="assets/skyX-logo.png" alt="skyX⁵, made with 🖤" width="240">
</p>

## ⚙️ Instalasi

```bash
git clone https://github.com/evlskyy/skyX5.git
cd skyX
sudo bash install.sh
```

Selesai install , Enjoy.

---

## 🚀 Penggunaan

```bash
skyX --help
skyX scan https://target.com
skyX scan https://target.com -v -t 20
skyX headers https://target.com
skyX vuln https://target.com
skyX subdomains target.com
skyX fingerprint https://target.com
skyX api https://target.com
skyX list-scans
```

Untuk memilih bahasa: `skyX --lang id ...` atau `skyX --lang en ...`. Bisa juga sebelum/sesudah perintah, atau set `SKYX_LANG=id` / `SKYX_LANG=en`.

---

## 📋 Perintah

| Perintah | Deskripsi |
|---------|-----------|
| `scan` | Uji penetrasi penuh — semua 6 modul |
| `headers` | Header keamanan + skor/100 |
| `vuln` | SQLi · XSS · SSRF · CORS · CMDi |
| `subdomains` | Brute-force DNS + crt.sh |
| `fingerprint` | CMS · WAF · Framework · Path |
| `api` | IDOR · GraphQL · Mass assignment |
| `list-scans` | Lihat riwayat scan |

---

## 🔍 scan — Semua Flag

| Flag | Singkat | Default | Deskripsi |
|------|-------|---------|-------------|
| `--output PATH` | `-o` | `./reports` | Direktori simpan laporan |
| `--threads INT` | `-t` | `10` | Jumlah thread paralel |
| `--wordlist PATH` | `-w` | built-in | File wordlist subdomain kustom |
| `--format [html\|json\|txt]` | `-f` | `html` | Format output laporan |
| `--verbose` | `-v` | off | Tampilkan output detail setiap fase |
| `--skip-subdomains` | — | off | Lewati fase enumerasi subdomain |
| `--skip-vuln` | — | off | Lewati fase pemindaian kerentanan |
| `--skip-auth` | — | off | Lewati fase pengujian autentikasi |
| `--skip-api` | — | off | Lewati fase pengujian keamanan API |

---

## 💡 Contoh

```bash
# Scan penuh verbose
skyX scan https://target.com -v -t 20

# Laporan JSON
skyX scan https://target.com -f json -o ~/reports

# Lewati fase subdomain lambat
skyX scan https://target.com --skip-subdomains -t 30

# Hanya recon
skyX scan https://target.com --skip-vuln --skip-auth --skip-api

# Enumerasi subdomain dengan SecLists
skyX subdomains target.com \
  -w /usr/share/seclists/Discovery/DNS/subdomains-top1million-5000.txt \
  -t 100 -o subs.txt

# Target legal untuk latihan
skyX scan http://testphp.vulnweb.com --skip-subdomains -v
```

---

## 🧩 Modul

| Modul | Mendeteksi |
|--------|--------|
| **headers** | HSTS · CSP · X-Frame-Options · X-Content-Type-Options · Referrer-Policy · Permissions-Policy · COOP · CORP · COEP · Cookie flags · Info-disclosure |
| **subdomains** | Brute-force DNS · log CT crt.sh · Deteksi host live · Resolusi IP |
| **fingerprint** | WordPress/Drupal/Joomla · Cloudflare/Akamai/Imperva/ModSecurity · React/Angular/Vue/Laravel/Django · 40+ path sensitif |
| **vuln** | SQL Injection · XSS · Open Redirect · SSRF · Path Traversal · Command Injection · CORS · Clickjacking |
| **auth** | Kredensial default · JWT · Entropi session · Perlindungan brute-force |
| **api** | Swagger · IDOR · GraphQL introspection · Mass assignment · Auth broken |

---

## 📁 Struktur

```
skyX/
├── main.py                 ← Entry point CLI
├── install.sh              ← Installer satu perintah
├── requirements.txt
├── skyX.desktop          ← Entry desktop
├── assets/
│   ├── skyX.svg          ← Ikon aplikasi
│   └── skyX⁵.svg         ← Banner README
├── modules/
│   ├── header_checker.py
│   ├── subdomain_enum.py
│   ├── fingerprint.py
│   ├── vuln_scanner.py
│   ├── auth_tester.py
│   ├── api_tester.py
│   └── reporter.py
└── utils/
    ├── db.py
    ├── i18n.py
    └── logger.py
```

---

## 🗑️ Uninstall

```bash
sudo bash /opt/skyX/uninstall.sh
```

---

## ⚖️ Legal

skyX⁵ hanya untuk pengujian keamanan yang berizin. Uji di sistem yang kamu punya atau memiliki izin tertulis eksplisit. Penggunaan tanpa izin ilegal. #DYOR!

---

<div align="center">

**skyX v1.0.0** · Dibangun oleh [HackOps Academy](https://github.com/hackops-academy) · Licensi MIT

Icon cobra: delapouite, game-icons.net, CC-BY 3.0

</div>
