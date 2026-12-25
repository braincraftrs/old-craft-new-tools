Setting up the server
Copy this folder, ch30, to the computer that will run day and night, and
open a terminal in it. Docker has to be installed there. The steps:
1. mkdir mosquitto && cp mosquitto.conf mosquitto/
2. docker run --rm -it -v ./mosquitto:/c eclipse-mosquitto:2 \
     mosquitto_passwd -c /c/passwords house
   It asks twice for a new password. Letters and digits only, please:
   other signs can get lost in step 4.
3. sudo chown 1883 mosquitto/passwords
   Inside its container the broker is user number 1883. Without this
   line it can't read the file, and doesn't start.
4. echo "MQTT_PASSWORD=the password from step 2" > .env
5. docker compose up -d
6. Open http://<this computer>:8080
   It stays empty until the first node has sent something.
The same password goes into config.py of every node. NAME in that file must
be different for every node: two with one name throw each other out.

Is it running?    docker compose ps
What does it say? docker compose logs store

After a change in page.html or in one of the programs:
   docker compose up -d --build

A copy of the data, at any time:
   docker compose exec store python backup.py
It lands in the folder "backup" next to this file, one for each day of the
week. To make it every night at three, type "crontab -e" and add this line:
   0 3 * * * cd ~/ch30 && docker compose exec -T store python backup.py
Then copy the folder "backup" to another computer, too.
