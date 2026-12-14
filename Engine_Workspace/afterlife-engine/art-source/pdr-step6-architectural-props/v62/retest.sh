#!/bin/zsh
# Run from author root, with the frozen dist directories already served on both ports.
set -eu
: "${A:?}" "${S:?}" "${V:?}" "${EV:?}" "${OLD:?}" "${BASE:?}" "${D:?}"
cd "$A"
export PDR_LOAD_GUARD=1 PDR_COMBINED_WALK=1
R="$EV/paired-$(date +%H%M%S)"
mkdir -p "$R/control"
for dir in "$R" "$R/control";do cp "$EV/views.json" "$dir/";done
function check_supply {
 local power=$(pmset -g batt)
 { date; echo "$power"; } >> "$R/power.log"
 if [[ "$power" != *"AC Power"* || "$power" == *"discharging"* ]];then echo "Supply unstable";return 1;fi
}
for version in v62 v61;do
 if [[ "$version" == v62 ]];then port=64963;folder="$R";else port=64962;folder="$R/control";fi
 check_supply
 node "$V/observe.mjs" "$port" views "$folder" > "$folder/observe.log" 2>&1
 check_supply
 node "$V/hud.mjs" "$port" "$version" "$folder" 15000 > "$folder/hud.log" 2>&1
 check_supply
 node "$OLD/profile_long.mjs" "$port" long "$folder" > "$folder/profile.log" 2>&1
done
check_supply
python3 "$V/paired.py" "$R"
