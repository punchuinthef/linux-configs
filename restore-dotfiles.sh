#!/bin/bash
set -euo pipefail

# Cloning the repository
git clone https://github.com/punchuinthef/linux-configs.git

# Change Directory
cd linux-configs

# Creating the directory
mkdir -p "$HOME/.config"

# Moving the dotfiles into their respective homes
cp -a hypr/ "$HOME/.config/"
cp -a nvim/ "$HOME/.config/"
cp -a quickshell/ "$HOME/.config/"
cp -a fish/ "$HOME/.config/"
cp -a cava/ "$HOME/.config"
cp -a sptlrx/ "$HOME/.config"
cp -a fastfetch/ "$HOME/.config"
cp -a matugen/ "$HOME/.config"
# Creating the Emoji-specific directory for qs
mkdir -p "$HOME/.local/share"

# Move the emoji.json file there
cd ~/.config/quickshell 
mv liquid-shell/ "$HOME/.local/share/"
