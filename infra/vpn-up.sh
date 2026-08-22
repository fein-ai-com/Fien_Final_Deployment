#!/usr/bin/env bash
# Bring up the OpenVPN tunnel to the Fein VPC.
#
#   sudo ./infra/vpn-up.sh            # foreground, Ctrl-C to disconnect
#   sudo ./infra/vpn-up.sh --daemon   # background
#
# Needs root: OpenVPN creates the tun device and installs routes.
# The profile is self-contained (inline ca/cert/key/tls-auth), so there
# is no username or password prompt.
set -euo pipefail

REPO_ROOT="$(cd "$(dirname "${BASH_SOURCE[0]}")/.." && pwd)"
PROFILE="${PROFILE:-$REPO_ROOT/infra/.SECRETS/client1.ovpn}"
LOG="${LOG:-/tmp/fein-openvpn.log}"

[[ -f "$PROFILE" ]] || { echo "profile not found: $PROFILE" >&2; exit 1; }
[[ $EUID -eq 0 ]] || { echo "must run as root: sudo $0 $*" >&2; exit 1; }
command -v openvpn >/dev/null || { echo "openvpn not installed (brew install openvpn)" >&2; exit 1; }

# OpenVPN refuses group/world-readable key material on some builds.
chmod 600 "$PROFILE" 2>/dev/null || true

echo "==> Connecting to the Fein VPC via $(basename "$PROFILE")"
echo "    log: $LOG"

if [[ "${1:-}" == "--daemon" ]]; then
  openvpn --config "$PROFILE" --log "$LOG" --daemon
  echo "==> Started in background. Waiting for the tunnel to come up..."
  for i in $(seq 1 30); do
    if grep -q "Initialization Sequence Completed" "$LOG" 2>/dev/null; then
      echo "==> Tunnel up."
      echo "    Now run:  ./infra/rds-check.sh"
      exit 0
    fi
    sleep 2
  done
  echo "==> Timed out after 60s. Last log lines:" >&2
  tail -20 "$LOG" >&2
  exit 1
else
  echo "    (foreground; Ctrl-C to disconnect)"
  exec openvpn --config "$PROFILE"
fi
