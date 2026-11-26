#!/data/data/com.termux/files/usr/bin/bash
# ============================================================
#  STAR! Rejoin Roblox — Termux installer
#  Built by ☠ SYSTEM BREACHED ☠ —◥꧁ SHΔDØW HΛCKΞR ꧂◤
#  Original: Olivia — https://discord.gg/ojailbreaks
# ============================================================
set -e

GREEN="\033[92m"; RED="\033[91m"; CYAN="\033[96m"; YELLOW="\033[93m"; DIM="\033[2m"; RESET="\033[0m"
ok()   { echo -e "${GREEN}  ✓ $*${RESET}"; }
err()  { echo -e "${RED}  ✗ $*${RESET}"; }
info() { echo -e "${CYAN}  ● $*${RESET}"; }
warn() { echo -e "${YELLOW}  ⚠ $*${RESET}"; }

BIN_DIR="$PREFIX/bin"
APP_DIR="$HOME/.star"
SRC_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
TARGET="$BIN_DIR/star-rejoin"

echo -e "${CYAN}"
echo '   ╔══════════════════════════════════════════╗'
echo '   ║   STAR! Rejoin Roblox — Termux install   ║'
echo '   ╚══════════════════════════════════════════╝'
echo -e "${RESET}"

# ── 0. sanity ───────────────────────────────────────────────
if [ ! -d "/data/data/com.termux" ]; then
  err "This installer targets Termux. Aborting."
  exit 1
fi

if ! command -v pkg >/dev/null 2>&1; then
  err "pkg not found — is this Termux?"
  exit 1
fi

# ── 1. packages ─────────────────────────────────────────────
info "Updating package lists..."
yes | pkg update -y >/dev/null 2>&1 || warn "pkg update reported errors — continuing"

info "Installing python, termux-api, git..."
pkg install -y python termux-api git >/dev/null 2>&1
ok "packages installed"
if ! command -v termux-screenshot >/dev/null 2>&1; then
  warn "termux-screenshot missing — also install the Termux:API app from F-Droid"
fi

# ── 2. pip deps ─────────────────────────────────────────────
info "Installing python deps..."
pip install --upgrade pip >/dev/null 2>&1 || warn "pip upgrade failed"
for pkg in psutil requests discord-webhook; do
  if pip install "$pkg" >/dev/null 2>&1; then
    ok "pip: $pkg"
  else
    warn "pip: $pkg failed"
  fi
done

# ── 3. runtime dirs ─────────────────────────────────────────
mkdir -p "$APP_DIR/accounts"
chmod 700 "$APP_DIR"
ok "runtime dir: $APP_DIR"

# ── 4. install entrypoint ───────────────────────────────────
if [ -f "$SRC_DIR/star_rejoin_termux.py" ]; then
  install -m 700 "$SRC_DIR/star_rejoin_termux.py" "$BIN_DIR/star_rejoin_termux.py"
else
  err "star_rejoin_termux.py not found next to install.sh"
  exit 1
fi

# wrapper so the tool survives script edits and runs from any cwd
cat > "$TARGET" <<EOF
#!$PREFIX/bin/bash
exec python "$BIN_DIR/star_rejoin_termux.py" "\$@"
EOF
chmod 755 "$TARGET"
ok "installed launcher: $TARGET"

# ── 5. storage access (needed for /sdcard paths) ────────────
if [ ! -d "$HOME/storage" ]; then
  info "Requesting shared-storage access (grant the popup)..."
  termux-setup-storage >/dev/null 2>&1 || true
else
  ok "storage already linked"
fi

# ── 6. verify ──────────────────────────────────────────────
echo
python -c "import psutil, requests, discord_webhook" 2>/dev/null \
  && ok "import check passed" \
  || warn "import check failed — re-run: pip install psutil requests discord-webhook"

echo
ok "done — start with:  star-rejoin"
echo -e "${DIM}  config: $APP_DIR/rejoin_cfg.json${RESET}"
echo -e "${DIM}  log   : $APP_DIR/rejoin.log${RESET}"
echo -e "${DIM}  accounts: $APP_DIR/accounts/${RESET}"
