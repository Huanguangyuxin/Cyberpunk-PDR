#!/bin/zsh
set -eu
# Two complete pairs in reverse order, ten samples per view and run.
export PDR_LOAD_GUARD=1 PDR_COMBINED_WALK=1
for order in AB BA;do
  mkdir -p "$EV/$order/control"
  cp "$EV/views.json" "$EV/$order/views.json"
  cp "$EV/views.json" "$EV/$order/control/views.json"
  for slot in 1 2;do
    if test "$order[$slot]" = A;then
      folder="$EV/$order/control";version=v57;port=64957
    else
      folder="$EV/$order";version=v61;port=64961
    fi
    if test -e "$folder/$version/$version.json";then exit 5;fi
    date;echo "$folder" "$version"
    node "$V/hud.mjs" "$port" "$version" "$folder" 15000 > "$folder/hud.log" 2>&1 || { tail -c 550 "$folder/hud.log"; test -s "$folder/routes/routes.json"; }
  done
done
