# C# / GDScript Interop Rules (Godot 4)

The cost model and the hard constraints. Everything here is a property of the engine, not a preference;
`context/godot-engine-facts.md` pins the version-specific parts and marks what must be re-verified
against the installed build.

---

## 1. Hard constraints

| Constraint | Consequence |
|------------|-------------|
| No cross-language script inheritance | Bridges are composition + signals only. A shared base class must exist in one language and be used only there. |
| C# classes deriving from a Godot type must be `partial` | `public partial class Player : CharacterBody2D` - the generator adds the engine plumbing |
| C# changes require a build | The editor and the running game see nothing until compilation succeeds; a GDScript-only change does not |
| `delta` is `double` in C#, `float` in GDScript | Casting at the boundary is normal; do it once, not in a loop |
| Signals are declared as delegates in C# | `[Signal] public delegate void DamageDealtEventHandler(int amount);` -> `SignalName.DamageDealt` |
| GDScript cannot type a variable as a C# class | Type as `Node` (or the engine base) and rely on signals / typed methods |

---

## 2. Type crossing table

| Type | Crosses? | Cost |
|------|----------|------|
| `int`, `float`, `bool` | Yes | Negligible |
| `String` | Yes | Copy |
| `StringName` | Yes | Negligible **if cached**; constructing one per call allocates |
| `Vector2`, `Rect2`, `Color`, `Transform2D` | Yes | Negligible (value types) |
| `Godot.Collections.Array` / `Dictionary` | Yes, **by reference** | Container free; per-element access marshals |
| `Resource` subclass | Yes, by reference | Negligible - the preferred way to move structured data |
| `Node` / `GodotObject` | Yes, by reference | Negligible, but see lifetime rules below |
| `List<T>`, `Dictionary<K,V>`, `T[]` (BCL) | **No** | Requires a converting copy: allocation + per-element conversion |
| `struct` (custom C#) | No | Must be decomposed into primitives or a `Resource` |
| `Callable` | Yes | Use for callbacks instead of a string method name |

Rule of thumb: **primitives and `Resource`s for data, `Callable` for callbacks, signals for events.**
Everything else is either free-by-reference or a copy you must not make per frame.

### Lifetime rule for node references across the boundary

A `Node` handed to the other language can be freed while the other side still holds it. The holder
validates before use:

```csharp
if (!GodotObject.IsInstanceValid(_target)) { _target = null; return; }
```

```gdscript
if not is_instance_valid(target):
    target = null
    return
```

This is why bus payloads carry **ids**, not nodes (see the signal-bus contract).

---

## 3. The correct C# surface

```csharp
using Godot;

public partial class CombatFacade : Node
{
    // Cached once - constructing StringName per call is a BLOCKING finding (I4).
    private static readonly StringName GroupEnemies = new("enemies");

    [Export] public CharacterStats Stats { get; set; }

    [Signal] public delegate void DamageResolvedEventHandler(int targetId, int applied, bool isCritical);

    // Typed method: GDScript calls facade.resolve_damage(...) with no string call.
    public int ResolveDamage(int targetId, int rawAmount, float armor)
    {
        var applied = DamageRules.Resolve(rawAmount, armor);   // engine-free logic, unit tested
        EmitSignal(SignalName.DamageResolved, targetId, applied, false);
        return applied;
    }
}
```

Notes that matter:

- The **rules** live in `DamageRules`, a plain class with no `Node`: that is what makes them testable
  without the engine, which was the reason to choose C# in the first place.
- Method names are exposed to GDScript in `snake_case` by the binding layer (`ResolveDamage` ->
  `resolve_damage`) - **VERIFY** the exact convention for the installed version before relying on it in
  generated code.
- `[Signal]` names become `SignalName.X` constants; emitting through a string literal defeats the
  build-time check (I2).

---

## 4. The correct GDScript surface

```gdscript
extends Node

## Injected, never looked up (see the decoupled-architecture skill).
@export var combat_facade: Node          # cannot be typed as the C# class

func _ready() -> void:
    combat_facade.damage_resolved.connect(_on_damage_resolved)

func _on_damage_resolved(target_id: int, applied: int, is_critical: bool) -> void:
    hud.show_damage(target_id, applied, is_critical)

func attack(target_id: int) -> void:
    # Typed method call - no Call("...")
    var applied: int = combat_facade.resolve_damage(target_id, 7, 0.25)
```

---

## 5. Where the cost actually lands

Ordered by real-world impact in a 2D game:

1. **Per-frame crossings.** 40 enemies each calling one C# method per physics tick is 2400
   marshalled calls per second. Cross once per event, not per frame per entity.
2. **Container conversions.** `new Godot.Collections.Array(list)` allocates and converts every element;
   inside a hot path this is the classic "why did we drop to 45 FPS" cause.
3. **`StringName` construction.** Cheap-looking, allocates; caching is free.
4. **`Variant` unboxing** (`.AsInt32()`, `.As<T>()`) in a loop.
5. **String-based calls.** Slower than typed calls *and* unchecked - the worst trade in the list.

What is *not* worth optimizing: a handful of setup-time crossings, or a signal emitted on a discrete
gameplay event. Correctness and clarity win there.

---

## 6. C# allocation sources to avoid in hot paths

The GC pause is what the player feels. In `_Process` / `_PhysicsProcess` avoid:

| Source | Replacement |
|--------|-------------|
| `new` on any reference type | Pool it, or make it a `struct` used by value |
| LINQ (`Where`, `Select`, `OrderBy`) | An explicit `for` loop over a cached list |
| Closures / lambdas capturing locals | A method group or a pre-created `Callable` |
| `string` concatenation or interpolation | Build once outside the loop; log rate-limited |
| Boxing a value type into `object`/`Variant` | Keep the typed path |
| `foreach` over an interface-typed collection | Iterate the concrete type, or index a list |

(Allocation churn from node instantiation is the pooling skill's territory; these are the C#-specific
sources.)

---

## 7. Build, reload, and the editor

- A C# compile error means the editor keeps the **last successful** assembly: the scene may look fine
  while your change is not in it. Always confirm `dotnet build` is clean before concluding a change
  "did nothing".
- Editor hot reload of C# is limited - **VERIFY** the behavior for the installed 4.5 build. Because of
  this, `context/language-split-policy.md` assigns `@tool` scripts and editor plugins to GDScript.
- A renamed C# class breaks every scene that referenced it by type until the scenes are re-saved; the
  error appears at scene load, not at build.

---

## 8. Testability split (the reason the boundary exists)

| Layer | Language | Test |
|-------|----------|------|
| Rules, formulas, serialization | C#, no `Node` | Engine-free unit test (`dotnet test`) |
| Facade node | C# | Integration test in-engine, thin by construction |
| Scene glue, states, UI | GDScript | GUT test in-engine |

A C# class that needs a `Node` to be constructed has lost the benefit that justified using C#. That is a
finding, and the fix is to split the logic out of the node.

---

## 9. Checklist before handoff

- [ ] Subsystem language matches `context/language-split-policy.md`.
- [ ] No cross-language inheritance anywhere.
- [ ] C# surface: `partial` class, `[Export]` inputs, `[Signal]` outputs emitted via `SignalName`.
- [ ] No string-based calls outside a single documented bridge file.
- [ ] Zero conversions, `StringName` allocations, LINQ, or closures in hot paths.
- [ ] No `async void`; no `.Result` / `.Wait()`; post-await scene access uses `CallDeferred`.
- [ ] Node references held across the boundary are validity-checked before use.
- [ ] `interop_boundary_scanner.py` clean; `dotnet build` clean.
