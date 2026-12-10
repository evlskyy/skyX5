#!/usr/bin/env python3
"""skyX — Subdomain Enumeration Module"""
import asyncio, json, os, re, socket
from pathlib import Path
from typing import Dict, List, Optional, Tuple
from urllib.parse import urlparse, quote
import httpx
from rich.console import Console
from rich.table import Table
from rich.progress import Progress, SpinnerColumn, TextColumn, BarColumn, TaskProgressColumn
from rich import box

console = Console()

BUILTIN = [
    "www","mail","ftp","api","app","admin","portal","blog","dev","staging","test",
    "vpn","smtp","pop","imap","ns1","ns2","ns3","webmail","cdn","static","img",
    "images","assets","media","upload","download","files","secure","login","auth",
    "oauth","sso","id","accounts","billing","pay","shop","store","support","help",
    "forum","wiki","docs","documentation","dashboard","monitor","status","health",
    "beta","preview","pre","uat","qa","sandbox","prod","production","live","origin",
    "edge","relay","git","gitlab","jenkins","grafana","kibana","prometheus","metrics",
    "db","database","mysql","postgres","redis","mongo","elastic","api2","api3","v1",
    "v2","v3","graphql","rest","internal","intranet","corp","mobile","m","wap","demo",
    "backup","old","new","web","server","remote","exchange","owa","outlook","mx","mx1",
]

class SubdomainEnumerator:
    def __init__(self, target: str, threads: int = 20,
                 wordlist: Optional[str] = None, verbose: bool = False):
        self.domain   = urlparse(target).netloc or target
        if self.domain.startswith("www."): self.domain = self.domain[4:]
        self.threads  = threads
        self.wordlist = wordlist
        self.verbose  = verbose
        self.found: List[Dict] = []
        self.sem = asyncio.Semaphore(threads)
        self._keys = self._load_keys()

    def _load_keys(self) -> Dict[str, str]:
        keys: Dict[str, str] = {}
        paths = [
            os.environ.get("SKYX_SOURCES_JSON", ""),
            "/home/evilsky/.config/skyx/sources.json",
            "/home/evilsky/spas1xss-data/nexus/sources.json",
        ]
        for raw in paths:
            if not raw:
                continue
            path = Path(raw)
            try:
                if not path.is_file():
                    continue
                data = json.loads(path.read_text())
            except Exception:
                continue
            if not isinstance(data, dict):
                continue
            for key in ("otx_api_key", "otx", "dnsdb_api_key", "dnsdb"):
                value = data.get(key)
                if isinstance(value, str) and value.strip():
                    keys[key] = value.strip()
        return keys

    def _api_key(self, kind: str) -> str:
        if kind == "otx":
            return os.environ.get("OTX_API_KEY", "").strip() or self._keys.get("otx_api_key", "") or self._keys.get("otx", "")
        return os.environ.get("DNSDB_API_KEY", "").strip() or self._keys.get("dnsdb_api_key", "") or self._keys.get("dnsdb", "")

    def _load_words(self) -> List[str]:
        if self.wordlist:
            try:
                with open(self.wordlist) as f:
                    words = [l.strip() for l in f if l.strip()]
                console.print(f"  [green]Loaded {len(words)} words from {self.wordlist}[/green]")
                return words
            except Exception as e:
                console.print(f"  [yellow]Could not load wordlist: {e} — using built-in[/yellow]")
        return BUILTIN

    async def _resolve(self, word: str) -> Optional[Dict]:
        async with self.sem:
            fqdn = f"{word}.{self.domain}"
            try:
                loop = asyncio.get_event_loop()
                ip   = await loop.run_in_executor(None, socket.gethostbyname, fqdn)
                st   = await self._http_status(fqdn)
                if self.verbose:
                    console.print(f"  [green]✓[/green] {fqdn} → {ip} ({st})")
                return {"subdomain":fqdn,"ip":ip,"status":st,"source":"bruteforce"}
            except Exception:
                return None

    async def _http_status(self, fqdn: str) -> str:
        for scheme in ["https","http"]:
            try:
                async with httpx.AsyncClient(timeout=4, verify=False,
                                             follow_redirects=True) as c:
                    r = await c.get(f"{scheme}://{fqdn}")
                    return str(r.status_code)
            except Exception:
                pass
        return "No HTTP"

    async def _crtsh(self) -> List[str]:
        console.print(f"  [cyan]Querying crt.sh for {self.domain}...[/cyan]")
        try:
            async with httpx.AsyncClient(timeout=15) as c:
                r = await c.get(f"https://crt.sh/?q=%.{self.domain}&output=json",
                                headers={"User-Agent":"skyX/1.0"})
                if r.status_code == 200:
                    names = []
                    for e in r.json():
                        for n in e.get("name_value","").split("\n"):
                            n = n.strip().lstrip("*.")
                            if n.endswith(f".{self.domain}") and n not in names:
                                names.append(n)
                    console.print(f"  [green]crt.sh returned {len(names)} entries[/green]")
                    return names
        except Exception as e:
            console.print(f"  [yellow]crt.sh failed: {e}[/yellow]")
        return []

    async def _hackertarget(self) -> List[Tuple[str, str]]:
        console.print(f"  [cyan]Querying Hackertarget for {self.domain}...[/cyan]")
        try:
            async with httpx.AsyncClient(timeout=20, follow_redirects=True) as c:
                r = await c.get("https://api.hackertarget.com/hostsearch/",
                                params={"q": self.domain},
                                headers={"User-Agent": "skyX/1.0"})
                if r.status_code != 200:
                    console.print(f"  [yellow]Hackertarget HTTP {r.status_code}[/yellow]")
                    return []
                text = r.text.strip()
                if "API count exceeded" in text or text.lower().startswith("error"):
                    console.print("  [yellow]Hackertarget rate-limited or invalid query[/yellow]")
                    return []
                found: List[Tuple[str, str]] = []
                for line in text.splitlines():
                    parts = [p.strip() for p in line.split(",")]
                    if len(parts) >= 2 and parts[0].endswith(f".{self.domain}"):
                        found.append((parts[0], parts[1]))
                console.print(f"  [green]Hackertarget returned {len(found)} entries[/green]")
                return found
        except Exception as e:
            console.print(f"  [yellow]Hackertarget failed: {e}[/yellow]")
        return []

    async def _otx(self) -> List[Tuple[str, str]]:
        key = os.environ.get("OTX_API_KEY", "").strip()
        if not key:
            console.print("  [yellow]OTX skipped: OTX_API_KEY not set[/yellow]")
            return []
        console.print(f"  [cyan]Querying OTX for {self.domain}...[/cyan]")
        try:
            async with httpx.AsyncClient(timeout=20) as c:
                r = await c.get(
                    f"https://otx.alienvault.com/api/v1/indicators/domain/{quote(self.domain, safe='')}/passive_dns",
                    headers={"X-OTX-API-KEY": key, "User-Agent": "skyX/1.0"},
                )
                if r.status_code != 200:
                    console.print(f"  [yellow]OTX HTTP {r.status_code}[/yellow]")
                    return []
                found: List[Tuple[str, str]] = []
                for e in r.json().get("passive_dns", []):
                    host = str(e.get("hostname") or "").strip().lower().rstrip(".")
                    ip = str(e.get("ip_address") or "").strip()
                    if host and host.endswith(f".{self.domain}"):
                        found.append((host, ip))
                console.print(f"  [green]OTX returned {len(found)} entries[/green]")
                return found
        except Exception as e:
            console.print(f"  [yellow]OTX failed: {e}[/yellow]")
        return []

    @staticmethod
    def _collect_dnsdb(value, domain: str, out: set) -> None:
        if isinstance(value, dict):
            for key, item in value.items():
                if str(key).lower() in ("name", "host", "hostname", "dnsname", "subdomain") and isinstance(item, str):
                    candidate = item.strip().lower().rstrip(".")
                    if candidate.endswith(f".{domain}") and "*" not in candidate and candidate != domain:
                        out.add(candidate)
                else:
                    SubdomainEnumerator._collect_dnsdb(item, domain, out)
        elif isinstance(value, list):
            for item in value:
                SubdomainEnumerator._collect_dnsdb(item, domain, out)

    async def _dnsdb(self) -> List[Tuple[str, str]]:
        key = self._api_key("dnsdb")
        if not key:
            console.print("  [yellow]DNSDB skipped: DNSDB_API_KEY not set[/yellow]")
            return []
        console.print(f"  [cyan]Querying DNSDB for {self.domain}...[/cyan]")
        url = f"https://api.dnsdb.info/dnsdb/v2/lookup/rrset/name/*.{self.domain}?limit=10000"
        try:
            async with httpx.AsyncClient(timeout=25) as c:
                r = await c.get(url, headers={
                    "X-API-Key": key,
                    "Accept": "application/x-ndjson",
                    "User-Agent": "skyX/1.0",
                })
                if r.status_code != 200:
                    console.print(f"  [yellow]DNSDB HTTP {r.status_code}[/yellow]")
                    return []
                names = set()
                for line in r.text.splitlines():
                    line = line.strip()
                    if not line:
                        continue
                    try:
                        self._collect_dnsdb(json.loads(line), self.domain, names)
                    except Exception:
                        continue
                if not names:
                    try:
                        self._collect_dnsdb(r.json(), self.domain, names)
                    except Exception:
                        pass
                console.print(f"  [green]DNSDB returned {len(names)} entries[/green]")
                return sorted((name, "") for name in names)
        except Exception as e:
            console.print(f"  [yellow]DNSDB failed: {e}[/yellow]")
        return []

    async def _rapiddns(self) -> List[str]:
        console.print(f"  [cyan]Querying RapidDNS for {self.domain}...[/cyan]")
        try:
            async with httpx.AsyncClient(timeout=20, follow_redirects=True) as c:
                r = await c.get(
                    f"https://rapiddns.io/subdomain/{self.domain}",
                    params={"full": "1"},
                    headers={"User-Agent": "Mozilla/5.0 skyX/1.0"},
                )
                if r.status_code != 200:
                    console.print(f"  [yellow]RapidDNS HTTP {r.status_code}[/yellow]")
                    return []
                pattern = re.compile(
                    r"(?<![A-Za-z0-9._-])([A-Za-z0-9_-]+(?:\.[A-Za-z0-9_-]+)*\."
                    + re.escape(self.domain)
                    + r")(?![A-Za-z0-9.-])"
                )
                names = {m.group(1).lower().rstrip(".") for m in pattern.finditer(r.text)}
                names = {n for n in names if n != self.domain and n.endswith(f".{self.domain}")}
                console.print(f"  [green]RapidDNS returned {len(names)} entries[/green]")
                return sorted(names)
        except Exception as e:
            console.print(f"  [yellow]RapidDNS failed: {e}[/yellow]")
        return []

    async def _resolve_passive(self, entries: Dict[str, Tuple[str, str]]) -> List[Dict]:
        async def one(fqdn: str, ip: str, source: str) -> Dict:
            async with self.sem:
                if not ip:
                    try:
                        loop = asyncio.get_event_loop()
                        ip = await loop.run_in_executor(None, socket.gethostbyname, fqdn)
                    except Exception:
                        return {"subdomain": fqdn, "ip": "-", "status": "No DNS", "source": source}
                st = await self._http_status(fqdn)
                return {"subdomain": fqdn, "ip": ip, "status": st, "source": source}

        return await asyncio.gather(
            *[one(fqdn, ip, source) for fqdn, (ip, source) in entries.items()]
        )

    async def enumerate(self) -> List[Dict]:
        console.print(f"\n[bold cyan]🌐 Subdomain Enumeration:[/bold cyan] [white]{self.domain}[/white]")
        words = self._load_words()

        ct_names = await self._crtsh()
        ht_pairs = await self._hackertarget()
        otx_pairs = await self._otx()
        dnsdb_pairs = await self._dnsdb()
        rapid_names = await self._rapiddns()

        passive: Dict[str, Tuple[str, str]] = {}
        for name in ct_names:
            passive.setdefault(name, ("", "crt.sh"))
        for name, ip in ht_pairs:
            passive.setdefault(name, (ip, "Hackertarget"))
        for name, ip in otx_pairs:
            passive.setdefault(name, (ip, "OTX"))
        for name, ip in dnsdb_pairs:
            passive.setdefault(name, (ip, "DNSDB"))
        for name in rapid_names:
            passive.setdefault(name, ("", "RapidDNS"))

        passive_results = await self._resolve_passive(passive) if passive else []

        with Progress(SpinnerColumn(), TextColumn("[progress.description]{task.description}"),
                      BarColumn(), TaskProgressColumn(), console=console) as prog:
            task = prog.add_task("[cyan]Resolving...", total=len(words))
            tasks  = [self._resolve(w) for w in words]
            brute_results = []
            for coro in asyncio.as_completed(tasks):
                r = await coro
                if r: brute_results.append(r)
                prog.advance(task)

        results = list(passive_results) + brute_results

        seen, unique = set(), []
        for r in results:
            if r["subdomain"] not in seen:
                seen.add(r["subdomain"])
                unique.append(r)
        self.found = sorted(unique, key=lambda x: x["subdomain"])

        console.print(f"\n[bold green]Found {len(self.found)} subdomains[/bold green]")
        if self.found:
            t = Table(box=box.ROUNDED, border_style="cyan", show_lines=True)
            t.add_column("Subdomain", style="cyan",  min_width=30)
            t.add_column("IP",        style="white")
            t.add_column("Status",    justify="center")
            t.add_column("Source",    style="dim")
            for s in self.found:
                st = s["status"]
                sc = "green" if st.startswith("2") else "yellow" if st.startswith("3") else "red"
                t.add_row(s["subdomain"], s["ip"], f"[{sc}]{st}[/{sc}]", s["source"])
            console.print(t)
        return self.found
