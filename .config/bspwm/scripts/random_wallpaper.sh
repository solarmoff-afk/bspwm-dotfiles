#!/bin/sh

WALLPAPER_DIR="/home/iusearch/wallpapers/"

RANDOM_WALLPAPER=$(find "$WALLPAPER_DIR" -type f | shuf -n 1)

# Это если wal нету
# feh --bg-scale "$RANDOM_WALLPAPER"

# Используем wal чтобы в терминале была тема под обои
wal -i "$RANDOM_WALLPAPER"