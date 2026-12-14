#!/usr/bin/env bash
# Puts the `greet` command (fastfetch greeting with a swappable logo) on PATH
# at ~/.local/bin/greet, and installs fastfetch on macOS via Homebrew.
# `greet add` also needs python3-pil.
install_fastfetch() {
  mkdir -p "$HOME/.local/bin"
  link_config "$DOTFILES/fastfetch/greet" "$HOME/.local/bin/greet"

  if command -v fastfetch > /dev/null 2>&1; then
    echo "  fastfetch already installed"
    return 0
  fi

  local cmd
  case "$(uname -s)" in
    Darwin) command -v brew > /dev/null 2>&1 && cmd="brew install fastfetch" ;;
  esac

  if [ -z "${cmd:-}" ]; then
    echo "  warning: fastfetch not installed, the greeting won't show (apt/brew install fastfetch)"
    return 0
  fi

  $cmd > /dev/null 2>&1 \
    && echo "  fastfetch installed" \
    || echo "  warning: fastfetch install failed (tried: $cmd)"
}
