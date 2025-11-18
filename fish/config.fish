# ~/.config/fish/config.fish

## PATH setup
if test -d "$HOME/.local/bin"
    set -gx PATH $HOME/.local/bin $PATH
end

if test -d "$HOME/.npm-global/bin"
    set -gx PATH $HOME/.npm-global/bin $PATH
end

if test -d "$HOME/.cargo/bin"
    set -gx PATH $HOME/.cargo/bin $PATH
end

# Flutter
if test -d "$HOME/flutter/bin"
    set -gx PATH $PATH $HOME/flutter/bin
end

# Android SDK
set -gx ANDROID_HOME $HOME/Android/Sdk
if test -d "$ANDROID_HOME"
    set -gx PATH $PATH \
        $ANDROID_HOME/tools \
        $ANDROID_HOME/platform-tools \
        $ANDROID_HOME/cmdline-tools/latest/bin
end

## Prompt (starship)
if type -q starship
    starship init fish | source
end

## Window title
function fish_title
    # Show "user@host:~/path"
    set -l cwd (string replace -r "^$HOME" "~" $PWD)
    # echo "$USER@$hostname:$cwd"
    echo "$cwd"
end

function fish_tab_title
    # Show "user@host:~/path"
    set -l cwd (string replace -r "^$HOME" "~" $PWD)
    echo "$cwd"
end

## History / key bindings
# Fish already provides sane defaults for history, syntax highlighting,
# autosuggestions, and emacs-like keybindings, so we don't try to
# re-create the complex zsh bindkey setup here.

## Mcfly
set -gx MCFLY_FUZZY true
set -gx MCFLY_RESULTS 20
set -gx MCFLY_INTERFACE_VIEW BOTTOM
set -gx MCFLY_RESULTS_SORT LAST_RUN
if type -q mcfly
    mcfly init fish | source
end

## Zoxide
# if type -q zoxide
zoxide init fish | source
# end

# alias zi='zoxide query --interactive'
alias z+='zoxide add'
alias z-='zoxide remove'

## Other environment
set -gx YDOTOOL_SOCKET "$HOME/.ydotool_socket"

## Functions

# hxf: fuzzy-select files via fzf and open in helix
function hxf
    if type -q fd
        fd . 2>/dev/null | fzf --multi | xargs -r -d '\n' hx
    else
        fzf --multi | xargs -r -d '\n' hx
    end
end

set -gx FZF_CTRL_T_OPTS '--tiebreak=begin,length'

source /home/lowband/.config/fish/key-bindings.fish
source /home/lowband/.config/fish/aliases.fish

## Startup utilities

# Run neofetch on interactive shells if available
if status is-interactive
    if type -q neofetch
        macchina
    end
end

# Weather cache is refreshed hourly by the user systemd timer weather-refresh.timer
function __weather_dtc_refresh
    set -l weather_file "$HOME/.cache/weather_dtc.txt"

    mkdir -p (dirname $weather_file)

    curl -s 'wttr.in/~Denver+Tech+Center?format=%l:%20%C,%20%t,%20%w' | tee $weather_file
end

function __weather_dtc_cached
    set -l weather_file "$HOME/.cache/weather_dtc.txt"

    if test -f $weather_file
        uu-cat $weather_file
    else
        __weather_dtc_refresh
    end
end

function weather-refresh
    __weather_dtc_refresh
end

function fish_greeting
    # echo (set_color green)Hello Lowband!
    echo \ Welcome back Lowband. The time is (date +%T) in Denver. \n The current weather in DTC: (__weather_dtc_cached) | chromacat -p horizontal -t borealis --smooth
end

# Command-not-found hook similar to zsh behavior
function fish_command_not_found
    set -l cmd $argv[1]
    echo "fish: Unknown command '$cmd'"

    if type -q ftc
        # Advanced command-not-found (find-the-command)
        ftc $cmd
    else if type -q pkgfile
        # Fallback to pkgfile-based suggestion
        pkgfile $cmd
    end
end
