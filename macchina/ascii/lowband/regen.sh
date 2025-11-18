#!/usr/bin/fish

set height 14
set width 28

rascii -C block -w $width -H $height -i -c ~/.config/macchina/ascii/lowband/LowbandGradiantCrop.png | sd -F '░' ' ' > ~/.config/macchina/ascii/lowband/lowband.txt
