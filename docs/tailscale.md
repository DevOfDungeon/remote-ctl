# Running over Tailscale

    RC_TOKEN=<long random> python -m agent        # binds 127.0.0.1 only
    sudo tailscale serve --bg 8000                # HTTPS on the tailnet

Open the `https://<machine>.<tailnet>.ts.net` URL on a device logged into the same tailnet.