# Event Bus Design (Observer Pattern) in Godot 4

The global signal bus is the smallest possible implementation of the Observer pattern in Godot: one
autoload that declares signals, and nothing else. This reference covers what belongs on it, what does
not, how to name and shape events, the connection lifecycle, and how to debug a bus when reactions
stop happening.

---

## 1. The shape

```gdscript
# scripts/gd/systems/event_bus.gd  (autoload "EventBus", order 1)
extends Node

## Combat
signal damage_dealt(target_id: int, amount: int, source_id: int, is_critical: bool)
signal entity_died(entity_id: int, position: Vector2, kind: StringName)

## Player lifecycle
signal player_spawned(player_id: int, position: Vector2)
signal player_died(player_id: int, position: Vector2, cause: StringName)
```

That is the whole file: `extends Node`, signal declarations, comment headers. **No variables, no
functions, no `if`.** A bus with a method is a manager; a bus with a variable is global state; both
recreate the coupling the bus exists to remove.

---

## 2. Why the pattern pays for itself

A player dies. Without a bus, `HealthComponent` must know about the HUD, the audio system, the
achievement tracker, the analytics sink, and the run director - five dependencies inside a component
whose only job is arithmetic on hit points. Every new reaction edits that component.

With a bus, `HealthComponent` emits one event. The five listeners connect themselves. Adding a sixth
reaction touches exactly one new file - the one that reacts. The component never changes again.

The cost is real and worth naming: **the emitter no longer knows whether anything happened.** That is
why the bus is one-way and why anything needing a result uses a direct call instead.

---

## 3. Rules (the same ones the context pack encodes)

| Rule | Statement | Why |
|------|-----------|-----|
| B1 | The bus holds zero state | State on a global is read by everyone and owned by no one |
| B2 | The bus holds zero logic | Forwarding or transforming events hides the real emitter |
| B3 | Not for parent-child talk | A direct signal on the child is simpler and typed |
| B4 | Not a request channel | One-way by construction; a result means you need a reference |
| B5 | Payloads carry data, not live nodes | A node reference may be freed before the listener runs |
| B6 | Names are past-tense facts | `enemy_died`, never `kill_enemy`: an event reports, it does not command |
| B7 | One emitter + one already-connected listener is not a bus case | The bus adds indirection with no decoupling gain |

---

## 4. Naming and payload design

**Names**: `snake_case`, past tense, subject first: `item_picked_up`, `checkpoint_reached`,
`save_completed`. The subject-first order makes the catalog sortable and reveals duplicates.

**Payloads**: at most 4 fields, ordered most-specific first.

| Prefer | Avoid | Reason |
|--------|-------|--------|
| `entity_id: int` | `entity: Node` | The node may be freed; the id stays valid |
| `position: Vector2` | `node.global_position` read by the listener | The value at emit time is the fact |
| `kind: StringName` | `kind: String` | Cheap comparison, no per-frame allocation |
| A data `Resource` for 5+ fields | 6 positional arguments | Positional drift breaks every listener |

**Breaking changes**: in GDScript a listener's argument count must match the signal. Adding a field to
a shipped event breaks every connection. So:

1. Adding a field is a **minor** bus-contract bump and the change manifest lists every listener.
2. Reordering fields is forbidden - it fails silently with swapped values of the same type.
3. Retiring an event keeps its name reserved: it is marked `DEPRECATED` with a date, never reused.

---

## 5. Connection lifecycle

```gdscript
func _ready() -> void:
    EventBus.entity_died.connect(_on_entity_died)

func _exit_tree() -> void:
    if EventBus.entity_died.is_connected(_on_entity_died):
        EventBus.entity_died.disconnect(_on_entity_died)
```

Facts and consequences:

- The engine drops connections whose target is freed, so an omitted disconnect is not a leak. The
  explicit disconnect exists to prevent **re-entry during teardown** (a listener reacting while its
  own scene is being dismantled) and to keep intent visible.
- Connect in `_ready()`, never in `_process`.
- Signals are synchronous: the emitter blocks until every listener returns, in connection order. A
  slow listener is a frame-budget problem for the emitter.
- **Listener order is not a contract.** If a reaction must happen before another, the two are not
  independent, and the bus is the wrong mechanism.
- `CONNECT_ONE_SHOT` for a reaction that must happen exactly once (a tutorial prompt);
  `CONNECT_DEFERRED` to move the reaction to idle time when the emit happens inside physics.
- A listener never emits the same event it handles. That is an infinite loop with extra steps.

---

## 6. C# side

```csharp
// Emitting from C# to a GDScript bus autoload
var bus = GetNode("/root/EventBus");          // acceptable ONLY inside the bridge facade
bus.EmitSignal("entity_died", entityId, position, kind);
```

Two facts make this the exception rather than the rule:

1. String-based `EmitSignal` on a cross-language autoload has no compile-time checking - it is the one
   place the interop skill tolerates a string call, and it is confined to a single bridge file.
2. If the bus itself is C# (`assets/EventBus.cs`), C# emitters get typed signals and GDScript
   listeners connect by name. Pick one home for the bus and keep it there; two buses is the worst
   outcome.

---

## 7. Debugging a bus ("the reaction never happened")

Work down this list in order; each step eliminates a class of cause:

1. **Was the event emitted?** Temporarily log at the emit site (not in the bus - B2).
2. **Was the listener connected?** `EventBus.entity_died.get_connections()` in a debug command shows
   every current connection.
3. **Was the listener alive?** A freed listener silently disappears from the connection list.
4. **Was the payload what you expected?** Argument-count mismatches raise an error; type mismatches of
   the same arity do not.
5. **Was the listener's scene in the tree?** `_ready()` never ran for a node that was instantiated but
   not added, so it never connected.
6. **Is the emit inside physics with a listener that mutates the tree?** The listener needs
   `call_deferred` (see `context/godot-engine-facts.md`).

A recurring "the reaction never happened" for the same event is a signal that the interaction has an
ordering requirement - and therefore does not belong on the bus.

---

## 8. Bus smells and their fixes

| Smell | What it really is | Fix |
|-------|-------------------|-----|
| `EventBus.player` or `EventBus.current_run` | Global state | Move to the owning system; pass ids in payloads |
| `EventBus.request_save()` | A service on the bus | That is `SaveService`; the bus only carries `save_requested` |
| An event emitted from exactly one place and handled in exactly one place, both in the same scene | Indirection with no gain | Direct signal (B7) |
| A listener that emits a second event to "continue the chain" | A workflow hidden in the bus | Make the sequence explicit in the owning system or a workflow |
| 30+ events with overlapping names (`enemy_died`, `mob_died`, `unit_killed`) | A missing glossary | One term, one event; retire the aliases |
| An event whose payload is a `Dictionary` with undocumented keys | An undeclared contract | Document the shape in the bus contract, or use a typed `Resource` |

---

## 9. Checklist before handoff

- [ ] The bus file contains only `extends Node` and signal declarations.
- [ ] Every new event is in `context/signal-bus-contract.md` with name, payload, emitter, listeners.
- [ ] Names are past tense; payloads are <= 4 data fields; no live node references.
- [ ] Listeners connect in `_ready()` and disconnect in `_exit_tree()` when they can outlive the emitter.
- [ ] No listener emits the event it handles; no reaction depends on listener order.
- [ ] The emitter file mentions no listener type anywhere.
