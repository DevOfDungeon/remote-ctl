# Capture findings

Captured on eth0 with `tshark -i eth0 -f "tcp port 8000" -Y websocket -O websocket`
while using the phone UI over plain ws://.

- The auth token is visible in the first client frame.
- Server replies and every mouse/keyboard message are readable JSON.
- WebSocket "masking" is not encryption: the masking key travels in the frame.
- permessage-deflate compression does not hide anything; tshark decompresses it.

Conclusion: need TLS, a long random token and a way to stop LAN guessing
and cross-site abuse.