# Capture findings

## Setup

- Agent on Kali (VMware, bridged networking), phone on the same Wi-Fi
- Command: `sudo tshark -i eth0 -f "tcp port 8000" -Y websocket -O websocket`
- Phone UI used normally (cursor movement, taps, keyboard panel)

## Before: plain ws:// on the LAN

- The auth token is visible in the first client frame 
- The server's `ok` reply is visible, confirming to an eavesdropper that the token worked.
- Every mouse, click and keystroke message is readable JSON, for example
  `{"t":"move","dx":-13,"dy":-3}`.
- WebSocket masking is not encryption: the 4-byte masking key travels in the same frame, and tshark/wireshark removes it automatically. Server-to-client frames are not masked at all.
- permessage-deflate compression does not hide anything; Wireshark decompresses it.
- Replaying the sniffed token from another device on the LAN gives full control of the VM's input.

**Conclusion:** need TLS, a long random token, and protection against LAN guessing and cross-site abuse.

## Fixes applied

- Per-IP lockout, logging, and WebSocket Origin check
- Long random token (`secrets.token_urlsafe(32)`)
- Agent bound to loopback; HTTPS through `tailscale serve` (Funnel disabled)

## After: HTTPS over Tailscale

Same capture command, same actions on the phone.

- `tcp port 8000` on eth0: no packets (agent bound to 127.0.0.1).
- `udp` on eth0: only WireGuard "Transport Data" packets between the two devices. No token, JSON or keystrokes are readable.
- Path: direct between the devices (private LAN addresses on both ends), no relay.
- Remaining leak: traffic shape. Packet sizes and timing (about one packet every 8 ms while moving the cursor) show that the app is in use but not what is being done.

- Socket check: `ss -tlnp | grep 8000` shows the agent listening on 127.0.0.1:8000 only, so there is no plaintext path from the LAN.


## Takeaways

- A token only protects you if the channel is encrypted and the token is unguessable.
- Test your own system the way an attacker would before trusting it.