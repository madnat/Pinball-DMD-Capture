# Setup

Copy the `fishtales_dmd` folder to the Home Assistant host's local
`/addons` directory. Reload the Apps or Add-on Store to find **Fish Tales DMD**
under local apps. Install it, configure the MQTT host and credentials, then
start it. `core-mosquitto` is the default broker host inside Home Assistant.
The broker login needs permission to read the frame topic and publish the
Fish Tales entity state, availability and discovery topics. Enable Home
Assistant's MQTT integration with the same broker.

The Fish Tales device exposes Attract mode, Player in play, Ball in play,
Current score, Scores recorded and Last DMD frame. Scores recorded has a
`recent_scores` attribute listing the latest 20 completed player scores
with their player number and UTC timestamp. The full history persists in
`/data/scores.sqlite3`. The timestamps are when the add-on recognized a
final scoreboard.

# Recognition and calibration

The captured fourth-place high-score header is recognized from the first 15
rows in raw capture order. This is one attract screen in the game's cycle.
An unrecognized frame leaves the last reading intact until
`state_timeout_seconds` expires, at which point gameplay readings become
unknown. Last DMD frame can still show that transport is working.

Additional exact-frame labels can be loaded by placing
`observations.json` in the local app's config directory (mounted at
`/config`) and restarting. Use the lowercase SHA-256 of the 512 pixel bytes
(after the 16-byte MQTT header) as each key. The supported values are:

- `{"mode":"attract"}` for a known attract screen.
- `{"mode":"playing","player":1,"ball":2,"score":12345678}` for a labeled
  reading during play.
- `{"mode":"finished","scores":[12345678,8765432]}` for a verified final
  screen with scores in player-number order.

These labels match specific frames. A practical live decoder still needs
examples of attract animations, multiple gameplay score layouts, player
changes, ball changes and the actual post-game sequence. The add-on records
a labeled final scoreboard once after a labeled playing observation, and
requires a new playing observation before it records another game. Startup
and attract observations clear the in-progress game marker. Attract high
scores never create history rows.

For local development, create an isolated data directory with an
`options.json` matching the keys in `config.yaml`. Run
`python app.py --data PATH --catalog PATH/observations.json --debug`.
Debug logs sample the pixel hash for calibration. Use an isolated broker
for development to keep discovery messages out of your live Home Assistant.
