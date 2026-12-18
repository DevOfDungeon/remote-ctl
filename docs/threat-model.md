# Threat model

**Asset:** the ability to move the mouse and type as the logged-in user.
That is equivalent to full control of the session.

**Attackers considered:**
1. Anyone on the same LAN/Wi-Fi
2. Anyone sniffing traffic
3. A malicious web page open in the phone's browser
4. Local processes on the PC
5. Someone with physical access to the phone
6. Someone who compromises the Tailscale account

## Mitigations in place

- Bearer token, compared in constant time (`secrets.compare_digest`)
- Per-IP lockout after 5 failed attempts in 60 seconds (HTTP and WebSocket)
- Token sent in the first WebSocket message, never in the URL
- Strict message schema (Pydantic), value limits and a key allowlist
- Origin check on the WebSocket handshake
- Connection and auth-failure logging (the token is never logged)
- Agent binds to loopback by default; no root; runs as a normal user
- TLS and a private network via Tailscale (`tailscale serve`); Funnel is disabled, so nothing is exposed to the public internet
- Capture with tshark confirmed plaintext traffic on plain `ws://` and ciphertext after moving to Tailscale (see `wireshark-findings.md`)

## Remaining gaps

- **Token in the phone's `localStorage`.** Anyone with an unlocked phone
  can use it, so a phone lock screen matters here.
- **`/dev/uinput` is writable by the whole `input` group.** Any local
  process running as a user in that group can inject keystrokes with no
  token at all. This is a limit of the design on Linux, not something
  application code fixes.
- **Tailscale access control is now part of the security boundary.** If
  someone gets into the Tailscale account, they are on the tailnet.
  Enable 2FA on that account.
- **Plain-HTTP mode.** Running with `RC_HOST=0.0.0.0` exposes the agent
  unencrypted on the LAN. Only use it for quick tests on a trusted network.
- **Token strength.** Lockout slows guessing but cannot fix a weak secret.
  Use a long random token (`secrets.token_urlsafe(32)`).
- **Lockout is in memory.** Restarting the server resets it. Behind the
  Tailscale proxy all clients share one counter (`127.0.0.1`).
- **Machine name in public logs.** HTTPS certificates record the
  device's `*.ts.net` name in public Certificate Transparency logs.


---

One more thing to note is that while using tailscale increases overall security of the system by a ton, it makes a backhanded slap at the speed of the remote controller, making it appear glitchy and laggy at times. So, it is lowkey better to use the normal hosting option if using a private LAN , which you trust.