STATUS_LOG="LAB/langextract/tmp_rovodev_status.log"
SMART_PID_FILE="LAB/langextract/tmp_rovodev_smart.pid"
ANALYZE_PID_FILE="LAB/langextract/tmp_rovodev_analyze.pid"
SMART_JSON="LAB/langextract/tmp_rovodev_smart.json"
ANALYZE_JSON="LAB/langextract/tmp_rovodev_analyze.json"
ITER=${1:-10}
INTERVAL=${2:-60}
for ((i=1; i<=ITER; i++)); do
  NOW=$(date +"%F %T")
  SPID=$(cat "$SMART_PID_FILE" 2>/dev/null || echo "-")
  APID=$(cat "$ANALYZE_PID_FILE" 2>/dev/null || echo "-")
  SALIVE="dead"; AALIVE="dead"
  [ -n "$SPID" ] && ps -p "$SPID" >/dev/null 2>&1 && SALIVE="alive"
  [ -n "$APID" ] && ps -p "$APID" >/dev/null 2>&1 && AALIVE="alive"
  SBYTES=$(wc -c < "$SMART_JSON" 2>/dev/null || echo 0)
  ABYTES=$(wc -c < "$ANALYZE_JSON" 2>/dev/null || echo 0)
  echo "$NOW | smart: $SALIVE pid=$SPID bytes=$SBYTES | analyze: $AALIVE pid=$APID bytes=$ABYTES" >> "$STATUS_LOG"
  sleep "$INTERVAL"
done
