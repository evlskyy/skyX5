<p align="center">
  <img src="assets/skyX⁵.svg" alt="skyX⁵, made with 🖤" width="100%">
</p>


[![Python](https://img.shields.io/badge/Python-3.9%2B-3776AB?style=for-the-badge&logo=python&logoColor=white)](https://python.org)
[![Platform](https://img.shields.io/badge/Platform-Kali%20Linux-557C94?style=for-the-badge&logo=linux&logoColor=white)](https://kali.org)
[![License](https://img.shields.io/badge/License-MIT-22c55e?style=for-the-badge)](LICENSE)
[![Version](https://img.shields.io/badge/Version-1.0.0-6366f1?style=for-the-badge)]()

### Professional Web Penetration Testing Framework 🐞
> One tool. Every phase. Professional reports.

**⚠️ FOR AUTHORIZED PENETRATION TESTING ONLY ⚠️**

<p align="center">
  <a href="#bahasa-indonesia"><img alt="Bahasa Indonesia" src="https://img.shields.io/badge/Bahasa_Indonesia-id-6366f1?style=for-the-badge"></a>
  <a href="#english"><img alt="English" src="https://img.shields.io/badge/English-en-3d7fd6?style=for-the-badge"></a>
</p>

**Other language:** [Bahasa Indonesia](README.id.md)

---

<p align="center">
  <img src="assets/skyX-logo.png" alt="skyX⁵, made with 🖤" width="240">
</p>

<a id="bahasa-indonesia"></a>
## 🇮🇩 Bahasa Indonesia

skyX⁵ adalah framework pengujian penetrasi web modular dan async. Ia menggabungkan recon, fingerprinting, pemindaian vuln, pengujian auth, dan audit API ke dalam satu tools dengan laporan HTML/JSON/TXT .

```bash
git clone https://github.com/evlskyy/skyX5.git
cd skyX
sudo bash install.sh
skyX --lang id --help
```

<a id="english"></a>
## 🇬🇧 English

skyX⁵ is a modular, async web penetration testing framework. It combines recon, fingerprinting, vuln scanning, auth testing, and API auditing into one tool with professional HTML/JSON/TXT reports.

```bash
git clone https://github.com/evlskyy/skyX5.git
cd skyX
sudo bash install.sh
skyX --lang en --help
```

---

## ⚙️ Installation

```bash
git clone https://github.com/evlskyy/skyX5.git
cd skyX
sudo bash install.sh
```

Done. The installer handles everything automatically.

---

## 🚀 Usage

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

Choose a language with `skyX --lang id ...` or `skyX --lang en ...`. It can go before or after a command, or set `SKYX_LANG=id` / `SKYX_LANG=en`.

---

## 📋 Commands

| Command | Description |
|---------|-------------|
| `scan` | Full pentest — all 6 modules |
| `headers` | Security headers + score/100 |
| `vuln` | SQLi · XSS · SSRF · CORS · CMDi |
| `subdomains` | DNS brute-force + crt.sh |
| `fingerprint` | CMS · WAF · Frameworks · Paths |
| `api` | IDOR · GraphQL · Mass assignment |
| `list-scans` | View scan history |

---

## 🔍 scan — All Flags

| Flag | Short | Default | Description |
|------|-------|---------|-------------|
| `--output PATH` | `-o` | `./reports` | Report save directory |
| `--threads INT` | `-t` | `10` | Concurrent threads |
| `--wordlist PATH` | `-w` | built-in | Subdomain wordlist |
| `--format [html\|json\|txt]` | `-f` | `html` | Report format |
| `--verbose` | `-v` | off | Detailed output |
| `--skip-subdomains` | — | off | Skip subdomain phase |
| `--skip-vuln` | — | off | Skip vuln scan phase |
| `--skip-auth` | — | off | Skip auth test phase |
| `--skip-api` | — | off | Skip API test phase |

---

## 💡 Examples

```bash
# Full verbose scan
skyX scan https://target.com -v -t 20

# JSON report
skyX scan https://target.com -f json -o ~/reports

# Skip slow subdomain phase
skyX scan https://target.com --skip-subdomains -t 30

# Recon only
skyX scan https://target.com --skip-vuln --skip-auth --skip-api

# Subdomain enum with SecLists
skyX subdomains target.com \
  -w /usr/share/seclists/Discovery/DNS/subdomains-top1million-5000.txt \
  -t 100 -o subs.txt

# Legal practice target
skyX scan http://testphp.vulnweb.com --skip-subdomains -v
```

---

## 🧩 Modules

| Module | Detects |
|--------|---------|
| **headers** | HSTS · CSP · X-Frame-Options · X-Content-Type-Options · Referrer-Policy · Permissions-Policy · COOP · CORP · COEP · Cookie flags · Info-disclosure |
| **subdomains** | DNS brute-force · crt.sh CT logs · Live host detection · IP resolution |
| **fingerprint** | WordPress/Drupal/Joomla · Cloudflare/Akamai/Imperva/ModSecurity · React/Angular/Vue/Laravel/Django · 40+ sensitive paths |
| **vuln** | SQL Injection · XSS · Open Redirect · SSRF · Path Traversal · Command Injection · CORS · Clickjacking |
| **auth** | Default creds · JWT attacks · Session entropy · Brute-force protection |
| **api** | Swagger exposure · IDOR · GraphQL introspection · Mass assignment · Broken auth |

---

## 📁 Structure

```
skyX/
├── main.py                 ← CLI entry point
├── install.sh              ← One-command installer
├── requirements.txt
├── skyX.desktop          ← Desktop app entry
├── assets/
│   ├── skyX.svg          ← App icon
│   └── skyX⁵.svg         ← README banner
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

skyX⁵ is for authorized security testing only. Only test systems you own or have explicit written permission to test. Unauthorized use is illegal.

---

<div align="center">

**skyX⁵ v1.0.0** 

Icon cobra: delapouite, game-icons.net, CC-BY 3.0 | iamsky⁵ made with 🖤

</div>
