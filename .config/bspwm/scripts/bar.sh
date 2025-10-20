#!/bin/bash

# Максимально сочная панель сверху
#
# 1 - "NET", загорается красным если нет подключения к
#   интернету
#
# 2 - Часы, после 00:00 и до 6:30 горят красным, напоминание
#   идти спать
#
# 3 - Заряд батареи, горит зелёным когда подключён кабель,
#   жёлтым когда осталось меньше 15% и красным когда меньше
#   5%
#
# 4 - Примерное время до полной разрядки или зарядки

while true; do
    # Используем цвета от WAL чтобы по цветам панель была
    # как обои

    if [ -f "${HOME}/.cache/wal/colors.sh" ]; then
        source "${HOME}/.cache/wal/colors.sh"
    fi

    COLOR_NORMAL="${foreground:-#FFFFFF}"
    COLOR_WARNING='#FFFF00'
    COLOR_CRITICAL='#FF0000'
    COLOR_CHARGING='#00FF00'

    if ping -c 1 8.8.8.8 &> /dev/null; then
        INTERNET_FORMATTED="%{F${COLOR_NORMAL}}NET%{F-}"
    else
        INTERNET_FORMATTED="%{F${COLOR_CRITICAL}}NET%{F-}"
    fi

    CURRENT_TIME_DISPLAY=$(date "+%H:%M")
    CURRENT_TIME_RAW=$(date "+%H%M")
    if [[ "$CURRENT_TIME_RAW" > "0000" && "$CURRENT_TIME_RAW" < "0630" ]]; then
        TIME_FORMATTED="%{F${COLOR_CRITICAL}}${CURRENT_TIME_DISPLAY}%{F-}"
    else
        TIME_FORMATTED="%{F${COLOR_NORMAL}}${CURRENT_TIME_DISPLAY}%{F-}"
    fi

    ACPI_OUTPUT=$(acpi)
    
    if [ -n "$ACPI_OUTPUT" ]; then
        BATTERY_PERCENT_RAW=$(echo "$ACPI_OUTPUT" | grep -o '[0-9]\+%' | tr -d '%')
        
        if echo "$ACPI_OUTPUT" | grep -q "Charging"; then
            BATTERY_COLOR=$COLOR_CHARGING
        elif (( BATTERY_PERCENT_RAW <= 5 )); then
            BATTERY_COLOR=$COLOR_CRITICAL
        elif (( BATTERY_PERCENT_RAW <= 15 )); then
            BATTERY_COLOR=$COLOR_WARNING
        else
            BATTERY_COLOR=$COLOR_NORMAL
        fi
        
        BATTERY_PERCENT_FORMATTED="%{F${BATTERY_COLOR}}${BATTERY_PERCENT_RAW}%%"
        
        if echo "$ACPI_OUTPUT" | grep -q "Discharging\|Charging"; then
            BATTERY_TIME_REMAINING=$(echo "$ACPI_OUTPUT" | cut -d, -f3 | cut -c -9 | tr -d '[:space:]')
            BATTERY_FORMATTED="${BATTERY_PERCENT_FORMATTED}%{F-}   |   %{F${COLOR_NORMAL}}${BATTERY_TIME_REMAINING}%{F-}"
        else
            BATTERY_FORMATTED="${BATTERY_PERCENT_FORMATTED}%{F-}   |   %{F${COLOR_NORMAL}}Charged%{F-}"
        fi
    else
        BATTERY_FORMATTED="%{F${COLOR_CRITICAL}}NO BATT%{F-}"
    fi

    echo "%{c}${INTERNET_FORMATTED}   |   ${TIME_FORMATTED}   |   ${BATTERY_FORMATTED}"

    # Засыпаем на 5 секунд
    sleep 5
done