# Autostart Launchers (launchd) Quick Guide

This guide covers the launchd jobs used in this setup:

- `st.assurance.unified-server` (user LaunchAgent)
- `st.assurance.cloudflare-tunnel` (user LaunchAgent, optional custom tunnel)
- `com.cloudflare.cloudflared` (system LaunchDaemon from `sudo cloudflared service install`)
- `st.assurance.caddy` (system LaunchDaemon, requires `sudo`)

### Cloudflare: two different autostarts

`cloudflared` can come back after `pkill` or `killall` if **either** of these is loaded:

| Job | Domain | Typical install |
|-----|--------|-----------------|
| `st.assurance.cloudflare-tunnel` | `gui/$(id -u)` | Custom plist in `~/Library/LaunchAgents/` |
| `com.cloudflare.cloudflared` | `system` | Official: `sudo cloudflared service install` |

If `launchctl print gui/$(id -u)/st.assurance.cloudflare-tunnel` says the service was not found but `pgrep` still shows `cloudflared`, the process is almost certainly from **`com.cloudflare.cloudflared`**. Stop and disable that one with `sudo` (see below).

Run each command on its own line in the terminal. Pasting a `# comment` on the same line as a command can trigger shell errors like `zsh: missing end of string` if quotes are broken.

---

## 1) Check if they are running right now

```bash
pgrep -fal "unified-server.app|cloudflared|caddy"
```

If nothing prints for a service, it is not currently running.

---

## 2) Check whether autostart is enabled or disabled

User agents:

```bash
launchctl print-disabled gui/$(id -u) | sed -n '/st.assurance.unified-server/p;/st.assurance.cloudflare-tunnel/p'
```

System daemons (`caddy`, Cloudflare):

```bash
sudo launchctl print-disabled system | sed -n '/st.assurance.caddy/p;/com.cloudflare.cloudflared/p'
```

Check whether the official Cloudflare daemon is loaded:

```bash
sudo launchctl print system/com.cloudflare.cloudflared 2>&1 | head -8
```

`=> enabled` means launchd can auto-start it.
`=> disabled` means launchd will not auto-start it.

---

## 3) Stop now (without changing enabled/disabled state)

### Unified server

```bash
launchctl bootout gui/$(id -u) "$HOME/Library/LaunchAgents/st.assurance.unified-server.plist"
```

### Cloudflared (custom user agent)

If the plist still exists:

```bash
launchctl bootout gui/$(id -u) "$HOME/Library/LaunchAgents/st.assurance.cloudflare-tunnel.plist"
```

If `bootout` fails with `Input/output error`, try the service label (no `sudo` for `gui`):

```bash
launchctl bootout gui/$(id -u) st.assurance.cloudflare-tunnel
```

### Cloudflared (official system service)

```bash
sudo launchctl bootout system /Library/LaunchDaemons/com.cloudflare.cloudflared.plist
```

To stop without unloading (process may respawn depending on plist):

```bash
sudo launchctl stop com.cloudflare.cloudflared
```

### Caddy (system)

```bash
sudo launchctl bootout system /Library/LaunchDaemons/st.assurance.caddy.plist
```

---

## 4) Disable autostart

### Unified server

```bash
launchctl disable gui/$(id -u)/st.assurance.unified-server
```

### Cloudflared (custom user agent)

```bash
launchctl disable gui/$(id -u)/st.assurance.cloudflare-tunnel
```

### Cloudflared (official system service)

```bash
sudo launchctl disable system/com.cloudflare.cloudflared
```

### Caddy (system)

```bash
sudo launchctl disable system/st.assurance.caddy
```

---

## 5) Enable autostart again

### Unified server

```bash
launchctl enable gui/$(id -u)/st.assurance.unified-server
launchctl bootstrap gui/$(id -u) "$HOME/Library/LaunchAgents/st.assurance.unified-server.plist"
```

### Cloudflared (custom user agent)

Restore the plist name if you renamed it (e.g. `.plist.disabled` back to `.plist`), then:

```bash
launchctl enable gui/$(id -u)/st.assurance.cloudflare-tunnel
launchctl bootstrap gui/$(id -u) "$HOME/Library/LaunchAgents/st.assurance.cloudflare-tunnel.plist"
```

### Cloudflared (official system service)

```bash
sudo launchctl enable system/com.cloudflare.cloudflared
sudo launchctl bootstrap system /Library/LaunchDaemons/com.cloudflare.cloudflared.plist
```

### Caddy (system)

```bash
sudo launchctl enable system/st.assurance.caddy
sudo launchctl bootstrap system /Library/LaunchDaemons/st.assurance.caddy.plist
```

---

## 6) Restart (stop then start)

### Unified server

```bash
launchctl bootout gui/$(id -u) "$HOME/Library/LaunchAgents/st.assurance.unified-server.plist"
launchctl bootstrap gui/$(id -u) "$HOME/Library/LaunchAgents/st.assurance.unified-server.plist"
launchctl kickstart -k gui/$(id -u)/st.assurance.unified-server
```

### Cloudflared (custom user agent)

```bash
launchctl bootout gui/$(id -u) "$HOME/Library/LaunchAgents/st.assurance.cloudflare-tunnel.plist"
launchctl bootstrap gui/$(id -u) "$HOME/Library/LaunchAgents/st.assurance.cloudflare-tunnel.plist"
launchctl kickstart -k gui/$(id -u)/st.assurance.cloudflare-tunnel
```

### Cloudflared (official system service)

```bash
sudo launchctl bootout system /Library/LaunchDaemons/com.cloudflare.cloudflared.plist
sudo launchctl bootstrap system /Library/LaunchDaemons/com.cloudflare.cloudflared.plist
sudo launchctl kickstart -k system/com.cloudflare.cloudflared
```

### Caddy (system)

```bash
sudo launchctl bootout system /Library/LaunchDaemons/st.assurance.caddy.plist
sudo launchctl bootstrap system /Library/LaunchDaemons/st.assurance.caddy.plist
sudo launchctl kickstart -k system/st.assurance.caddy
```

---

## 7) Optional: remove autostart completely

Only do this if you do not want launchd managing the service anymore.

```bash
rm -f "$HOME/Library/LaunchAgents/st.assurance.unified-server.plist"
rm -f "$HOME/Library/LaunchAgents/st.assurance.cloudflare-tunnel.plist"
sudo rm -f /Library/LaunchDaemons/st.assurance.caddy.plist
```

To remove only the **official** Cloudflare daemon (undo `cloudflared service install`), use Cloudflare’s uninstall flow or remove its plist after `bootout`/`disable`:

```bash
sudo launchctl bootout system /Library/LaunchDaemons/com.cloudflare.cloudflared.plist
sudo launchctl disable system/com.cloudflare.cloudflared
sudo rm -f /Library/LaunchDaemons/com.cloudflare.cloudflared.plist
```

---

## 8) Verify `cloudflared` is fully stopped

```bash
pgrep -fal cloudflared
```

Expect no output (or only your shell’s helper line while running `pgrep`).

If a process remains, confirm which job owns it:

```bash
sudo launchctl print system/com.cloudflare.cloudflared 2>&1 | head -5
launchctl print gui/$(id -u)/st.assurance.cloudflare-tunnel 2>&1 | head -5
```

Then stop/disable the job that still shows `state = running`.

