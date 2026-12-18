# remote-ctl

Use your phone as a **trackpad, keyboard and slide clicker** for your computer.

A small Python (FastAPI) agent runs on the PC and creates a virtual mouse and
keyboard through the Linux kernel's `uinput`. A mobile web page captures touch
gestures and sends them to the agent over a WebSocket. Built to learn how
operating systems and networks work and now used for real.


## Features

- **Trackpad:** move, tap to click, two-finger tap to right-click, two-finger scroll
- **Keyboard:** text entry, arrows, Enter, Backspace, Tab, Esc, Ctrl+C / Ctrl+V
- **Slides:** previous, next, start (F5), blank screen, end
- **Security:** token auth, per-IP lockout, strict message validation with a key
  allowlist, WebSocket Origin check, loopback-only bind, TLS through Tailscale

## Requirements

- Linux with `/dev/uinput` (developed on Kali, X11 desktop)
- Python 3.10+
- A phone on the same network, or on the same [Tailscale](https://tailscale.com) tailnet

Windows support is planned.

## Setup

```bash
git clone git@github.com:DevOfDungeon/remote-ctl.git
cd remote-ctl
./scripts/setup-kali.sh     
# installs deps, enables uinput, adds you to the input group
# log out and back in so the group change applies
```
##  Run 

*For public/not trusted networks recommended: Tailscale, encrypted*

```bash
source .venv/bin/activate
python -m agent                       # binds to 127.0.0.1; prints a random token
sudo tailscale serve --bg 8000        # HTTPS on your tailnet only
tailscale serve status                # shows the https URL
```

Open that URL on your phone (with Tailscale on) and enter the token. The token
is remembered on the phone after the first successful login.

Use a long random token if you set your own:

```bash
RC_TOKEN=$(python -c "import secrets; print(secrets.token_urlsafe(32))") python -m agent
```

> **Do not enable Tailscale Funnel.** It publishes services to the public
> internet. This tool injects keyboard and mouse input, so it should only ever
> be reachable from devices you control.

### Run on the local network

```bash
RC_TOKEN=<token> RC_HOST=0.0.0.0 python -m agent
```

Then open `http://<pc-ip>:8000` on a phone on the same Wi-Fi. **This is plain
HTTP**: the token and every keystroke are visible to anyone on the network
(see `docs/wireshark-findings.md`). Don't use it on networks you don't trust.

Running inside a VM? Set the adapter to **Bridged** so the phone can reach it.
Input goes to the VM, not the host.

## Configuration

| Variable   | Default     | Meaning                                       |
|------------|-------------|-----------------------------------------------|
| `RC_TOKEN` | random      | Auth token (printed at startup if not set)    |
| `RC_HOST`  | `127.0.0.1` | Bind address                                  |
| `RC_PORT`  | `8000`      | Port                                          |

## Gestures

| Gesture                 | Action        |
|-------------------------|---------------|
| One-finger drag         | Move cursor   |
| Tap                     | Left click    |
| Two-finger tap          | Right click   |
| Two-finger drag         | Scroll        |

## How it works

```
phone (touch events) --WebSocket/JSON--> FastAPI agent --python-evdev--> /dev/uinput --> kernel
```

- `agent/protocol.py`: validated message types (`move`, `scroll`, `click`, `key`, `text`)
- `agent/keynames.py`: the allowlist of keys the phone may press
- `agent/backends/`: one `InputBackend` per OS (Linux `uinput` today), so
  adding Windows is a new backend, not a rewrite
- `agent/auth.py`: constant-time token check and per-IP lockout
- `agent/static/`: the phone UI (plain HTML, CSS and JavaScript)

## Security

This tool lets whoever authenticates type and click as you. Read these first:

- `docs/threat-model.md`: assets, attackers, mitigations and known gaps
- `docs/wireshark-findings.md`: captures showing plaintext on LAN mode and
  ciphertext over Tailscale
- `docs/tailscale.md`: running behind `tailscale serve`

Known limits: the token lives in the phone's `localStorage`, `/dev/uinput` is
writable by the whole `input` group, and Tailscale account security is now part
of your security boundary (enable 2FA).

## Roadmap

- [x] Trackpad, keyboard and slide controls
- [x] Token auth, lockout, Origin check, logging
- [x] TLS via Tailscale, verified with tshark
- [ ] Unit tests (protocol and WebSocket handler with a fake backend)
- [ ] Windows backend (`SendInput`)
- [ ] File browser (allowlisted) and command runner with audit logging
- [ ] PWA manifest for installing to the home screen
