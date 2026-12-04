2D racing game made in Python with Pygame

## Requirements

- Python 3.10 or newer
- A terminal and a graphical environment

## Installation and launch

### Quick launch

The scripts below create the virtual environment (`.venv`) if it does not exist, install the requirements and launch the game.

- Linux / macOS: `./run.sh`
- Windows: double-click `run.bat` (or run `run.bat` in a terminal)

### Manual installation

From the project root:

#### Linux / macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python main.py
```

#### Windows (PowerShell)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
python main.py
```

## Controls

Two players share the keyboard: player 1 on the left, player 2 on the right.
Player 1's letters work on AZERTY and QWERTY keyboards.

| Action                                              | Player 1    | Player 2            |
| --------------------------------------------------- | ----------- | ------------------- |
| Accelerate                                          | Z / W       | Up arrow            |
| Reverse                                             | S           | Down arrow          |
| Turn left / right                                   | Q / A and D | Left / Right arrows |
| Brake (brake while turning to drift)                | Left Shift  | Right Shift         |
| Back to the last checkpoint                         | Left Ctrl   | Right Ctrl          |
| Use the item held                                   | Space       | Enter               |
| Drop a banana / bomb / oil slick (3 traps per race) | X / C / V   | I / O / P           |

In the menus: Left / Right to change a choice, Up / Down to change the number of laps (circuit menu),
Enter to confirm, Esc to go back. During the race, Esc pauses the game and asks if you want to quit.

Before the first race, the rules are shown on 4 pages (controls, how to play, terrains, blocks, items and traps):
Enter for the next page, Esc for the previous one, Tab to skip them. They are not shown again before the next races,
but F1 opens them on every screen except the title screen. Closing them goes back to that screen
(during the race, the race is paused while they are open, then a new 3-2-1 starts).

F2 turns the sounds off or back on, on every screen. On every screen except the title screen, the two round
buttons in the bottom right corner remind the players of F1 (rules) and F2 (sound).

## Tests

```bash
python -m unittest discover -s tests -v
```

## Credits

### Font

- **Jersey 10** by The Soft Type Project Authors ([github.com/scfried/soft-type-jersey](https://github.com/scfried/soft-type-jersey)), licensed under the SIL Open Font License 1.1 (see `assets/fonts/OFL.txt`)

### Sounds

- **Countdown** (`assets/sounds/countdown.mp3`): the countdown sound of _Mario Kart 8_, © Nintendo. It does not belong to us, it is only used for this school project, with no commercial use. Our game is inspired by Mario Kart (items, `?` blocks, banana, star, blue shell), but all its code and the other images and sounds are ours.
- If `countdown.mp3` is removed, the game plays original beeps instead (`countdown_beep.wav` and `countdown_go.wav`), generated with a Python script.

# Note on IA usage

## Lena

circuits/test_track.txt was generated with AI, only to avoid typing the grid letter by letter

circuits/serpentine.txt, circuits/figure_eight.txt and circuits/ice_bridge.txt were generated with AI: I described the circuits I wanted, and AI wrote the grids and checked with a script that the fastest legal lap is the intended one (no shortcut by turning back)

- `load_car_catalogue` (model/game_model.py): AI added the return type, fixed the `iterdir()` call and improved the docstring

- view/: AI added the type hints of the functions, because it is repetitive and takes time.

- view/game*view.py: AI wrote some of the docstrings of GameView (the class, **init**, draw, change_theme and the *draw\*... methods)

- `view/hud.py`: the HUD has a lot of visual elements, so I asked AI to guide me step by step to code it (layout, panels, speed bar, car icon). AI wrote only the checkpoint flags: one flag per checkpoint, grey until it is crossed, then green and waving (the two images `flag_green_1` / `flag_green_2` shown one after the other)

- `view/game_view.py`: AI added the floating winner car on the end screen (the car goes slowly up and down with `math.sin`)

- `view/theme.py` and `view/city_theme.py`: I designed and coded the first version of the theme system a while ago (an abstract `Theme` base class with one subclass per theme, one ground image per terrain). Later my needs evolved (several images per terrain, decor objects, city buildings), so I used AI to go faster: I explained to it in detail the render I wanted for each theme, and it acted as my instructor to improve these classes, guiding me step by step. AI also wrote some parts of the new code: loading several ground images per terrain and the decor objects (`THEME_TILES`, `THEME_OBJECTS`)

- `constants.py` (`THEME_TILES`): I gave AI the information (which images to use for each terrain of each theme, and which ones should come out more often), and AI generated the `THEME_TILES` dictionary and its comments from it.

- Tile images (`assets/tiles/`, `assets/decor/`): the pixel art tiles and decor objects of the themes were generated with AI. I (Lena) was in charge of finding the images, and I first spent several days searching for free top-down assets on [OpenGameArt](https://opengameart.org/), [CraftPix](https://craftpix.net/), [itch.io](https://itch.io/) and [Kenney](https://kenney.nl/). I tested several packs and set up their tiles in the game, but I could not find anything I liked: it was almost impossible to find free, good-looking top-down images that matched our needs and had every terrain type the subject asks for (road, grass, dirt, ice, void...). I also looked on Pinterest, but the images there have no clear license, and we need assets with a free license. I even tried to draw the tiles myself, but I did not like the result. Since I had already lost a lot of time on this, I decided to generate the tiles with AI.

- `view/circuit_renderer.py` (checkpoints): the old checkpoints were a blue see-through square that looked like water. I chose the new look (a white dashed line across the road with a grey flag at each end, the same flag as in the HUD, no checkpoint numbers because their order does not matter) and AI wrote the code from it: `_draw_checkpoint`, `_is_checkpoint`, the new parameters of `_draw_block` and the constants `DASH_LENGTH`, `CHECKPOINT_LINE_WIDTH` and `CHECKPOINT_FLAG_SIZE` in `constants.py`. AI also generated the new circuit previews (`assets/circuits/`) with a script using the game code, and added these methods to `CircuitRenderer` in `docs/UML.md`.

- Docstrings: before the deadline, AI checked that every class and method had a docstring. It wrote some of the missing ones (mostly in `model/block.py`, `model/terrain.py`, `model/item.py`, `model/track_object.py`, and the `setUp` methods of the tests) and the docstrings at the top of each file, then I reread them.

## Sabby

Car physics, terrains, controls and HUD: Claude (Anthropic) was used as a tutor and helper.

- Syntax and debugging: AI helped fix errors and crashes (indentation, missing imports, wrong names, module not found).

- `model/car.py`: AI provided the physics relations and the original constants, which were fine-tuned by hand later (velocity vector split into forward and sideways speed, grip and drift rules, air drag, ground friction, wall bounce, handbrake, wall collision, car presets constants).

- `model/terrain.py`: AI helped design the `Terrain` classes and suggested the starting values, which were hand-tuned in game after testing.

- `view/hud.py` and `view/skid_marks.py`: AI was used to conceptualize the HUD (grip bar behaviour, layout) and later fine-tuned by hand.

- Car-to-car collision (`Car.collide_with`, `mass` of each preset): the code was written with AI, then tested in game.

- Rules window and 3-2-1 countdown (`view/game_view.py`, countdown in `model/game_model.py`, `RULES` and `COUNTDOWN` states in `controller/game_controller.py`): I chose what to show and how it should look (one numbered card with a picture per rule, the same keyboard map for both players with their own keys, Left Ctrl to respawn for player 1). AI was used to write the base code from these choices, then I reviewed it and modified it to my liking.

- `docs/UML.md` (UML class diagram of the whole project): lots of help from AI from the code (classes, attributes, methods, inheritance and links between the classes), then checked against the code by the team.

## Ines

Circuit loading, blocks, race logic, special blocks, obstacles, car health, items, traps and tests: Claude (Anthropic) was used as a tutor and helper.

- `model/block.py`, `model/race.py`, `model/circuit.py`: I chose the features (what each block does, how laps and checkpoints work, going back to the last checkpoint). AI proposed the class structure (abstract `Block` class, `SpecialBlock` parent class, `Race` class) and wrote a first version of the code, which I added commit by commit, tested in game and fixed when it did not work.

- Items and traps (`model/item.py`, `model/track_object.py`, `?` blocks): inspired by Mario Kart. I chose the items and the rules (one item at a time, 3 traps per player and per race, keys X C V / I O P). AI wrote a first version of the code (abstract `Item` and `TrackObject` classes, random item with rarity weights).

- `circuits/special_blocks.txt`, the `?` blocks on every track and the previews in `assets/circuits/`: the grids were designed with AI.

- Images of the blocks (`assets/blocks/`, except `finish.png`) and of the mushroom, banana, bomb and star (`assets/items/`): drawn with AI-generated pygame code.

- Countdown: AI generated the beeps (`countdown_beep.wav`, `countdown_go.wav`) with a Python script, and wrote the code that plays the Mario Kart 8 countdown (see Credits) or the beeps if it is missing.

- `tests/`: AI wrote the unit tests for the race, the circuit, the blocks, the car health and the items. Writing them found a real bug (checkpoints did not cancel the special block effects) that I fixed.
