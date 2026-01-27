#!/usr/bin/env bash
set -euo pipefail

zen_theme_dir="${ZEN_THEME_DIR:-$HOME/.config/zen-theme}"
uc_import="@import \"$zen_theme_dir/zen-userChrome.css\";"
uct_import="@import \"$zen_theme_dir/zen-userContent.css\";"

ensure_line() {
  local file="$1"
  local line="$2"
  mkdir -p "$(dirname "$file")"
  touch "$file"
  if ! rg -n -F "$line" "$file" >/dev/null 2>&1; then
    printf "\n%s\n" "$line" >>"$file"
  fi
}

looks_like_zen_profile() {
  local profile_dir="$1"

  # Flatpak Zen stores profiles under a ".zen" folder; treat that as positive.
  if [[ "$profile_dir" == *"/.zen/"* || "$profile_dir" == *"/.zen" ]]; then
    return 0
  fi

  # If compatibility.ini exists, require it to mention "zen" somewhere.
  if [[ -f "$profile_dir/compatibility.ini" ]]; then
    rg -n -i "zen" "$profile_dir/compatibility.ini" >/dev/null 2>&1
    return $?
  fi

  # Otherwise, be conservative.
  return 1
}

install_into_profile() {
  local profile_dir="$1"
  local chrome_dir="$profile_dir/chrome"

  mkdir -p "$chrome_dir"
  ensure_line "$profile_dir/user.js" 'user_pref("toolkit.legacyUserProfileCustomizations.stylesheets", true);'
  ensure_line "$chrome_dir/userChrome.css" "$uc_import"
  ensure_line "$chrome_dir/userContent.css" "$uct_import"
  echo "Installed imports into: $profile_dir"
}

candidate_roots=(
  "$HOME/.var/app"
  "$HOME/.zen"
  "$HOME/.mozilla/firefox"
)

profiles=()
for root in "${candidate_roots[@]}"; do
  [[ -d "$root" ]] || continue
  while IFS= read -r prefs; do
    profiles+=("$(dirname "$prefs")")
  done < <(find "$root" -maxdepth 5 -type f -name 'prefs.js' 2>/dev/null || true)
done

if [[ ${#profiles[@]} -eq 0 ]]; then
  echo "No browser profiles found under ~/.var/app, ~/.zen, or ~/.mozilla/firefox" >&2
  exit 1
fi

installed=0
for profile in "${profiles[@]}"; do
  if looks_like_zen_profile "$profile"; then
    install_into_profile "$profile"
    installed=$((installed + 1))
  fi
done

if [[ $installed -eq 0 ]]; then
  echo "Found profiles, but none looked like Zen Browser." >&2
  echo "Tip: run Zen once, then re-run this script, or manually add the @import lines." >&2
  exit 2
fi
