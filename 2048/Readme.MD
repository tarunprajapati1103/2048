# 2048 Game — Professional Edition

A clean, production-quality Python implementation of the classic 2048 puzzle game built with Pygame.

---

## Project Structure

```
game2048/
├── game2048.py        # Main game file (all logic + rendering)
├── requirements.txt   # Python dependencies
└── README.md          # This file
```

---

## Prerequisites

| Tool    | Minimum Version | Download |
|---------|----------------|----------|
| Python  | 3.8+           | https://python.org/downloads |
| pip     | 21+            | Bundled with Python |

---

## Local Setup & Run

### Step 1 — Clone or download
```bash
git clone https://github.com/your-username/game2048.git
cd game2048
```

### Step 2 — Create a virtual environment
```bash
# Windows
python -m venv venv
venv\Scripts\activate

# macOS / Linux
python3 -m venv venv
source venv/bin/activate
```

### Step 3 — Install dependencies
```bash
pip install -r requirements.txt
```

### Step 4 — Run the game
```bash
python game2048.py
```

---

## Controls

| Key           | Action     |
|---------------|------------|
| Arrow Keys    | Move tiles |
| W A S D       | Move tiles (alternate) |
| R             | Restart game |
| Alt + F4 / ⌘Q | Quit |

---

## Packaging as a Standalone Executable

### Using PyInstaller (Windows / macOS / Linux)

```bash
pip install pyinstaller

# Single executable (recommended)
pyinstaller --onefile --noconsole --name "2048" game2048.py

# Output → dist/2048  (or dist/2048.exe on Windows)
```

### macOS — create a .app bundle
```bash
pyinstaller --onefile --windowed --name "2048" game2048.py
# Output → dist/2048.app
```

---

## Distributing / Deployment Options

### Option A — GitHub Releases (recommended for desktop apps)
1. Build the executable with PyInstaller (see above).
2. Create a new GitHub Release.
3. Upload `dist/2048` (or `.exe`) as a release asset.
4. Share the release URL with users.

### Option B — itch.io (game distribution platform)
1. Build for each target OS (Windows `.exe`, macOS `.app`, Linux binary).
2. Zip each build separately.
3. Create a free account at https://itch.io.
4. Upload → set to "Desktop" → select platform zip files.
5. Publish the page.

### Option C — Web deployment (convert to browser game)
Convert to web using **Pygbag** (WebAssembly):

```bash
pip install pygbag
pygbag game2048.py
# Opens local browser preview at http://localhost:8000

# Build for deployment
pygbag --build game2048.py
# Output → build/web/  → deploy this folder to any static host
```

Deploy the `build/web/` folder to:
- **Netlify**: Drag-drop the folder at https://app.netlify.com/drop
- **GitHub Pages**: Push to a `gh-pages` branch
- **Vercel**: `vercel deploy build/web/`

---

## Code Architecture

```
Game (Controller)
├── Grid  (Pure logic — move, spawn, win/over checks)
└── Renderer (Drawing — header, grid, tiles, overlays)
```

- **`Grid`** — Zero pygame dependency. Fully unit-testable.
- **`Renderer`** — Stateless drawing; receives a `Grid` snapshot per frame.
- **`Game`** — Thin controller: event loop → Grid → Renderer.

---

## Running Tests (optional)

```bash
pip install pytest

# Example: test grid logic only (no display needed)
pytest tests/
```

---

## License

MIT — free to use, modify, and distribute.