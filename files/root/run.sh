#!/bin/bash

PIDS=()
export EDITOR=nano

function stop_services() {
  for pid in "${PIDS[@]}"; do
    kill -TERM "$pid" 2>/dev/null
  done
}

trap stop_services SIGHUP SIGINT SIGQUIT SIGTERM

# Run scripts
if [ -d /root/run.d ]; then
  for i in /root/run.d/*.sh; do
    if [ -f $i ]; then
      bash "$i" start &
      PIDS+=($!)
    fi
  done
  unset i
fi

# Show start app
if [ "$CLOUD_ENV" = "dev" ]; then
  echo "Started dev app"
else
  echo "Started prod app"
fi

# Wait process
tail -f /dev/null &
PIDS+=($!)
wait

# Shutdown
echo "Shutdown container"