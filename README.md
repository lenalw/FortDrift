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

circuits/test_track.txt was generated with AI, only to avoid typing the grid letter by letter

`load_car_catalogue` (model/game_model.py): AI added the return type, fixed the `iterdir()` call and improved the docstring

view/ (Lena): AI added the type hints of the functions, because it is repetitive and takes time.
