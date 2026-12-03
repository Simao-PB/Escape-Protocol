# 🚀 Escape Protocol — Starship Libertas

> A **virtual reality** escape room game built with **Unity 6** and the **XR Interaction Toolkit**.

You wake up aboard the starship **Libertas**, drifting through space. Alarms are blaring, oxygen is leaking and the reactor is unstable. Explore the ship, solve the puzzle in each room and bring its systems back online before it's too late.

![Unity](https://img.shields.io/badge/Unity-6000.3-black?logo=unity)
![C#](https://img.shields.io/badge/C%23-512BD4?logo=dotnet&logoColor=white)
![OpenXR](https://img.shields.io/badge/OpenXR-VR-blue)
![Blender](https://img.shields.io/badge/Blender-F5792A?logo=blender&logoColor=white)

---

## 🎮 Gameplay

The game is split into missions, each tied to a room on the ship:

1. **Wake up**: you start in the crew quarters while the ship is in an emergency state.
2. **Find a tool**: the door is jammed, so you need a crowbar to force it open.
3. **Repair the oxygen system**: find the panel code and turn the valves in the right order.
4. **Emergency signal**: restore the ship's communications.
5. **Repair the reactor**: insert the module and stabilise coolant and pressure.
6. **Cockpit**: pull the final levers and stabilise the ship.

Along the way you get **contextual hints** and on-screen objectives. Emergency lights, particles (steam, sparks), ship vibration and dynamic audio all change as you restore each system.

## 🗺️ Ship layout

| # | Room | Description |
|---|------|-------------|
| 01 | Lounge | Circular central hub connecting every room |
| 02 | Crew quarters | Player starting point |
| 03 | Oxygen room | Code panel and valves |
| 04 | Parts room | Components and tools |
| 05 | Reactor room | Reactor puzzle |
| 06 | Conduit | Access corridor to the cockpit |
| 07 | Cockpit | Final ship controls |
| 08 | Duct | Side maintenance passage |

The base layout was generated procedurally with the Blender Python script [`nave_libertas_v3.py`](nave_libertas_v3.py).

## 🛠️ Built with

- **Unity 6** (`6000.3.10f1`) with **URP** (Universal Render Pipeline)
- **XR Interaction Toolkit** 2.3, **OpenXR** and **XR Hands**
- **Input System**
- **TextMesh Pro** for the in-VR interface
- **Blender** (Python) to generate the 3D ship layout

## 📁 Project structure

```
Assets/
├── Scenes/          # Start (main menu), Mapa Completo (game), ...
├── Scripts/         # Core systems: missions, oxygen, engine, cockpit, doors
├── Scripts_V2/      # Final puzzles, hints, start menu and pause menu
├── Models/          # 3D models (.fbx)
├── Materials/       # Materials
├── Audio/           # Sound effects and music
└── Video/           # Space videos and images (ship windows)
nave_libertas_v3.py  # Blender generator for the ship environment
```

### Main scripts

| Script | Purpose |
|--------|---------|
| `MissionManager` | Drives mission progression and voice-overs |
| `OxygenSystemController` / `O2SystemController` / `O2CodePanel` | Oxygen puzzle (code and valves) |
| `EngineSystemController` / `ReactorPuzzleController` | Reactor and engine puzzle |
| `CockpitFinalController` / `CockpitLever` | Final cockpit sequence |
| `JammedDoor` | Jammed door that needs the crowbar |
| `HintManager` / `TriggerHint` | Hint and objective system |
| `StartMenuController` / `PauseMenuManager` | Start and pause menus in VR |

## ▶️ Running the project

**Requirements:** Unity Hub, Unity `6000.3.10f1` and an OpenXR-compatible headset (e.g. Meta Quest over Link or Air Link).

1. Clone the repository:
   ```bash
   git lfs install
   git clone https://github.com/Simao-PB/Escape-Protocol.git
   ```
2. In **Unity Hub**, choose *Add project from disk* and select the folder.
3. Open the scene `Assets/Scenes/Start.unity`.
4. Connect the headset and press **Play**.

## 🕹️ Controls (VR)

| Action | Input |
|--------|-------|
| Interact / grab | Trigger / Grip |
| Move | Thumbstick |
| Pause menu | Menu button (left controller) |

## 👤 Author

**Simão Barroso** · [GitHub](https://github.com/Simao-PB) · [Portfolio](https://simao-pb.github.io)
