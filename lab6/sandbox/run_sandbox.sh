#!/bin/sh
# Chay mot doan ma (doc tu stdin) trong sandbox. Dung cho CodeExecutionTool.
# Vi du: echo 'print(1+1)' | ./run_sandbox.sh
exec timeout --kill-after=5s 30s docker run --rm -i \
  --network none \
  --memory=256m --memory-swap=256m \
  --cpus=0.5 \
  --pids-limit=64 \
  --read-only \
  --tmpfs /tmp:rw,noexec,nosuid,size=16m \
  --cap-drop=ALL \
  --security-opt no-new-privileges \
  --user sandbox \
  imrs-sandbox:1.0
