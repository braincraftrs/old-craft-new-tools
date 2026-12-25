#!/bin/sh
# End to end: broker, collector, table. Needs mosquitto, mosquitto_pub and paho-mqtt.
# Usage, from the code folder: sh test/try_listen.sh [python]
umask 077; PY=${1:-python3}; CODE=$(pwd); DIR=$(mktemp -d); NOW=$(date +%s); PORT=1883
# the broker as in Chapter 27: nobody gets in without a name and a password
printf 'north:scale-secret\nstore:store-secret\n' > "$DIR/passwd"; mosquitto_passwd -U "$DIR/passwd"; chmod 600 "$DIR/passwd"
[ "$(id -u)" = 0 ] && chown -R mosquitto "$DIR"      # started by root, the broker changes to its own user
printf "listener $PORT 127.0.0.1\nallow_anonymous false\npassword_file $DIR/passwd\nmax_queued_messages 100000\n" > "$DIR/m.conf"
mosquitto -c "$DIR/m.conf" > "$DIR/broker.log" 2>&1 & B=$!
sleep 1
echo store-secret > "$DIR/password.txt"
cd "$DIR"; "$PY" -u "$CODE/ch27/listen.py" > out.log 2>&1 & L=$!
sleep 2
send() { mosquitto_pub -u north -P scale-secret -q 1 -t hives/north/scale -m "$1"; }
send "{\"t\": $NOW, \"raw\": 482113, \"temp\": 17.4, \"battery\": 3712}"
send "{\"t\": $NOW, \"raw\": 482113, \"temp\": 17.4, \"battery\": 3712}"   # same again
send "rubbish"
send '{"t": Infinity, "raw": 1}'
send "{\"t\": 5, \"raw\": 1}"                                               # clock was wrong
mosquitto_pub -q 1 -t hives/north/scale -m "{\"t\": $NOW, \"humidity\": 50}" 2>/dev/null && OPEN=yes   # no password: must be refused
sleep 1
ROWS=$("$PY" -c "import sqlite3; print(sqlite3.connect('$DIR/readings.db').execute('select count(*) from readings').fetchone()[0])")
kill -0 $L && ALIVE=yes
kill $L $B
cat out.log
[ "$ROWS" = 3 ] && [ "$ALIVE" = yes ] && [ -z "$OPEN" ] && echo "listen OK" || { echo "FAILED rows=$ROWS open=$OPEN"; exit 1; }
