// CombatFacade - the sanctioned bridge between engine-free C# logic and scenes.
//
// TEMPLATE: copy to scripts/csharp/Combat/CombatFacade.cs. Passes
// interop_boundary_scanner.py with zero findings.
//
// Shape (Pattern 1 in references/bridging_patterns.md):
//   DamageRules   pure C#, no Node, unit tested with dotnet test
//   CombatFacade  thin Node: [Export] inputs, typed methods, [Signal] outputs
//   GDScript      holds an injected reference, calls typed methods, connects signals
//
// Rules honored here:
//   - No rules inside the facade; it delegates to DamageRules.
//   - Signals emitted through SignalName (never a string literal).
//   - StringName cached in a static readonly field (never constructed per frame).
//   - No async void, no .Result; post-await scene access uses CallDeferred.
//   - Node references are validity-checked before use.

using Godot;

/// <summary>Pure logic: no Node, no engine types beyond primitives. Unit testable.</summary>
public static class DamageRules
{
    public const int MinimumDamage = 1;

    /// <summary>Resolve raw damage against armor. Deterministic and side-effect free.</summary>
    public static int Resolve(int rawAmount, float armor, bool isCritical)
    {
        if (rawAmount <= 0)
        {
            return 0;
        }

        float multiplier = isCritical ? 2.0f : 1.0f;
        float reduced = rawAmount * multiplier * (1.0f - Mathf.Clamp(armor, 0.0f, 0.9f));
        return Mathf.Max(MinimumDamage, Mathf.RoundToInt(reduced));
    }
}

/// <summary>Engine-facing facade. Thin by construction: no formulas live here.</summary>
public partial class CombatFacade : Node
{
    // Cached once. Constructing a StringName per call is a BLOCKING finding (I4).
    private static readonly StringName CriticalTag = new("critical");

    /// <summary>Emitted after damage is resolved. Consumers: HUD, audio, analytics.</summary>
    [Signal]
    public delegate void DamageResolvedEventHandler(int targetId, int applied, bool isCritical);

    /// <summary>Emitted when a resolution was rejected (invalid target, zero damage).</summary>
    [Signal]
    public delegate void DamageRejectedEventHandler(int targetId, StringName reason);

    /// <summary>Global critical-hit chance, tuned by designers in the inspector.</summary>
    [Export(PropertyHint.Range, "0.0,1.0,0.01")]
    public float CriticalChance { get; set; } = 0.1f;

    /// <summary>Deterministic RNG seed so combat can be replayed in tests.</summary>
    [Export]
    public ulong RngSeed { get; set; } = 12345;

    private readonly RandomNumberGenerator _rng = new();

    public override void _Ready()
    {
        _rng.Seed = RngSeed;
    }

    /// <summary>
    /// Resolve damage for one hit. Called from GDScript as
    /// facade.resolve_damage(target_id, raw_amount, armor) - a typed call, no Call("...").
    /// Returns the applied amount so the caller can react without listening.
    /// </summary>
    public int ResolveDamage(int targetId, int rawAmount, float armor)
    {
        if (rawAmount <= 0)
        {
            EmitSignal(SignalName.DamageRejected, targetId, CriticalTag);
            return 0;
        }

        bool isCritical = _rng.Randf() < CriticalChance;
        int applied = DamageRules.Resolve(rawAmount, armor, isCritical);
        if (applied <= 0)
        {
            EmitSignal(SignalName.DamageRejected, targetId, CriticalTag);
            return 0;
        }

        EmitSignal(SignalName.DamageResolved, targetId, applied, isCritical);
        return applied;
    }

    private System.Threading.CancellationTokenSource _prewarmCts;

    /// <summary>
    /// Example of correct async work: compute off the main thread, then marshal back.
    /// Returns Task (never async void), never blocks on .Result, and is cancellable
    /// so it cannot outlive the node (see the threading skill's teardown rule).
    /// </summary>
    public async System.Threading.Tasks.Task PrewarmAsync(int iterations)
    {
        _prewarmCts?.Cancel();
        _prewarmCts = new System.Threading.CancellationTokenSource();
        System.Threading.CancellationToken token = _prewarmCts.Token;

        int checksum = await System.Threading.Tasks.Task.Run(
            () =>
            {
                int acc = 0;
                for (int i = 0; i < iterations; i++)
                {
                    if (token.IsCancellationRequested)
                    {
                        return acc;
                    }

                    acc += DamageRules.Resolve(i % 17, 0.25f, false);
                }
                return acc;
            },
            token);

        if (token.IsCancellationRequested)
        {
            return;
        }

        // Back on the main thread before touching anything in the tree.
        CallDeferred(MethodName.OnPrewarmFinished, checksum);
    }

    public override void _ExitTree()
    {
        // Never let background work outlive the node it reports into.
        _prewarmCts?.Cancel();
        _prewarmCts?.Dispose();
        _prewarmCts = null;
    }

    private void OnPrewarmFinished(int checksum)
    {
        if (!IsInstanceValid(this))
        {
            return;
        }

        GD.Print($"CombatFacade prewarm checksum: {checksum}");
    }
}
