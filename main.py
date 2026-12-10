#!/usr/bin/env python3
"""
skyX - Professional Web Penetration Testing Framework
Author  : HackOps Academy
GitHub  : https://github.com/evlskyy/skyX⁵
Version : 1.0.0
License : MIT
"""
import asyncio, sys, os
from datetime import datetime
from pathlib import Path

ROOT = Path(__file__).resolve().parent
sys.path.insert(0, str(ROOT))

from utils.i18n import set_language, t

def _extract_lang_argv(argv):
    """Pull --lang/-l/--lang=id out of argv so Typer never sees it."""
    lang = None
    out = []
    i = 0
    while i < len(argv):
        arg = argv[i]
        if arg in ("--lang", "-l") and i + 1 < len(argv):
            lang = argv[i + 1]
            i += 2
            continue
        if arg.startswith("--lang="):
            lang = arg.split("=", 1)[1]
            i += 1
            continue
        out.append(arg)
        i += 1
    return out, lang

sys.argv, _cli_lang = _extract_lang_argv(sys.argv)
set_language(_cli_lang or os.environ.get("SKYX_LANG", "en"))

# Optional upstream proxy (set by the spas1XSS dashboard as SKYX_PROXY).
# httpx does not read proxy env vars, so patch AsyncClient to inject it.
SKYX_PROXY = os.environ.get("SKYX_PROXY", "").strip()
if SKYX_PROXY:
    import httpx as _httpx
    _BaseAsyncClient = _httpx.AsyncClient

    class _ProxyAsyncClient(_BaseAsyncClient):
        def __init__(self, *args, **kwargs):
            kwargs.setdefault("proxy", SKYX_PROXY)
            super().__init__(*args, **kwargs)

    _httpx.AsyncClient = _ProxyAsyncClient

if len(sys.argv) == 1 and sys.stdin.isatty():
    from rich.prompt import Prompt
    _choice = Prompt.ask(
        f"[bold #6366f1]{t('lang_prompt')}[/bold #6366f1]\n"
        f"[dim]{t('lang_choice')}[/dim]",
        choices=["1", "2"], default="1")
    set_language("id" if _choice == "1" else "en")

# ── Intercept --help / no args BEFORE typer so we show our custom menu ────────
if len(sys.argv) == 1 or (len(sys.argv) == 2 and sys.argv[1] in ("--help", "-h", "help")):
    from rich.console import Console
    from rich.panel   import Panel
    from rich.table   import Table
    from rich         import box
    c = Console()

    BANNER = "skyX"

    c.print(f"\n[bold #6366f1]{BANNER}[/bold #6366f1]")
    c.print(Panel(
        f"[bold green]v1.0.0[/bold green]  [dim]│[/dim]  "
        f"[#a5b4fc]{t('banner_tagline')}[/#a5b4fc]  "
        f"[dim]│[/dim]  [yellow]{t('banner_authorized')}[/yellow]  "
        f"[dim]│[/dim]  [dim]{t('banner_github')}[/dim]",
        border_style="#6366f1", padding=(0,2)))
    c.print()

    # About
    c.print(Panel(
        f"[white]{t('about_body')}[/white]",
        title=f"[bold #a5b4fc]{t('about_title')}[/bold #a5b4fc]",
        border_style="#4338ca", padding=(0,2)))
    c.print()
    c.print(f"[dim]{t('lang_hint')}[/dim]")
    c.print()

    # Commands
    ct = Table(box=box.ROUNDED, border_style="#6366f1", header_style="bold #6366f1",
               title=f"[bold #6366f1]{t('commands_title')}[/bold #6366f1]",
               title_justify="left", padding=(0,1), show_lines=True, min_width=88)
    ct.add_column(t('col_command'),      style="bold #a5b4fc", min_width=14, no_wrap=True)
    ct.add_column(t('col_description'),  style="white",        min_width=48)
    ct.add_column(t('col_example'),      style="dim yellow",   min_width=36)
    ct.add_row("scan",        t('cmd_scan_desc'),       "skyX scan https://target.com")
    ct.add_row("headers",     t('cmd_headers_desc'),   "skyX headers https://target.com")
    ct.add_row("vuln",        t('cmd_vuln_desc'),   "skyX vuln https://target.com")
    ct.add_row("subdomains",  t('cmd_subdomains_desc'), "skyX subdomains target.com")
    ct.add_row("fingerprint", t('cmd_fingerprint_desc'), "skyX fingerprint https://target.com")
    ct.add_row("api",         t('cmd_api_desc'),      "skyX api https://target.com")
    ct.add_row("list-scans",  t('cmd_list_scans_desc'),  "skyX list-scans")
    c.print(ct)
    c.print()

    # Scan flags
    sf = Table(box=box.SIMPLE_HEAVY, border_style="yellow", header_style="bold yellow",
               title=f"[bold yellow]{t('scan_flags_title')}[/bold yellow]",
               title_justify="left", padding=(0,1), show_lines=True, min_width=88)
    sf.add_column(t('col_flag'),                  style="bold green", min_width=26, no_wrap=True)
    sf.add_column(t('col_short'),                 style="#a5b4fc",    min_width=6,  no_wrap=True)
    sf.add_column(t('col_default'),              style="dim",        min_width=12)
    sf.add_column(t('col_description'),          style="white",      min_width=42)
    sf.add_row("--output PATH",           "-o", "./reports", t('flag_output_desc'))
    sf.add_row("--threads INT",           "-t", "10",        t('flag_threads_desc'))
    sf.add_row("--wordlist PATH",         "-w", "built-in",  t('flag_wordlist_desc'))
    sf.add_row("--format [html|json|txt]","-f", "html",      t('flag_format_desc'))
    sf.add_row("--verbose",               "-v", "off",       t('flag_verbose_desc'))
    sf.add_row("--skip-subdomains",       "—",  "off",       t('flag_skip_subdomains_desc'))
    sf.add_row("--skip-vuln",             "—",  "off",       t('flag_skip_vuln_desc'))
    sf.add_row("--skip-auth",             "—",  "off",       t('flag_skip_auth_desc'))
    sf.add_row("--skip-api",              "—",  "off",       t('flag_skip_api_desc'))
    c.print(sf)
    c.print()

    # Other flags
    of = Table(box=box.SIMPLE_HEAVY, border_style="#a5b4fc", header_style="bold #a5b4fc",
               title=f"[bold #a5b4fc]{t('other_flags_title')}[/bold #a5b4fc]",
               title_justify="left", padding=(0,1), show_lines=True, min_width=88)
    of.add_column("Command",     style="bold #a5b4fc", min_width=14, no_wrap=True)
    of.add_column("Flag",        style="bold green",   min_width=20, no_wrap=True)
    of.add_column("Short",       style="#a5b4fc",      min_width=6,  no_wrap=True)
    of.add_column("Default",     style="dim",          min_width=10)
    of.add_column(t('col_description'), style="white",      min_width=34)
    of.add_row("subdomains","--threads INT",   "-t","20",      t('other_sub_threads_desc'))
    of.add_row("subdomains","--wordlist PATH", "-w","built-in","Custom wordlist path")
    of.add_row("subdomains","--output PATH",   "-o","none",    t('other_sub_output_desc'))
    of.add_row("subdomains","--verbose",       "-v","off",     t('other_sub_verbose_desc'))
    of.add_row("──────────","─────────────────","─", "────────","──────────────────────────────────")
    of.add_row("vuln",      "--threads INT",   "-t","10",      t('other_vuln_threads_desc'))
    of.add_row("vuln",      "--verbose",       "-v","off",     t('other_vuln_verbose_desc'))
    of.add_row("──────────","─────────────────","─", "────────","──────────────────────────────────")
    of.add_row("headers",   "--verbose",       "-v","off",     t('other_headers_verbose_desc'))
    of.add_row("──────────","─────────────────","─", "────────","──────────────────────────────────")
    of.add_row("fingerprint","--verbose",      "-v","off",     t('other_fp_verbose_desc'))
    of.add_row("──────────","─────────────────","─", "────────","──────────────────────────────────")
    of.add_row("api",       "--spec URL/PATH", "-s","auto",    t('other_api_spec_desc'))
    of.add_row("api",       "--verbose",       "-v","off",     t('other_api_verbose_desc'))
    c.print(of)
    c.print()

    # Examples
    c.print(Panel(
        "[dim]# Full scan — verbose, 20 threads[/dim]\n"
        "[bold green]skyX scan https://target.com -v -t 20[/bold green]\n\n"
        "[dim]# Full scan — JSON report to custom folder[/dim]\n"
        "[bold green]skyX scan https://target.com -f json -o ~/reports[/bold green]\n\n"
        "[dim]# Fast scan — skip subdomains (slowest phase)[/dim]\n"
        "[bold green]skyX scan https://target.com --skip-subdomains -t 30[/bold green]\n\n"
        "[dim]# Recon only — no vuln/auth/api[/dim]\n"
        "[bold green]skyX scan https://target.com --skip-vuln --skip-auth --skip-api[/bold green]\n\n"
        "[dim]# Subdomain enum with SecLists[/dim]\n"
        "[bold green]skyX subdomains target.com -w /usr/share/seclists/Discovery/DNS/subdomains-top1million-5000.txt -t 100[/bold green]\n\n"
        "[dim]# Vulnerability scan only[/dim]\n"
        "[bold green]skyX vuln https://target.com -v -t 15[/bold green]\n\n"
        "[dim]# Security headers check[/dim]\n"
        "[bold green]skyX headers https://target.com -v[/bold green]\n\n"
        "[dim]# API test with Swagger spec[/dim]\n"
        "[bold green]skyX api https://target.com -s https://target.com/swagger.json -v[/bold green]\n\n"
        "[dim]# Legal practice target[/dim]\n"
        "[bold green]skyX scan http://testphp.vulnweb.com --skip-subdomains -v[/bold green]",
        title=f"[bold green]{t('examples_title')}[/bold green]",
        border_style="green", padding=(1,2)))
    c.print()

    # Modules
    mt = Table(box=box.ROUNDED, border_style="dim", header_style="bold white",
               title=f"[bold white]{t('modules_title')}[/bold white]",
               title_justify="left", padding=(0,1), show_lines=True, min_width=88)
    mt.add_column(t('col_module'),   style="bold #a5b4fc", min_width=14, no_wrap=True)
    mt.add_column(t('col_detects'),  style="white",        min_width=70)
    mt.add_row("headers",     t('module_headers_desc'))
    mt.add_row("subdomains",  t('module_subdomains_desc'))
    mt.add_row("fingerprint", t('module_fingerprint_desc'))
    mt.add_row("vuln",        t('module_vuln_desc'))
    mt.add_row("auth",        t('module_auth_desc'))
    mt.add_row("api",         t('module_api_desc'))
    c.print(mt)
    c.print()

    # Reports & Legal
    c.print(Panel(
        f"{t('reports_html')}\n"
        f"{t('reports_json')}\n"
        f"{t('reports_txt')}\n\n"
        f"[dim]Reports:[/dim] [yellow]./reports/[/yellow]   "
        f"[dim]History:[/dim] [yellow]~/.skyX/scans.db[/yellow]   "
        f"[dim]Uninstall:[/dim] [yellow]sudo bash /opt/skyX/uninstall.sh[/yellow]",
        title=f"[bold #6366f1]{t('reports_title')}[/bold #6366f1]",
        border_style="#4338ca", padding=(0,2)))
    c.print()

    c.print(Panel(
        f"[dim]{t('legal_body')}[/dim]",
        title=f"[bold red]{t('legal_title')}[/bold red]",
        border_style="red", padding=(0,2)))
    c.print()
    sys.exit(0)

# ── Version flag ──────────────────────────────────────────────────────────────
if len(sys.argv) == 2 and sys.argv[1] in ("--version", "-V"):
    from rich.console import Console
    Console().print("[bold #6366f1]skyX[/bold #6366f1] [bold green]v1.0.0[/bold green]")
    sys.exit(0)

# ── Normal imports (only when actually running a command) ─────────────────────
import typer
from rich.console import Console
from rich.panel   import Panel
from rich.table   import Table
from rich         import box

from modules.subdomain_enum import SubdomainEnumerator
from modules.fingerprint    import WebFingerprinter
from modules.vuln_scanner   import VulnerabilityScanner
from modules.auth_tester    import AuthTester
from modules.api_tester     import APITester
from modules.reporter       import ReportGenerator
from modules.header_checker import HeaderChecker
from utils.db               import Database
from utils.logger           import setup_logger

console = Console()
logger  = setup_logger()

app = typer.Typer(
    name="skyX",
    add_completion=False,
    invoke_without_command=True,
    no_args_is_help=False,
    rich_markup_mode=None,
)

BANNER = "skyX"

def print_banner():
    console.print(f"\n[bold #6366f1]{BANNER}[/bold #6366f1]")
    console.print(Panel(
        f"[bold green]v1.0.0[/bold green]  [dim]│[/dim]  "
        f"[#a5b4fc]{t('banner_tagline')}[/#a5b4fc]  "
        f"[dim]│[/dim]  [yellow]{t('banner_authorized')}[/yellow]  "
        f"[dim]│[/dim]  [dim]{t('banner_github')}[/dim]",
        border_style="#6366f1", padding=(0,2)))
    console.print()

def normalize(target: str) -> str:
    if not target.startswith(("http://","https://")):
        return f"https://{target}"
    return target

@app.callback()
def root(ctx: typer.Context):
    if ctx.invoked_subcommand is None:
        raise typer.Exit()

# ══ scan ══════════════════════════════════════════════════════════════════════
@app.command("scan", help="Run a full penetration test — all 6 modules — against the target.")
def full_scan(
    target:          str  = typer.Argument(..., metavar="TARGET"),
    output:          str  = typer.Option("./reports","--output",         "-o"),
    threads:         int  = typer.Option(10,        "--threads",         "-t"),
    wordlist:        str  = typer.Option(None,      "--wordlist",        "-w"),
    report_format:   str  = typer.Option("html",    "--format",          "-f"),
    verbose:         bool = typer.Option(False,     "--verbose",         "-v"),
    skip_subdomains: bool = typer.Option(False,     "--skip-subdomains"     ),
    skip_vuln:       bool = typer.Option(False,     "--skip-vuln"           ),
    skip_auth:       bool = typer.Option(False,     "--skip-auth"           ),
    skip_api:        bool = typer.Option(False,     "--skip-api"            ),
):
    print_banner()
    target = normalize(target)
    cfg = Table(box=box.SIMPLE, show_header=False, padding=(0,1))
    cfg.add_column(style="bold green", min_width=14)
    cfg.add_column(style="#a5b4fc")
    cfg.add_row(t('cfg_target'),  target)
    cfg.add_row(t('cfg_output'),  output)
    cfg.add_row(t('cfg_threads'), str(threads))
    cfg.add_row(t('cfg_format'),  report_format)
    cfg.add_row(t('cfg_verbose'), "yes" if verbose else "no")
    skipped = [s for s,f in [("subdomains",skip_subdomains),("vuln",skip_vuln),
                               ("auth",skip_auth),("api",skip_api)] if f]
    if skipped: cfg.add_row(t('cfg_skipping'), ", ".join(skipped))
    console.print(Panel(cfg, title=f"[bold yellow]{t('scan_config_title')}[/bold yellow]", border_style="yellow"))
    console.print()

    db      = Database()
    scan_id = db.create_scan(target)
    results = {
        "target":target,"scan_id":scan_id,"start_time":datetime.now().isoformat(),
        "subdomains":[],"fingerprint":{},"vulnerabilities":[],
        "auth_findings":[],"api_findings":[],"header_findings":[],
    }
    asyncio.run(_run(target,results,db,scan_id,threads,wordlist,
                     skip_subdomains,skip_vuln,skip_auth,skip_api,
                     verbose,output,report_format))

async def _run(target,results,db,scan_id,threads,wordlist,
               skip_subdomains,skip_vuln,skip_auth,skip_api,verbose,output,fmt):
    console.rule("[bold yellow]🔍 Phase 1 of 6 — Security Headers[/bold yellow]")
    results["header_findings"] = await HeaderChecker(target,verbose=verbose).check_all()
    db.save_findings(scan_id,"headers",results["header_findings"])

    if not skip_subdomains:
        console.rule("[bold yellow]🌐 Phase 2 of 6 — Subdomain Enumeration[/bold yellow]")
        results["subdomains"] = await SubdomainEnumerator(target,threads=threads,
                                    wordlist=wordlist,verbose=verbose).enumerate()
        db.save_findings(scan_id,"subdomains",results["subdomains"])
    else:
        console.print("[dim]⏭  Phase 2 skipped[/dim]")

    console.rule("[bold yellow]🔎 Phase 3 of 6 — Web Fingerprinting[/bold yellow]")
    results["fingerprint"] = await WebFingerprinter(target,verbose=verbose).fingerprint()
    db.save_findings(scan_id,"fingerprint",[results["fingerprint"]])

    if not skip_vuln:
        console.rule("[bold yellow]💥 Phase 4 of 6 — Vulnerability Scanning[/bold yellow]")
        results["vulnerabilities"] = await VulnerabilityScanner(target,threads=threads,
                                          verbose=verbose).scan_all()
        db.save_findings(scan_id,"vulnerabilities",results["vulnerabilities"])
    else:
        console.print("[dim]⏭  Phase 4 skipped[/dim]")

    if not skip_auth:
        console.rule("[bold yellow]🔐 Phase 5 of 6 — Authentication Testing[/bold yellow]")
        results["auth_findings"] = await AuthTester(target,verbose=verbose).test_all()
        db.save_findings(scan_id,"auth",results["auth_findings"])
    else:
        console.print("[dim]⏭  Phase 5 skipped[/dim]")

    if not skip_api:
        console.rule("[bold yellow]🔌 Phase 6 of 6 — API Security Testing[/bold yellow]")
        results["api_findings"] = await APITester(target,verbose=verbose).test_all()
        db.save_findings(scan_id,"api",results["api_findings"])
    else:
        console.print("[dim]⏭  Phase 6 skipped[/dim]")

    console.rule("[bold green]📊 Generating Report[/bold green]")
    results["end_time"] = datetime.now().isoformat()
    path = ReportGenerator(results,output_dir=output).generate(format=fmt)
    _summary(results, path)
    db.complete_scan(scan_id)

def _summary(results, path):
    console.print(); console.rule(f"[bold green]{t('scan_complete')}[/bold green]")
    v = results.get("vulnerabilities",[])
    summary = Table(title=t('summary_title'),box=box.DOUBLE_EDGE,border_style="green",show_lines=True,min_width=55)
    summary.add_column("Category",style="#a5b4fc",min_width=26)
    summary.add_column("Count",style="white",justify="center",min_width=8)
    summary.add_column("Details",style="dim",min_width=26)
    summary.add_row(t('sum_subdomains'),  str(len(results.get("subdomains",[]))),"Active hosts")
    summary.add_row(t('sum_vulns'),       str(len(v)),"All severities")
    summary.add_row(f"[bold red]{t('sum_critical')}[/bold red]",str(sum(1 for x in v if x.get("severity")=="CRITICAL")),t('sum_immediate'))
    summary.add_row(f"[red]{t('sum_high')}[/red]",             str(sum(1 for x in v if x.get("severity")=="HIGH")),t('sum_high_priority'))
    summary.add_row(f"[yellow]{t('sum_medium')}[/yellow]",     str(sum(1 for x in v if x.get("severity")=="MEDIUM")),t('sum_should_fix'))
    summary.add_row(f"[cyan]{t('sum_low')}[/cyan]",            str(sum(1 for x in v if x.get("severity")=="LOW")),t('sum_best_practice'))
    summary.add_row(t('sum_headers'),     str(len(results.get("header_findings",[]))),t('sum_misconfigs'))
    summary.add_row(t('sum_auth'),        str(len(results.get("auth_findings",[]))),t('sum_auth_issues'))
    summary.add_row(t('sum_api'),         str(len(results.get("api_findings",[]))),t('sum_api_issues'))
    console.print(summary)
    console.print(f"\n[bold green]{t('report_label')}[/bold green] [#a5b4fc]{path}[/#a5b4fc]\n")

# ══ subdomains ════════════════════════════════════════════════════════════════
@app.command("subdomains",help="Enumerate subdomains via DNS brute-force + certificate transparency.")
def cmd_subdomains(
    target:   str  = typer.Argument(...,metavar="DOMAIN"),
    threads:  int  = typer.Option(20,  "--threads", "-t"),
    wordlist: str  = typer.Option(None,"--wordlist","-w"),
    output:   str  = typer.Option(None,"--output",  "-o"),
    verbose:  bool = typer.Option(False,"--verbose", "-v"),
):
    print_banner()
    asyncio.run(_subdomains(target,threads,wordlist,output,verbose))

async def _subdomains(target,threads,wordlist,output,verbose):
    target = normalize(target)
    subs   = await SubdomainEnumerator(target,threads=threads,wordlist=wordlist,verbose=verbose).enumerate()
    if output:
        with open(output,"w") as f:
            for s in subs: f.write(f"{s['subdomain']}\t{s['ip']}\t{s['status']}\n")
        console.print(f"[green]✓ Saved to {output}[/green]")

# ══ vuln ══════════════════════════════════════════════════════════════════════
@app.command("vuln",help="Scan for vulnerabilities: SQLi, XSS, SSRF, CORS, Path Traversal, CMDi.")
def cmd_vuln(
    target:  str  = typer.Argument(...,metavar="TARGET"),
    threads: int  = typer.Option(10,  "--threads","-t"),
    verbose: bool = typer.Option(False,"--verbose","-v"),
):
    print_banner()
    asyncio.run(VulnerabilityScanner(normalize(target),threads=threads,verbose=verbose).scan_all())

# ══ headers ═══════════════════════════════════════════════════════════════════
@app.command("headers",help="Analyse HTTP security headers and score the target out of 100.")
def cmd_headers(
    target:  str  = typer.Argument(...,metavar="TARGET"),
    verbose: bool = typer.Option(False,"--verbose","-v"),
):
    print_banner()
    asyncio.run(HeaderChecker(normalize(target),verbose=verbose).check_all())

# ══ fingerprint ═══════════════════════════════════════════════════════════════
@app.command("fingerprint",help="Detect CMS, WAF, frameworks, server tech and exposed sensitive files.")
def cmd_fingerprint(
    target:  str  = typer.Argument(...,metavar="TARGET"),
    verbose: bool = typer.Option(False,"--verbose","-v"),
):
    print_banner()
    asyncio.run(WebFingerprinter(normalize(target),verbose=verbose).fingerprint())

# ══ api ═══════════════════════════════════════════════════════════════════════
@app.command("api",help="Test API security: IDOR, GraphQL, mass assignment, broken auth.")
def cmd_api(
    target:  str  = typer.Argument(...,metavar="TARGET"),
    spec:    str  = typer.Option(None, "--spec",   "-s"),
    verbose: bool = typer.Option(False,"--verbose","-v"),
):
    print_banner()
    asyncio.run(APITester(normalize(target),spec_url=spec,verbose=verbose).test_all())

# ══ list-scans ════════════════════════════════════════════════════════════════
@app.command("list-scans",help="Show all previous scans stored in ~/.skyX/scans.db")
def cmd_list_scans():
    print_banner()
    db    = Database()
    scans = db.get_all_scans()
    if not scans:
        console.print(Panel(f"[yellow]{t('no_scans')}\n\n[/yellow]"
                            f"[bold green]{t('no_scans_hint')}[/bold green]",
                            border_style="yellow"))
        return
    history = Table(title=f"{t('list_scans_title')} ({len(scans)})",
              box=box.ROUNDED, border_style="#6366f1", show_lines=True)
    history.add_column(t('col_id'),      style="dim",    justify="center",min_width=5)
    history.add_column(t('col_target'),  style="#a5b4fc",min_width=38)
    history.add_column(t('col_date'),    style="green",  min_width=20)
    history.add_column(t('col_findings'),style="yellow", justify="center",min_width=10)
    for s in scans:
        history.add_row(str(s["id"]),s["target"],
                  s["created_at"][:19].replace("T"," "),str(s["finding_count"]))
    console.print(history)

if __name__ == "__main__":
    app()
