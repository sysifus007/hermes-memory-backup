---
name: remote-access-check
description: "Audit remote access paths: Tailscale, EasyTier, SSH, RDP."
version: 1.0.0
author: Hermes Agent
license: MIT
metadata:
  hermes:
    tags: [windows, remote-access, tailscale, easytier, ssh, rdp]
    related_skills: [hermes-agent]
---

# Remote access audit (Windows host)

## When to Use

Use when the user asks what remote connection is available between this PC and other devices ("检查远程连接情况", "能不能远程连这台电脑", "有没有设备在线"). Report BOTH sides: which entry points this host exposes (SSH, RDP, SMB, mesh VPNs) and whether any other device is actually online to connect to.

## Procedure

1. **Who is running / listening.** List processes matching remote-access tools (tailscale, easytier, sunlogin/oray, rustdesk, todesk, anydesk, teamviewer, sshd, zerotier) and LISTENING sockets on ports 22, 3389, 445, 139, 5900, 11010, 11011. A listening port 22 means SSH is up; note the sshd service state and, from its config file, whether password login is allowed (no `PasswordAuthentication` line = allowed) and whether authorized keys are configured.
2. **Tailscale.** Run the Tailscale CLI `status` (and `status --json` for a machine-readable parse: `BackendState`, `Self.HostName/TailscaleIPs`, each `Peer` with `HostName/OS/TailscaleIPs/Online/LastSeen`); `ip -4` gives this host's address. An offline peer with `last seen Nd ago` is NOT reachable — say so plainly.
3. **EasyTier.** Run `easytier-cli.exe peer` and `route` from the EasyTier install directory (`C:\Program Files\EasyTier`); its config is `config.toml` there (`hostname`, `ipv4` = virtual IP, `[network_identity] network_name`, `[[peer]] uri`). The peer table lists public relay servers (`PublicServer_*`) as well as member devices — only rows with the network's `10.x` virtual IP are other devices; relay rows tell you link health (latency / loss %).
4. **RDP.** Read `HKLM:\SYSTEM\CurrentControlSet\Control\Terminal Server` value `fDenyTSConnections` (`0` = enabled, `1` = disabled), check port 3389 is listening, and check the firewall profile states plus inbound rules whose display name matches `远程桌面|Remote Desktop|RDP` (names are localized on Chinese Windows).
5. **Other tools.** `C:\Program Files\Oray` is 向日葵's folder — an empty dir means not installed; the step-1 process list covers ToDesk/RustDesk/AnyDesk/TeamViewer.
6. **Reachability sanity check.** Confirm the local SSH and RDP ports accept a connection on 127.0.0.1 and read the SSH banner; do not ping public IPs from the host itself.

## Reporting

- Lead with this host's addresses: hostname, LAN IP, public IP, Tailscale IP, EasyTier virtual IP.
- One block per transport with state: Tailscale peers (online/offline + last seen), EasyTier relays (latency/loss) and member devices, SSH (port, service state, key vs password), RDP (on/off, port, firewall), SMB if listening, and any other remote tool found or absent.
- End with a one-line conclusion: is any other device online right now, and what would the peer need (join the same Tailscale/EasyTier network) to connect.

## Related

Full machine check (resources, Defender, updates, services, ports, Hermes) → `windows-machine-checkup`; this skill covers only the remote-connection portion.

## Pitfalls

- MSYS bash: `reg query ... //v` often returns nothing and `cmd //c start "" "<exe>"` just prints the cmd banner. Use PowerShell (`Get-ItemProperty`, `Get-NetFirewallRule`, `Get-NetFirewallProfile`) for registry and firewall queries.
- Chinese Windows display names come back garbled through bash pipes; match on both Chinese and English names, or let PowerShell format the table.
- `easytier-cli.exe` must be run from its own install dir; it talks to the local daemon started with `-c config.toml`.
- Distinguish "the host exposes SSH/RDP on its virtual IPs" from "another device is online to use it" — the user is asking about the second as much as the first.
- Tailscale here is a single-user tailnet with a phone as the only peer; an offline phone means no active remote path through Tailscale, not a broken setup.
