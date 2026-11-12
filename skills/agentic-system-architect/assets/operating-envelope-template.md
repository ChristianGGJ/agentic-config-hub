# Operating Envelope: __NAME__

> Template usage: replace every `<...>` with a concrete value and delete this note.
> This pack states the conditions `__NAME__` was designed for, how it notices it has left
> them, and what it does then. It is read-only ground truth for every agent of the ecosystem.

## Design conditions

The ecosystem is designed for the conditions below. Outside them its results are not warranted.

| Condition | Value it was designed for | Why it matters |
|---|---|---|
| <Workload and volume> | <e.g. one engineer, a few work items per day> | <what breaks at ten times this> |
| <Environment and tooling> | <e.g. Windows, Python 3.8+, no network> | <what the agents assume is present> |
| <Inputs and their quality> | <e.g. specs written from the owner's verbatim request> | <what a malformed input does> |
| <People and review capacity> | <e.g. one human owner holds every gate> | <what happens when the owner is absent> |

## Exit signals

An exit signal says the ecosystem has left its design conditions. Each signal names the
observation that detects it and the response; a signal with no observation is not a signal.

| Signal | Observation that detects it | Response |
|---|---|---|
| <e.g. work arrives at a volume above the design condition> | <e.g. open work items in the ledger exceed N> | <e.g. stop taking new items, report, hand to the owner> |
| <e.g. a required tool or input is missing> | <e.g. a check exits with a usage error, not a verdict> | <e.g. stop, report the missing piece> |
| <e.g. an agent repeats the same action without progress> | <e.g. a trace shows the same tool and input three times> | <e.g. fire no_progress, stop, report> |
| <e.g. the owner's request no longer matches the manifest> | <e.g. a new dated quote contradicts a design decision> | <e.g. return to the manifest, never patch in flight> |

## Minimal-risk condition

When any exit signal fires, the ecosystem enters its minimal-risk condition. The agent never
judges whether its own response is safe enough to continue; a row's "Response" may only add steps
before the stop. It does exactly three things, in this order:

1. **Stop.** No further write, no further delegation, no further irreversible action.
2. **Report.** State the signal that fired, the observation that detected it, the work done,
   the work remaining and the current state of every file touched.
3. **Hand to the owner.** The owner decides how to continue. Silence is not consent; the
   ecosystem does not resume on its own.

## Ties

This is the one place that binds the three control mechanisms together.

- **boundaries:** the pack `context/boundaries.md` lists what no agent may do. Leaving the design
  conditions never widens a boundary; an exit signal that can only be answered by crossing one is
  answered by the minimal-risk condition instead.
- **escalation_trigger:** every exit signal above is an `escalation_trigger`. When one fires, the
  agent stops and returns to its caller rather than guessing. The caller relays it to the owner whole.
- **human gate:** every irreversible action stays behind the owner's explicit order, per action,
  whatever the signals say. An exit signal never removes a gate; it can only add a stop in front of one.
- **Observation:** the observation named for each signal above is the evidence the owner reads at
  the gate. <Name here which captured trace, eval or owner smoke test detects leaving the envelope.>
