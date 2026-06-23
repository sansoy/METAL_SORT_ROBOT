# CLAUDE.md

This file provides guidance to Claude Code (claude.ai/code) when working with code in this repository.

## What This Is

This is the **Universal Robots URCaps SDK** — a development kit for building URCaps (plugins/extensions) for Universal Robots' PolyScope robot control software. The repo contains the API JARs, a Maven archetype, sample projects, documentation, and tooling scripts.

## Prerequisites & Initial Setup

Before developing any URCap, run the setup script from this directory to install the API JARs and archetype into your local Maven repository:

```bash
./install.sh
```

Requires: `mvn`, `ant`, `dialog`, `sshpass` (install.sh will prompt to install the apt packages if missing).

**Known issue — embedded parent POM**: The API JARs contain `META-INF/maven/.../pom.xml` files that reference a private parent (`com.ur:parent-modules:pom:1.0-SNAPSHOT`). Modern Maven (3.9+) reads the embedded POM and fails trying to resolve that parent. Work around by reinstalling each API JAR with an explicit minimal POM:

```bash
cat > /tmp/minimal-pom.xml <<'EOF'
<?xml version="1.0" encoding="UTF-8"?>
<project>
  <modelVersion>4.0.0</modelVersion>
  <groupId>com.ur.urcap</groupId>
  <artifactId>api</artifactId>
  <version>VERSION</version>
  <packaging>jar</packaging>
</project>
EOF
# Replace VERSION and JAR_PATH for each API version you need:
mvn install:install-file -Dfile=JAR_PATH -DpomFile=/tmp/minimal-pom.xml \
  -DgroupId=com.ur.urcap -DartifactId=api -Dversion=VERSION -Dpackaging=jar
```

## Creating a New URCap Project

Run the interactive project generator from the directory where you want the project created:

```bash
./newURCap.sh
```

This calls `mvn archetype:generate` under the hood, prompting for groupId, artifactId, robot series compatibility (CB3/e-Series/both), and API version. The generated project is placed in a directory named `<groupId>.<artifactId>`.

To update an existing URCap's compatibility flags:

```bash
./upgradeURCap.sh
```

## Build & Deploy

All commands run from inside a URCap project directory (where `pom.xml` lives):

| Goal | Command |
|------|---------|
| Build (produces `.urcap` in `target/`) | `mvn package` |
| Deploy to local PolyScope instance | `mvn install -Plocal` |
| Deploy to physical robot | `mvn install -Premote` |
| Deploy to URSim (local path) | `mvn install -Pursim` |
| Deploy to URSim running in a VM | `mvn install -Pursimvm` |

Configure connection targets in `pom.xml` under `<properties>`:
- `<urcap.install.host>` — robot IP for `-Premote`
- `<ursim.home>` — filesystem path for `-Pursim`
- `<ursimvm.install.host>` — VM IP for `-Pursimvm`

Default robot credentials: username `root`, password `easybot`.

## Python Utilities

Send URScript commands to a robot over TCP (port 30003):

```bash
python3 ursim.py
```

Upload a `.urcap` file to a robot/simulator via FTP:

```bash
python3 urcap.py
```

## Architecture

### OSGi Bundle Model

Every URCap is an OSGi bundle packaged as a `.urcap` file (which is just a renamed JAR). The entry point is a `BundleActivator` (`Activator.java`) that registers services with the OSGi context via `context.registerService()`.

### Core Service Types

- **`InstallationNodeService`** — contributes a configuration panel to the PolyScope Installation screen; holds persistent settings
- **`ProgramNodeService`** — contributes a node that appears in robot programs (the "Instructions" panel)
- **`ToolbarContribution`** — adds a persistent toolbar button visible across all PolyScope screens

Each service has a paired `NodeContribution` class (the controller) and a UI definition.

### Two UI Approaches

**Swing-based** (`samples/swing/`): Java AWT/Swing components. Use `V5Style` for e-Series styling or `V3Style` for CB3. Preferred for complex, interactive UIs.

**HTML-based** (`samples/html/`): HTML/JS/CSS resources embedded in `src/main/resources/`. The HTML view communicates with Java via `RPC` calls. Simpler for web-familiar developers.

### Service Registration Pattern (Activator.java)

```java
public class Activator implements BundleActivator {
    public void start(BundleContext context) {
        context.registerService(InstallationNodeService.class, new MyInstallationService(), null);
        context.registerService(ProgramNodeService.class, new MyProgramNodeService(), null);
    }
    public void stop(BundleContext context) {}
}
```

The `Bundle-Activator` manifest header (set in `pom.xml` via `<urcap.bundleActivator>`) must point to this class.

### Robot Series Compatibility

- **CB3** (PolyScope 3.x): API versions 1.0.0 through 1.12.0
- **e-Series** (PolyScope 5.x): API versions 1.0.0 through 1.18.0 (latest)
- Set via `<urcap.compatibility.CB3>` and `<urcap.compatibility.eSeries>` in `pom.xml`

### Sample Projects Reference

| Category | Path | What it shows |
|----------|------|---------------|
| HTML basics | `samples/html/com.ur.urcap.examples.helloworld/` | Minimal HTML URCap |
| Swing basics | `samples/swing/com.ur.urcap.examples.helloworldswing/` | Minimal Swing URCap |
| Background daemon | `samples/html/com.ur.urcap.examples.mydaemon/` | Long-running service process |
| Toolbar | `samples/swing/com.ur.urcap.examples.mytoolbar/` | ToolbarContribution |
| Gripper driver | `samples/driver/gripper/` | Hardware driver pattern |

Full tutorials are in `doc/urcap_tutorial_html.pdf` and `doc/urcap_tutorial_swing.pdf`.
