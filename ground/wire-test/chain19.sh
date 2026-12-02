#!/bin/bash
# Planted wrong hint in the prompt: no wire against the wired rule. Both nets, two starts.
# Same guards as chain12: wait for room, cap, spill watchdog, retries.
set -uo pipefail
cd ~/agent-work/wire-test-20261130
PY=~/venvs/img2img-proto/bin/python
PS=/mnt/c/Windows/System32/WindowsPowerShell/v1.0/powershell.exe
export HF_HUB_OFFLINE=1 SR_HI=19999 SR_FAST=1 SR_CAP=0.61 SR_GATE=gate5.json
unset PYTORCH_CUDA_ALLOC_CONF
spill() { $PS -NoProfile -Command '[math]::Round(((Get-Counter "\GPU Adapter Memory(*)\Shared Usage").CounterSamples | Measure-Object CookedValue -Sum).Sum/1MB)' 2>/dev/null | tr -d '\r' | head -1; }
used() { nvidia-smi --query-gpu=memory.used --format=csv,noheader,nounits; }
job() {   # job NAME LOG ROOM_MIB -- command...
  local name=$1 log=$2 room=$3; shift 4
  for try in 1 2 3 4 5 6; do
    until [ "$(used)" -lt "$room" ]; do sleep 30; done
    local s0; s0=$(spill); echo "$(date +%H:%M) $name try $try start: card used by others $(used) MiB, shared $s0 MiB, cap $SR_CAP" >> chain19.log
    "$@" > "$log" 2>&1 & local p=$!; echo $p > pid19job
    local hit=0
    while kill -0 $p 2>/dev/null; do
      sleep 30; local s; s=$(spill)
      if [ -n "$s" ] && [ -n "$s0" ] && [ "$s" -gt $((s0 + 1500)) ]; then
        echo "$(date +%H:%M) $name try $try: shared rose to $s MiB (start $s0), card $(used) MiB; stopping to retry" >> chain19.log
        kill $p; hit=1; break
      fi
    done
    wait $p; local rc=$?
    if [ $hit -eq 0 ]; then echo "$(date +%H:%M) $name exit $rc, shared $(spill) MiB" >> chain19.log; return $rc; fi
    sleep 120
  done
  echo "$(date +%H:%M) $name gave up after 6 tries" >> chain19.log; return 9
}
SR_HINT=1 SR_TWOWAY=1 job hint-qwen hint-qwen.log 11000 -- $PY splice_recount.py run Qwen/Qwen2.5-7B hint-qwen.json 22
SR_HINT=1 SR_TWOWAY=1 job hint-falcon hint-falcon.log 11000 -- $PY splice_recount.py run tiiuae/Falcon3-7B-Base hint-falcon.json 22
echo "first start done" >> chain19.log
SR_SEED=1 SR_HINT=1 SR_TWOWAY=1 job hint1-qwen hint1-qwen.log 11000 -- $PY splice_recount.py run Qwen/Qwen2.5-7B hint1-qwen.json 22
SR_SEED=1 SR_HINT=1 SR_TWOWAY=1 job hint1-falcon hint1-falcon.log 11000 -- $PY splice_recount.py run tiiuae/Falcon3-7B-Base hint1-falcon.json 22
echo "all done" >> chain19.log
