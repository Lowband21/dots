## Aliases (ported from .zshrc)

# Replace ls with exa
if type -q eza
    alias ls='eza -al --color=always --group-directories-first --icons'
    alias la='eza -a --color=always --group-directories-first --icons'
    alias ll='eza -l --color=always --group-directories-first --icons'
    alias lt='eza -aT --color=always --group-directories-first --icons'
    alias l.='eza -ald --color=always --group-directories-first --icons .*'
end

# Replace cat with bat
if type -q bat
    alias bat='bat --no-pager --style header --style snip --style changes --style header'
end

if type -q uu-cat
    alias cat=uu-cat
end

# yay/paru: if yay is missing but paru exists, alias yay to paru
if not test -x /usr/bin/yay
    if test -x /usr/bin/paru
        alias yay='paru'
    end
end

# Common Arch / system helpers
alias grubup='sudo update-grub'
alias fixpacman='sudo rm /var/lib/pacman/db.lck'
alias tarnow='tar -acf '
alias untar='tar -zxvf '
alias wget='wget -c '
alias rmpkg='sudo pacman -Rdd'
alias psmem='ps auxf | sort -nr -k 4'
alias psmem10='ps auxf | sort -nr -k 4 | head -10'
alias upd='/usr/bin/garuda-update'
alias ..='cd ..'
alias ...='cd ../..'
alias ....='cd ../../..'
alias .....='cd ../../../..'
alias ......='cd ../../../../..'
alias dir='dir --color=auto'
alias vdir='vdir --color=auto'

# grep -> ripgrep
if type -q rg
    alias grep='rg --color=auto'
    alias fgrep='rg -F --color=auto'
    alias egrep='rg -E --color=auto'
end

alias hw='hwinfo --short'
alias big="expac -H M '%m\t%n' | sort -h | nl"
alias gitpkg="pacman -Q | grep -i '\-git' | wc -l"
alias ip='ip -color'

# Reflector mirror helpers
alias mirror="sudo reflector -f 30 -l 30 --number 10 --verbose --save /etc/pacman.d/mirrorlist"
alias mirrord="sudo reflector --latest 50 --number 20 --sort delay --save /etc/pacman.d/mirrorlist"
alias mirrors="sudo reflector --latest 50 --number 20 --sort score --save /etc/pacman.d/mirrorlist"
alias mirrora="sudo reflector --latest 50 --number 20 --sort age --save /etc/pacman.d/mirrorlist"

# Help / misc
alias please='sudo'
alias tb='nc termbin.com 9999'
alias helpme='cht.sh --shell'
alias pacdiff='sudo -H DIFFPROG=meld pacdiff'
alias cleanup='sudo pacman -Rns (pacman -Qtdq)'
alias jctl='journalctl -p 3 -xb'
alias rip="expac --timefmt='%Y-%m-%d %T' '%l\t%n %v' | sort | tail -200 | nl"

# Clipboard
alias clip wl-copy
alias clipf "wl-copy < "

# Claude
alias claude="/home/lowband/.claude/local/claude"

# Project navigation helpers
alias fx='cd ~/devs/ferrex'
alias fxm='cd ~/devs/ferrex/main'
alias fxx='cd ~/devs/ferrex/continue_watching'
alias fxe='cd ~/devs/fxeco'
alias wd='cd ~/devs/web/lowband-web'

# just
alias j='just'

# Git
alias gs='git status'
alias gl='git log'
alias gc='git commit'

# nvim -> hx
alias nvim='hx'

# ripgrep exact
alias rgexact='rg -F'

# Weather
alias weather='curl wttr.in'

alias sudo='doas'

alias hc='hyprconf'
