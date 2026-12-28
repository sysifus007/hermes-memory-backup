---
name: windows-machine-checkup
description: "Full Windows self-check: resources, security, services."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [windows, health-check, diagnostics, powershell, security]
    related_skills: [remote-access-check, hermes-agent, vpn-traffic-bill]
---

# Windows machine self-check ("全机自检")

## When to Use

Use when the user asks for a full machine check / health audit of this Windows PC: "全机自检", "检查一下电脑状态", "体检", "看看电脑有没有问题". Covers system resources, security posture, updates, services, listening ports, recent errors, network, and the Hermes runtime. For the remote-connection part alone, load `remote-access-check` instead.

Report only; do not "fix" security settings (re-enabling Defender / Windows Update, closing ports) without asking first — list them under 建议.

## Procedure (batch the PowerShell calls, ~4 rounds)

1. **System resources** — one `powershell -NoProfile -Command` with:
   - `Get-CimInstance Win32_OperatingSystem` (Caption, Version, BuildNumber, LastBootUpTime, FreePhysicalMemory) → OS + uptime
   - `Get-CimInstance Win32_ComputerSystem` (Name, UserName, TotalPhysicalMemory)
   - `Get-CimInstance Win32_Processor` (Name, NumberOfCores, NumberOfLogicalProcessors, LoadPercentage)
   - `Get-CimInstance Win32_LogicalDisk -Filter 'DriveType=3'` → per-drive size/free/%
   - `Get-PhysicalDisk | Select FriendlyName,MediaType,HealthStatus,OperationalStatus,Size` → SSD/HDD SMART health
   - `Get-Process | Sort-Object WorkingSet64 -Descending | Select -First 12 Name,@{n='MB';e={[math]::Round($_.WorkingSet64/1MB,0)}},CPU`
2. **Security & updates** — `Get-NetFirewallProfile` (Name, Enabled); `Get-CimInstance Win32_QuickFixEngineering | Sort InstalledOn -Descending | Select -First 5`; `Get-ItemProperty 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\WindowsUpdate\Auto Update\Results\Detect' LastSuccessTime`; Defender: `Get-Service WinDefend,wscsvc,MpsSvc` + `Get-ItemProperty 'HKLM:\SOFTWARE\Policies\Microsoft\Windows Defender'` (DisableAntiVirus). Also `Get-ChildItem 'HKLM:\SOFTWARE\Microsoft\Windows\CurrentVersion\Run'` and the HKCU equivalent for startup entries.
3. **Services & event log** — `Get-Service | ? {$_.StartType -eq 'Automatic' -and $_.Status -ne 'Running'}`; key services `sshd,TermService,Tailscale,RemoteAccess,WinRM,wuauserv,BITS,Dnscache,LanmanServer`; `Get-WinEvent -FilterHashtable @{LogName='System','Application';Level=1,2;StartTime=(Get-Date).AddHours(-24)}` → count, group by ProviderName, show first 5; check `C:\Windows\Minidump` for crash dumps.
4. **Ports & network** — `Get-NetTCPConnection -State Listen | ? {$_.LocalAddress -notmatch '^(127\.|::1)'} | select LocalAddress,LocalPort,@{n='Proc';e={(Get-Process -Id $_.OwningProcess -EA SilentlyContinue).ProcessName}}`; ping `223.5.5.5` (domestic) and `8.8.8.8`, `nslookup www.baidu.com`; `cscript //nologo C:/Windows/System32/slmgr.vbs /dli` for activation.
5. **Hermes runtime** — `hermes gateway status`, `hermes cron doctor`, `hermes doctor` (tail). The gateway also registers a scheduled task named `Hermes_Gateway`.

## Reporting shape

Chinese, compact, sections in this order, each item one line with a status word (正常 / 注意 / 需要处理):

1. **系统资源** — OS+build, uptime, CPU model+load, RAM free/total, each disk free GB + %, SSD health, crash dumps, 24h error count (name the top provider).
2. **安全** — Defender state (service present? policy DisableAntiVirus?), firewall profiles, Windows Update service state + last hotfix date, activation, startup entries.
3. **服务与远程入口** — sshd/RDP/Tailscale/EasyTier states, listening ports with owning process, stopped auto-start services (say they are mostly updaters and harmless).
4. **Hermes** — gateway running (PID), cron doctor result, doctor issues.
5. **建议** — numbered, only actionable items (e.g. re-enable wuauserv, confirm Defender policy, drop high-loss EasyTier relay, bind proxy/RPC ports to 127.0.0.1).

Lead with the headline ("系统资源正常，2 处安全需要注意") rather than a preamble.

## Firewall whitelist for a user-approved app ("以后涉及到它的都放行")

When the user clears a process (e.g. `language_server.exe` / `Antigravity.exe`):

1. Inspect current rules and their program paths:
   `Get-NetFirewallRule | ? {$_.DisplayName -match 'Antigravity|language_server'} | % { '{0} | {1} | {2} | {3} | {4}' -f $_.DisplayName,$_.Direction,$_.Action,$_.Enabled,($_ | Get-NetFirewallApplicationFilter).Program }`
2. Delete the Block rules (auto-created when the user previously clicked "cancel" on a Security Alert):
   `Get-NetFirewallRule | ? {$_.DisplayName -match 'Antigravity|language_server' -and $_.Action -eq 'Block'} | Remove-NetFirewallRule`
3. Add permanent allow rules in both directions for the absolute exe path:
   `New-NetFirewallRule -DisplayName 'Antigravity - language_server.exe Allow (In)' -Direction Inbound -Action Allow -Program '<abs path>' -Profile Any -Enabled True` (repeat for Outbound and for each exe).
4. Verify with the listing from step 1 (only Allow rows remain, all Enabled True), and record the standing approval in memory so later self-checks don't flag the process again.

## Pitfalls

- `Get-NetFirewallRule -DisplayName <x> -Direction <y>` throws `AmbiguousParameterSet` — `-DisplayName` and `-Direction` belong to different parameter sets. Filter with `Where-Object { $_.DisplayName -match '...' }` instead, and pass `-Direction` only to `New-NetFirewallRule`.
- `Get-MpComputerStatus` may not exist on this host (Defender module absent). Fall back to `Get-Service WinDefend,wscsvc,MpsSvc` + the `Windows Defender` policy registry key; `DisableAntiVirus=1` means Defender is off by policy — report it, don't claim "no antivirus data".
- Chinese Windows: localized fields (service DisplayName, firewall rule DisplayName, .NET messages) come back as mojibake through bash pipes. Prefer ASCII properties (`Name`, `Status`, `Id`) for tables; match firewall rules with a regex covering both `远程桌面|Remote Desktop|RDP`.
- `wuauserv` (Windows Update) is Disabled on this host and `RemoteAccess` disabled — that is a finding, not a command error. Report the last hotfix date instead of trying to query Windows Update online.
- `.NET Runtime 1022` event-log errors (HRESULT 0x80004005) are recurring non-fatal app noise on this machine; report the count, don't present them as a fault.
- Don't dump raw tables — the user wants the verdict and the few numbers that matter; full lists (12 processes, 20 ports) only as a short list of non-loopback ports.
- `reg query ... //v` and `cmd //c start` are unreliable from MSYS bash; do registry/firewall via PowerShell cmdlets.
- `Antigravity.exe` / `language_server.exe` (Antigravity IDE backend) are explicitly approved by the user — firewall has bidirectional Allow rules; never list them as suspicious processes or suggest blocking/restricting them.
- Hermes doctor's optional-key warnings (Discord/X/image_gen/video_gen, GITHUB_TOKEN, Skills Hub not initialized) are not failures — list as one line.
