#!/bin/bash
echo "[init] Waiting for NameNode to leave safe mode..."
until OUT=$(hdfs dfsadmin -safemode get 2>&1) && echo "$OUT" | grep -q "Safe mode is OFF"; do
  echo "[init] Not ready: $OUT"
  sleep 5
done
echo "[init] Safe mode is OFF."

echo "[init] Creating directory"
hdfs dfs -mkdir -p /user/hive/warehouse /user/flink/lib /user/flink/plugins /user/flink/jars

echo "[init] Setting up owner directory"
hdfs dfs -chown -R hive:hadoop /user/hive
hdfs dfs -chown -R flink:hadoop /user/flink

echo "[init] Done."

