# Bridging Patterns: the four sanctioned ways to cross the boundary

Four patterns cover every legitimate C#/GDScript crossing in a 2D Godot game. Anything else is an
anti-bridge. Each pattern states what it is for, its cost, and the failure it prevents.

---

## Pattern 1: Facade node (default)

**Shape:** engine-free C# logic + a thin `partial class ... : Node` that exposes it with `[Export]`
inputs, typed methods, and `[Signal]` outputs. GDScript holds an injected reference to the facade node
and calls typed methods.

**Use when:** a C# subsystem must be driven by scenes (combat resolution, inventory, progression).

**Cost:** one marshalled call per invocation. Negligible for discrete events.

**Prevents:** logic leaking into a node (untestable), and string-based calls.

```
scripts/csharp/Combat/DamageRules.cs      <- pure logic, unit tested, no Node
scripts/csharp/Combat/CombatFacade.cs     <- Node, [Export] + [Signal], ~40 lines
scripts/gd/actors/player_actor.gd         <- @export var combat_facade: Node
```

Rule: the facade contains **no rules**. If a formula appears in the facade, it belongs in the logic
class behind it.

---

## Pattern 2: Signal bridge (events only, either direction)

**Shape:** the producing side declares a signal; the consuming side connects. No references are held
beyond the connection.

**Use when:** the crossing is a fact, not a request: "damage resolved", "save completed", "wave
cleared".

**Cost:** one marshalled emission per event, plus listener execution (signals are synchronous).

**Prevents:** the consumer needing a typed reference to a class it cannot type.

```csharp
// C# producer
[Signal] public delegate void WaveClearedEventHandler(int waveIndex, float durationSec);
EmitSignal(SignalName.WaveCleared, index, duration);
```

```gdscript
# GDScript consumer
wave_director.wave_cleared.connect(_on_wave_cleared)
```

The global `EventBus` is a special case of this pattern. Pick one home for the bus (GDScript or C#) and
keep it there; the crossing then happens in whichever direction is needed, through the same declared
signals.

---

## Pattern 3: Data resource (structured state)

**Shape:** a `Resource` subclass declared in **one** language, used as data by both.

**Use when:** more than three values move together, or designers must author the data as a `.tres`.

**Cost:** by-reference, so effectively free; field access marshals but is cheap.

**Prevents:** BCL container conversions, and 7-argument method signatures that drift.

```csharp
public partial class CharacterStats : Resource
{
    [Export] public int MaxHealth { get; set; } = 10;
    [Export] public float MoveSpeed { get; set; } = 120.0f;
    [Export] public StringName Kind { get; set; } = "unset";
}
```

```gdscript
@export var stats: Resource        # assigned in the inspector; read as stats.max_health
```

Caveat that bites: resources are **shared references** (see `context/godot-engine-facts.md`). If either
side mutates a shared `.tres` at runtime, every user sees it. Mutable per-instance state is
`duplicate()`d at spawn, or kept out of the resource entirely.

---

## Pattern 4: Buffer read once per frame (streams)

**Shape:** the producing side writes into a pre-allocated engine-native container (or a fixed-size
array) that the consuming side reads exactly once per frame.

**Use when:** a per-frame stream genuinely must cross (debug overlays, spatial queries feeding many
consumers, audio analysis).

**Cost:** one crossing per frame instead of N; **zero** allocation if the buffer is pre-allocated at
setup.

**Prevents:** the N-crossings-per-frame pattern that quietly eats the script budget.

```csharp
// allocated once at setup, never re-created
private readonly Godot.Collections.Array _visibleEnemies = new();

public override void _PhysicsProcess(double delta)
{
    _visibleEnemies.Clear();          // reuse, no new allocation
    // ... fill it ...
}

public Godot.Collections.Array GetVisibleEnemies() => _visibleEnemies;
```

Rules: the consumer treats the buffer as **read-only**, and reads it at most once per frame. Two
consumers reading it twice is fine; a consumer mutating it is a defect.

---

## Anti-bridges (refuse these)

| Anti-bridge | What goes wrong | Correct pattern |
|-------------|-----------------|-----------------|
| `obj.Call("method_name", ...)` as normal practice | No compile-time check; renames break silently at runtime; slowest path | 1 (facade) or 2 (signal) |
| GDScript `extends "res://.../Thing.cs"` | Not supported by the engine at all | 1 + 2 |
| Duplicating a rule in both languages "for convenience" | Two sources of truth; they diverge within weeks | One owner per `context/language-split-policy.md` |
| Passing a `List<T>` and converting on arrival | Allocation + per-element conversion, often per frame | 3 (resource) or 4 (buffer) |
| Polling `facade.get_state()` every frame from GDScript | N crossings per frame for data that rarely changes | 2 (signal on change) or 4 (buffer) |
| A "manager" that forwards every GDScript call into C# by string | A giant untyped seam; the worst of both languages | 1 per subsystem |
| Holding a `Node` reference across the boundary without validity checks | Use-after-free errors that look random | Validate, or pass ids |

---

## Choosing between the four

```
Is the crossing a fact that already happened?          -> Pattern 2 (signal)
Does the caller need a return value?                    -> Pattern 1 (facade, typed method)
Does structured data need to move or be authored?       -> Pattern 3 (resource)
Must a per-frame stream cross?                          -> Pattern 4 (buffer, read once)
None of the above?                                      -> The crossing is probably unnecessary.
```

That last line is the most useful one. Most interop findings are removed not by bridging better, but by
moving the code to the side that owns the data - which is exactly what
`context/language-split-policy.md` exists to decide.

---

## Checklist before handoff

- [ ] Every crossing in the diff maps to pattern 1, 2, 3, or 4, named in the change manifest.
- [ ] No anti-bridge from the table above appears anywhere.
- [ ] Facades contain no rules; logic classes contain no `Node`.
- [ ] Buffers are pre-allocated and treated as read-only by consumers.
- [ ] Node references crossing the boundary are validity-checked before use.
- [ ] `interop_boundary_scanner.py` clean (no BLOCKING) and `dotnet build` clean.
