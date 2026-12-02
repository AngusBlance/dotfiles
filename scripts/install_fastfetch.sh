#!/usr/bin/env bash
# Puts the `greet` command (fastfetch greeting with a swappable logo) on PATH
# at ~/.local/bin/greet. Needs fastfetch; `greet add` also needs python3-pil.
install_fastfetch() {
  mkdir -p "$HOME/.local/bin"
  link_config "$DOTFILES/fastfetch/greet" "$HOME/.local/bin/greet"
  command -v fastfetch > /dev/null 2>&1 \
    || echo "  warning: fastfetch not installed, the greeting won't show (apt/brew install fastfetch)"
}
