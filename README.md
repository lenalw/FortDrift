2D racing game made in Python with Pygame

## Requirements

- Python 3.10 or newer
- A terminal and a graphical environment

## Installation and launch

From the project root:

### Linux / macOS

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
cp .env.example .env
python main.py
```

### Windows (PowerShell)

```powershell
python -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install --upgrade pip
python -m pip install -r requirements.txt
Copy-Item .env.example .env
python main.py
```

## Configuration

The window can be configured in `.env`:

```env
WINDOW_WIDTH=1024
WINDOW_HEIGHT=768
FPS=60
```

The `.env` file is ignored by Git (see `.gitignore`). Do not put secrets meant for the repository in it.

## Tests

```bash
python -m unittest discover -s tests -v
```

## Credits

### Font

- **Jersey 10** by The Soft Type Project Authors ([github.com/scfried/soft-type-jersey](https://github.com/scfried/soft-type-jersey)), licensed under the SIL Open Font License 1.1 (see `assets/fonts/OFL.txt`)

# Note on IA usage

## Lena

circuits/test_track.txt was generated with AI, only to avoid typing the grid letter by letter

`load_car_catalogue` (model/game_model.py): AI added the return type, fixed the `iterdir()` call and improved the docstring

view/: AI added the type hints of the functions, because it is repetitive and takes time.

view/game*view.py: AI wrote some of the docstrings of GameView (the class, **init**, draw, change_theme and the *draw\*... methods)

`view/hud.py`: the HUD has a lot of visual elements, so I asked AI to guide me step by step to code it (layout, panels, speed bar, car icon). AI wrote only the checkpoint flags: one flag per checkpoint, grey until it is crossed, then green and waving (the two images `flag_green_1` / `flag_green_2` shown one after the other)

## Sabby

Car physics, terrains, controls and HUD: Claude (Anthropic) was used as a tutor and helper.

- Syntax and debugging: AI helped fix errors and crashes (indentation, missing imports, wrong names, module not found).

- `model/car.py`: AI provided the physics relations and the original constants, which were fine-tuned by hand later (velocity vector split into forward and sideways speed, grip and drift rules, air drag, ground friction, wall bounce, handbrake, wall collision, car presets constants).

- `model/terrain.py`: AI helped design the `Terrain` classes and suggested the starting values, which were hand-tuned in game after testing.

- `view/hud.py` and `view/skid_marks.py`: AI was used to conceptualize the HUD (grip bar behaviour, layout) and later fine-tuned by hand.
