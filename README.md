# Galaxy 3D Simulator

[Run in your browser](https://pubino.github.io/galaxy-3d-sim/).

The browser builds its 13 initial conditions and reference paths from the
original Java source. Python preserves the canvas's softened drift-and-kick
update, which the Java program runs under all three integrator labels.
Azimuth and elevation change the projected view. **Step** advances one
integration step, and timing edits apply on the next step.

Preview with `docker-compose up --build preview` on http://localhost:8000.
Run the Java comparison, Python checks, and Chromium tests with
`docker-compose run --build --rm test`. Run the JavaScript checks with
`docker-compose run --build --rm js-check`.



Part of [Prof. Robert Vanderbei's Java Applications](https://pubino.github.io/vanderbei-apps#galaxy-3d-sim).

A Java-based 3D gravitational N-body simulator by Professor Robert Vanderbei, Princeton University. This application visualizes orbital mechanics and celestial body interactions in three dimensions, using a leapfrog integrator for accurate 3D orbital simulations including Sitnikov problem configurations and various choreographic solutions.

## Running the Application

### Prerequisites

- Java 11 or later (tested with Java 25)

### Quick Start

From the `galaxy-3d-sim` directory:

```bash
# Build and run
make run

# Or build the macOS app and double-click it
make app
open dist/Galaxy3dSimulator.app
```

### Usage

1. **Select a simulation** from the "Instance" dropdown menu
2. Click **Start** to begin the animation
3. Use **Pause/Play** to control the simulation
4. Adjust parameters:
   - **dt**: Time step for numerical integration
   - **warp**: Speed multiplier (frames computed per display update)
   - **n**: Number of bodies (for configurable simulations)

### Available Simulations

| Simulation | Description |
|------------|-------------|
| Rosette4 | Four-body rosette pattern in 3D |
| BorderCollie4 | Complex 4-body periodic solution |
| Sitnikov | Classic Sitnikov problem (3-body) |
| Sitnikov2 | Sitnikov problem variant |
| Test1-9 | Various test configurations |

### Numerical Integrators

The desktop menu offers LeapFrog, TrapNewt, and Animate Only. Its canvas applies the same softened drift-and-kick update for each selection.

## Development

### Project Structure

```
galaxy-3d-sim/
├── astro/galaxy/
│   ├── Galaxy3d.java       # Main application (JApplet-based GUI)
│   ├── GalaxyCanvas3d.java # 3D animation canvas and physics engine
│   └── Body3d.java         # 3D celestial body class
├── myutil/
│   ├── AppletFrame.java    # Frame wrapper for running applets standalone
│   ├── GL.java             # Graphics library for 2D drawing
│   ├── SL.java             # String/number parsing utilities
│   └── Format.java         # Number formatting utilities
├── scripts/
│   ├── build.sh            # Build JAR file
│   ├── create-app-bundle.sh    # Create macOS .app bundle
│   ├── setup-notarization.sh   # Setup Apple credentials
│   └── sign-and-notarize.sh    # Sign and notarize for distribution
├── Makefile                # Build automation
├── README.md
└── .gitignore
```

### Building with Make

```bash
# Build JAR file
make

# Build macOS app bundle (with bundled JRE)
make app

# Build and run
make run        # Run JAR
make run-app    # Run macOS app

# Clean build artifacts
make clean      # Remove build directory
make distclean  # Remove build and dist directories
```

### Make Targets

| Target | Description |
|--------|-------------|
| `make` or `make jar` | Compile and create JAR file |
| `make app` | Build macOS .app bundle (unsigned, with bundled JRE) |
| `make sign` | Sign and notarize for distribution |
| `make run` | Build and run the JAR |
| `make run-app` | Build and run the .app bundle |
| `make clean` | Remove build artifacts |
| `make distclean` | Remove all generated files including dist |
| `make help` | Show help message |

### Compiling Manually

```bash
# Compile all files (from galaxy-3d-sim directory)
javac -d build -sourcepath . astro/galaxy/Galaxy3d.java

# Run
java -cp build astro.galaxy.Galaxy3d
```

## 3D Visualization

The 3D simulation projects the z-coordinate onto brightness, creating a depth effect:
- Bodies closer to the viewer appear brighter
- Bodies further away appear dimmer
- Path trails also show depth through brightness variation

## History

This simulator was originally written as a Java Applet for web browsers. It has been updated to run as a standalone desktop application. The physics engine implements a leapfrog integrator for solving the gravitational N-body problem in three dimensions.

## References

- Sitnikov problem: https://en.wikipedia.org/wiki/Sitnikov_problem
- N-body problem: https://en.wikipedia.org/wiki/N-body_problem
- Leapfrog integration: https://en.wikipedia.org/wiki/Leapfrog_integration
