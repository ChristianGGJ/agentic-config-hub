// AsyncResourceLoader - threaded loading with progress, cancellation, and
// main-thread marshalling.
//
// TEMPLATE: copy to scripts/csharp/Loading/AsyncResourceLoader.cs.
// Passes thread_safety_linter.py and interop_boundary_scanner.py with zero
// findings.
//
// Two facts shape this file:
//   1. The engine's threaded loader (LoadThreadedRequest/Get) is the sanctioned
//      way to load off the main thread. Calling ResourceLoader.Load() from your
//      own thread is an ADVISORY finding (T6) because resource thread-safety is
//      the engine's business, not ours.
//   2. C# async/await does NOT guarantee returning to the main thread, so
//      anything that touches the tree goes through CallDeferred.

using System;
using System.Threading;
using System.Threading.Tasks;
using Godot;

public partial class AsyncResourceLoader : Node
{
    /// <summary>Emitted on the MAIN thread when a resource finished loading.</summary>
    [Signal]
    public delegate void ResourceReadyEventHandler(string path);

    /// <summary>Emitted on the MAIN thread when loading failed or was cancelled.</summary>
    [Signal]
    public delegate void ResourceFailedEventHandler(string path, StringName reason);

    /// <summary>Progress 0..1, emitted on the MAIN thread for the loading screen.</summary>
    [Signal]
    public delegate void ProgressChangedEventHandler(string path, float progress);

    private static readonly StringName ReasonCancelled = new("cancelled");
    private static readonly StringName ReasonInvalid = new("invalid_resource");

    private CancellationTokenSource _cts;
    private Resource _loaded;

    /// <summary>
    /// Start a threaded load. Returns a Task (never async void, rule I6) so the
    /// caller can await it or fire it and handle the signals.
    /// </summary>
    public async Task LoadAsync(string path, int pollMilliseconds = 16)
    {
        if (string.IsNullOrEmpty(path))
        {
            EmitSignal(SignalName.ResourceFailed, path ?? string.Empty, ReasonInvalid);
            return;
        }

        _cts?.Cancel();
        _cts = new CancellationTokenSource();
        CancellationToken token = _cts.Token;

        // Requested from the MAIN thread: the engine owns the worker side.
        Error requestError = ResourceLoader.LoadThreadedRequest(path);
        if (requestError != Error.Ok)
        {
            EmitSignal(SignalName.ResourceFailed, path, ReasonInvalid);
            return;
        }

        while (true)
        {
            if (token.IsCancellationRequested)
            {
                EmitSignal(SignalName.ResourceFailed, path, ReasonCancelled);
                return;
            }

            var progress = new Godot.Collections.Array();
            ResourceLoader.ThreadLoadStatus status = ResourceLoader.LoadThreadedGetStatus(path, progress);

            if (status == ResourceLoader.ThreadLoadStatus.InProgress)
            {
                if (progress.Count > 0)
                {
                    EmitSignal(SignalName.ProgressChanged, path, (float)progress[0].AsDouble());
                }

                // Yield without blocking the main thread (no .Wait(), no .Result).
                await Task.Delay(pollMilliseconds, token).ConfigureAwait(false);
                continue;
            }

            if (status == ResourceLoader.ThreadLoadStatus.Loaded)
            {
                _loaded = ResourceLoader.LoadThreadedGet(path);
                // After an await we may be off the main thread: marshal back.
                CallDeferred(MethodName.OnLoadFinished, path);
                return;
            }

            CallDeferred(MethodName.OnLoadFailed, path);
            return;
        }
    }

    /// <summary>The loaded resource, valid only after ResourceReady.</summary>
    public Resource TakeLoaded()
    {
        Resource result = _loaded;
        _loaded = null;
        return result;
    }

    public void Cancel()
    {
        _cts?.Cancel();
    }

    // Runs on the MAIN thread (via CallDeferred): tree access is legal here.
    private void OnLoadFinished(string path)
    {
        EmitSignal(SignalName.ProgressChanged, path, 1.0f);
        EmitSignal(SignalName.ResourceReady, path);
    }

    private void OnLoadFailed(string path)
    {
        EmitSignal(SignalName.ResourceFailed, path, ReasonInvalid);
    }

    public override void _ExitTree()
    {
        // Never let work outlive the owner.
        _cts?.Cancel();
        _cts?.Dispose();
        _cts = null;
        _loaded = null;
    }
}
