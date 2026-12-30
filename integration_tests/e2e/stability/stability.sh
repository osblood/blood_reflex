#!/usr/bin/env bash
# Inside a box that measure.sh has started and prepared. Every line it prints is JSON.
#   stability.sh soak WHO PART ROUNDS SECONDS  all kinds of work at once, round after round: wrong answers, memory, files, disk
#   stability.sh crash WHO TIMES               kill -9 in the middle of work, start again: is what was answered still there?
#   stability.sh flood WHO SECONDS             very many callers, large and broken requests: does it stay up, and answer?
ONLY_NAMES=1 . /opt/hero/bin/measure.sh
post() { curl -sS -m 60 --unix-socket "$S" "http://x/local/hero_reflex/api/$1/rpc" -H 'Content-Type: application/json' --data-binary @-; }
fds() { ls "/proc/$1/fd" | wc -l; }
fire() { # CASE CONNS SECONDS -> the line of load, with the name of the case
  pick "$1"
  local got; got=$(taskset -c 6,14 load "$S" "/local/hero_reflex/api/$d/rpc" "$(jq -nc --arg m "$m" --argjson p "$p" '{jsonrpc:"2.0",id:1,method:$m,params:$p}')" "$2" "$3" 2>"$HOME/said.$1") || true
  jq -c --arg c "$1" --rawfile s "$HOME/said.$1" '. + {case:$c, said:$s[0:400]}' <<<"$got"
}
active() { call run run_query '{"req":{"flow_name":"","status":["queued","running","cancelling"],"since":0,"limit":500,"offset":0}}' | jq '.result | length'; }
up() { # waits until it answers; prints the ms since $1
  local end=$(($(date +%s) + 60))
  until [ "$(call system system_ping '{}' 2>/dev/null | jq -r .result 2>/dev/null)" = pong ]; do [ "$(date +%s)" -lt $end ] || { echo "it does not come back" >&2; hero_proc service logs reflex -n 30 >&2; exit 1; }; sleep 0.01; done
  echo $((($(now) - $1) / 1000000))
}
case $1 in
soak)
  who=$2 first=$(pid)
  for round in $(seq "$4"); do
    a=$(ticks "$first") before=$(disk)
    for w in 'run_math 4' 'run_each 2' 'run_calls 2' 'list 2' 'flow_get 2' 'events 2' 'check 2' 'import 2' 'log_insert 2' 'log_find 1' 'ping 2'; do set -- "$1" "$2" "$3" "$4" "$5" $w; fire "$6" "$7" "$5" > "$HOME/out.$6" & done
    wait
    [ "$(pid)" = "$first" ] || { echo "it was started again in round $round" >&2; exit 1; }
    b=$(ticks "$first")
    jq -sc --arg w "$who" --argjson part "$3" --argjson r "$round" --argjson s "$5" --argjson u $((b - a)) --argjson f "$(fds "$first")" --argjson d0 "$before" --argjson d "$(disk)" --argjson m "$(mem "$first")" \
      '{step:"soak", who:$w, part:$part, round:$r, seconds:$s, good:(map(.good)|add), wrong:(map(.wrong)|add), broken:(map(.broken)|add), said:(map(.said)|map(select(.!=""))|.[0:3]), runs:(map(select(.case|startswith("run_")).good)|add), p99_ms:(map({(.case):(.p99_us/1000)})|add), per_second:(map({(.case):.per_second})|add), cpu_s:($u/100), files:$f, disk_mb:$d, disk_more:($d-$d0)} + $m' "$HOME"/out.*
  done ;;
crash)
  who=$2
  for k in $(seq "$3"); do
    P=$(pid); rm -f "$HOME"/ack.*; fire run_each 4 6 > "$HOME/run.out" & fire run_math 4 6 > "$HOME/run2.out" &
    # Eight writers: each notes a flow only when it had the answer.
    for w in $(seq 8); do ( n=0; while kill -0 "$P" 2>/dev/null; do n=$((n + 1)); f="test_crash_${k}_${w}_$n"
      got=$(jq -nc --arg c "flow $f \"Written before a crash\""$'\ninput n: int = '"$n"$'\n\na = n * 2\noutput a\n' '{jsonrpc:"2.0",id:1,method:"flow_import",params:{req:{format:"hflow",content:$c,overwrite:true,note:""}}}' | post define 2>/dev/null | jq -r '.result.flow_sid // empty' 2>/dev/null) || true
      [ -z "$got" ] || echo "$got" >> "$HOME/ack.$w"; done ) & done
    sleep "3.$k"; kill -9 "$P"; wait; cat "$HOME"/ack.* > "$HOME/acked"
    T=$(now); hero_proc -q service restart reflex; ms=$(up "$T")
    lost=0; while read -r sid; do [ "$(call define flow_get "$(jq -nc --arg s "$sid" '{sid:$s}')" | jq -r '.result.name // empty')" ] || lost=$((lost + 1)); done < "$HOME/acked"
    for i in $(seq 40); do left=$(active); [ "$left" != 0 ] || break; sleep 0.5; done
    ends=$(call run run_query '{"req":{"flow_name":"","status":[],"since":0,"limit":500,"offset":0}}' | jq -c '.result | group_by(.status) | map({(.[0].status): length}) | add')
    jq -nc --arg w "$who" --argjson k "$k" --argjson a "$(wc -l < "$HOME/acked")" --argjson l $lost --argjson ms "$ms" --argjson left "$left" --argjson e "$ends" '{step:"crash", who:$w, time:$k, written:$a, lost:$l, back_ms:$ms, still_running:$left, last_500_runs:$e}'
  done ;;
flood)
  who=$2 P=$(pid)
  tell() { jq -c --arg w "$who" --argjson f "$(fds "$P")" --argjson m "$(mem "$P")" '{step:"flood", who:$w, files:$f} + . + $m'; }
  for w in 'ping 128' 'ping 512' 'list 128' 'run_math 60' 'run_math 128' 'run_each 32' 'import 64'; do set -- "$1" "$2" "$3" $w; fire "$4" "$5" "$3" | tell; done
  # What is still at work ends first: 64 runs at once is the most.
  T=$(now); for i in $(seq 120); do left=$(active); [ "$left" != 0 ] || break; sleep 0.5; done
  jq -nc --argjson l "$left" --argjson ms $((($(now) - T) / 1000000)) '{case:"the runs left over end", status:(if $l == 0 then "yes" else "\($l) go on" end), ms:$ms}' | tell
  # Large: a run over a thousand items, a text of 1 MB in and out, a flow of 400 steps.
  flow='flow test_big_each "A thousand rounds"'$'\n\nxs = lists.range(1000)\nout = each xs -> one(n=item)\n    parallel 16\n    mode collect\noutput k = size(out)\n\nflow one "One"\ninput n: int\nm = n + 1\noutput m\n'
  text=$'flow test_big_text "A large text"\ninput t: string\n\nu = t + \'!\'\noutput k = size(u)\noutput u\n'
  long=$'flow test_big_long "Four hundred steps"\ninput n: int = 1\n\ns0 = n + 1\n'; for i in $(seq 399); do long+="s$i = s$((i - 1)) + 1"$'\n'; done; long+=$'output s399\n'
  head -c 1000000 /dev/zero | tr '\0' x > "$HOME/text"
  one() { # NAME FLOW INPUTS_FILE
    local sid run T; sid=$(jq -nc --arg c "$2" '{jsonrpc:"2.0",id:1,method:"flow_import",params:{req:{format:"hflow",content:$c,overwrite:true,note:""}}}' | post define | jq -r '.result.flow_sid // .error.message')
    T=$(now); run=$(jq -nc --arg f "$sid" --rawfile i "$3" '{jsonrpc:"2.0",id:1,method:"run_flow",params:{req:{flow_sid:$f,inputs:$i}}}' | post run | jq -r '.result.run_sid // .error.message // (.result.diagnostics|tostring)')
    local end; end=$(call run run_wait "$(jq -nc --arg r "$run" '{req:{run_sid:$r,timeout_ms:50000}}')")
    jq -c --arg c "$1" --argjson ms $((($(now) - T) / 1000000)) --arg r "$run" --arg w "$4" '{case:$c, ms:$ms, status:(if .error then (.error.message + " " + $r)[0:300] else .result.status + (if (.result.outputs.preview // "" | contains($w)) then "" else ", WRONG RESULT: \(.result.outputs.preview // "" | .[0:100])" end) end)}' <<<"$end" | tell
  }
  echo '{}' > "$HOME/none"; jq -nc --rawfile t "$HOME/text" '{t:$t}' > "$HOME/large"
  one big_each "$flow" "$HOME/none" '"k":1000'; one big_text "$text" "$HOME/large" 1000001; one big_long "$long" "$HOME/none" 401
  # Broken: every one has to be refused, with an answer.
  no=0; bad=0
  refuse() { local got; bad=$((bad + 1)); got=$(curl -s -m 20 -w '%{http_code}' --unix-socket "$S" "http://x/local/hero_reflex/api/$1/rpc" --data-binary @"$HOME/bad"); case $got in *'"error"'*|4??|*4[0-9][0-9]|*5[0-9][0-9]) ;; *) no=$((no + 1)); echo "not refused: $1 ${got:0:200}" >&2 ;; esac; }
  for i in $(seq 20); do head -c $((i * 500)) /dev/urandom > "$HOME/bad"; refuse define; done
  { printf '{"jsonrpc":"2.0","id":1,"method":"check_document","params":'; head -c 200000 /dev/zero | tr '\0' '['; } > "$HOME/bad"; refuse check
  echo '{"jsonrpc":"2.0","id":1,"method":"nothing","params":{}}' > "$HOME/bad"; refuse run
  echo '{"jsonrpc":"2.0","id":1,"method":"run_flow","params":{"req":{"flow_sid":7}}}' > "$HOME/bad"; refuse run
  echo '{"jsonrpc":"2.0","id":1,"method":"run_wait","params":{"req":{"run_sid":"../../etc/passwd","timeout_ms":1}}}' > "$HOME/bad"; refuse run
  # A deep expression and a flow that calls itself: an answer, no crash.
  deep=$(head -c 5000 /dev/zero | tr '\0' '('); jq -nc --arg c "flow test_deep \"Deep\""$'\n\na = '"$deep"$'1\noutput a\n' '{jsonrpc:"2.0",id:1,method:"check_document",params:{req:{format:"hflow",content:$c,save:false}}}' | post check > "$HOME/deep" || true
  jq -c '{case:"deep", status:(if .result.valid == false or .error then "refused" else "NOT refused" end)}' "$HOME/deep" 2>/dev/null | tell || jq -nc '{case:"deep",status:"no answer"}' | tell
  jq -nc --argjson n $bad --argjson b $no '{case:"broken requests", sent:$n, not_refused:$b}' | tell
  [ "$(pid)" = "$P" ] && same=true || same=false
  call system system_ping '{}' | jq -c --argjson s $same '{case:"after it", answers:(.result=="pong"), same_process:$s}' | jq -c --arg w "$who" '{step:"flood", who:$w} + .' ;;
esac
