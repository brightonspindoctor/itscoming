# It's coming

A co-op survival board game: twelve months, a small camp, and something on its way.

- `online-game/` is the playable single player version. `site/` is the game itself: `data.js` holds the numbers and card text, `engine.js` the rules, `ui.js` the screens, `tutorial.js` the guided first month, `img/` the art. `bot.js` plays many games to look for faults (`cd online-game && node bot.js 1000`). The Python files make the board, buildings, figures, dice and coins.
- `look-and-design/` is the clay art and the scripts that made it. Many scripts are kept as they were run, with fixed paths from the machine they ran on.
- `balance-test/` is the C++ simulations used to balance the rules.

## Changing the game

Normal and hard mode are in `MODES` in `data.js`: normal rolls the boon die each month, hard gives 1 cube.

Edit `online-game/site/`, run the bot and `node tutorial_test.js`, then republish the changed files to the game's page. A change here does not update the page by itself. If a rule change would break saved games, raise `VERSION`.

The handwriting font, Gochi Hand, is by Huerta Tipografica under the SIL Open Font License 1.1.
