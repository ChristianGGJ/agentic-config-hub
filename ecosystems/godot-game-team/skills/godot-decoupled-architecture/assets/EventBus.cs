// EventBus - global signal bus (autoload), C# variant.
//
// TEMPLATE: copy to scripts/csharp/Systems/EventBus.cs and register as the
// autoload "EventBus". Use this variant ONLY if the bus lives on the C# side;
// pick one home for the bus and keep it there - two buses is the worst outcome.
//
// Same hard rules as the GDScript variant (see references/event_bus_design.md):
// zero state, zero logic, one-way, data payloads, past-tense names.
//
// GDScript listeners connect by name:
//     EventBus.entity_died.connect(_on_entity_died)
// C# emitters use the generated SignalName constants:
//     EmitSignal(SignalName.EntityDied, entityId, position, kind);
//
// EXPECTED LINTER RESULT: interop_boundary_scanner.py reports one I9 ADVISORY per
// signal ("declared but never emitted in this file"). That is correct and expected
// for a bus: this file exists to DECLARE events; the emitters live in the systems
// that own them. I9 is advisory, so it never blocks - and the day a signal here is
// emitted by nobody at all, that same advisory is the reminder to delete it.

using Godot;

public partial class EventBus : Node
{
    // --- Run lifecycle ------------------------------------------------------

    [Signal] public delegate void RunStartedEventHandler(int runId);
    [Signal] public delegate void RunEndedEventHandler(int runId, StringName outcome);

    // --- Player lifecycle ---------------------------------------------------

    [Signal] public delegate void PlayerSpawnedEventHandler(int playerId, Vector2 position);
    [Signal] public delegate void PlayerDiedEventHandler(int playerId, Vector2 position, StringName cause);

    // --- Combat -------------------------------------------------------------

    [Signal] public delegate void DamageDealtEventHandler(int targetId, int amount, int sourceId, bool isCritical);
    [Signal] public delegate void EntityDiedEventHandler(int entityId, Vector2 position, StringName kind);

    // --- Items and inventory ------------------------------------------------

    [Signal] public delegate void ItemPickedUpEventHandler(StringName itemId, int quantity);
    [Signal] public delegate void InventoryChangedEventHandler(int slotCount);

    // --- Progression --------------------------------------------------------

    [Signal] public delegate void CheckpointReachedEventHandler(StringName checkpointId);

    // --- Scene flow ---------------------------------------------------------

    [Signal] public delegate void SceneTransitionRequestedEventHandler(StringName targetScene, StringName reason);
    [Signal] public delegate void SceneTransitionFinishedEventHandler(StringName targetScene);

    // --- Persistence --------------------------------------------------------

    [Signal] public delegate void SaveRequestedEventHandler(int slot, StringName reason);
    [Signal] public delegate void SaveCompletedEventHandler(int slot, bool success, StringName error);

    // --- Settings -----------------------------------------------------------

    [Signal] public delegate void SettingsChangedEventHandler(StringName key);

    // --- Debug builds only --------------------------------------------------

    [Signal] public delegate void PerformanceBudgetBreachedEventHandler(StringName category, float ms);
}
