#!/usr/bin/env python3
"""Claude Code harness adapter: the seven primitives against real processes.

Implements IHarnessAdapter (harness_contract.py) for the Anthropic Claude Code CLI,
absorbing the worktree isolation and concurrent dispatch that lived in
team_dispatcher.py, and adding the primitive that never existed anywhere:
collect_contract_envelope. Workers have always written result.json; nothing has
ever read one.

Testability is a design constraint, not an afterthought. The agent executable is
injected (`agent_command`), so the adapter's real logic - git worktree creation,
catalog replication, process spawn, the synchronization barrier, result parsing -
runs against a substitute binary in tests. Substituting the *binary* rather than the
*adapter* is what makes the conformance suite meaningful here: the plumbing under
test is the plumbing that ships.

  VERIFIED against the real CLI on 2026-09-19 (Claude Code 2.1.x, Windows):
  worktree isolation, process spawn, prompt delivery on stdin, the synchronization
  barrier, envelope extraction from the `{"type":"result","result":"..."}` wrapper,
  contract-type normalization and envelope validation all work end to end against
  live agents. Three flag errors were found and fixed that way, none of which a
  stub could have caught: `-p/--print` is a boolean and the prompt belongs on
  stdin; `--max-turns` does not exist in this version; `--max-budget-usd` does.

  NOT YET DEMONSTRATED: a contract payload that satisfies its schema end to end.
  Running `workflows/team-development.md` against live agents reaches the H1
  producer and stops there because that workflow carries no project brief -
  `inputs` is empty, so there is nothing to decompose into components, and the
  agent correctly escalated rather than fabricating an inventory. That is a
  property of the workflow, not of this adapter: it needs a real engagement as
  input. `--adapter simulated` exercises the full cycle including staging and
  commit.

Python 3.8+ standard library only.
"""

import json
import os
import re
import shutil
import subprocess
import sys
import time
from typing import Any, Dict, List, Optional

import acceptance_checks
import harness_contract as hc

RE_JSON_BLOCK = re.compile(r"```json\s*(\{.*?\})\s*```", re.S)


class ClaudeCodeHarnessAdapter(hc.IHarnessAdapter):
    """Runs agents as isolated `claude -p` processes in ephemeral git worktrees."""

    name = "claude-code"

    def __init__(self, repo_root: str = ".",
                 agent_command: Optional[List[str]] = None,
                 worktrees_base: str = ".claude/worktrees",
                 allowed_tools: str = "Read,Edit,Write,Bash",
                 max_budget_usd: float = 1.0,
                 create_worktrees: bool = True,
                 event_sink=None):
        self.repo_root = os.path.abspath(repo_root)
        #: Injected so tests exercise this adapter's real logic against a stub
        #: executable. Production leaves it None and gets the `claude` CLI.
        self.agent_command = list(agent_command) if agent_command else ["claude"]
        self.worktrees_base = worktrees_base
        self.allowed_tools = allowed_tools
        self.max_budget_usd = max_budget_usd
        self.create_worktrees = create_worktrees
        self.event_sink = event_sink

        self.registered_agents: Dict[str, Dict[str, Any]] = {}
        self.workers: Dict[str, Dict[str, Any]] = {}
        self.dispatched: List[Dict[str, Any]] = []
        self.events: List[Dict[str, Any]] = []

    # -- helpers ------------------------------------------------------------

    def _worktree_path(self, task_id: str) -> str:
        return os.path.join(self.repo_root, self.worktrees_base, task_id)

    def _git(self, args: List[str], cwd: Optional[str] = None):
        return subprocess.run(["git"] + args, cwd=cwd or self.repo_root,
                              check=False, stdout=subprocess.PIPE,
                              stderr=subprocess.PIPE)

    def _head(self, cwd: Optional[str] = None) -> Optional[str]:
        """The commit checked out at `cwd` (the repository by default), or None."""
        out = self._git(["rev-parse", "HEAD"], cwd=cwd)
        if out.returncode != 0:
            return None
        return out.stdout.decode("ascii", "replace").strip() or None

    def _worktree_commit(self, wt_dir: str) -> Optional[str]:
        """The commit a worktree was checked out at, or None if it is not one.

        A worktree carries a `.git` FILE. Anything else at the path is not one,
        and asking git there would walk up into the main checkout and report
        the repository's own HEAD - which would read as "current" and hand the
        worker a directory inside the main working tree.
        """
        if not os.path.isfile(os.path.join(wt_dir, ".git")):
            return None
        return self._head(cwd=wt_dir)

    def _retire_stale_worktree(self, task_id: str, wt_dir: str) -> Optional[str]:
        """Move aside a worktree left by another commit, keeping its contents.

        `git worktree add` fails on a path that is already a worktree, and the
        failure was ignored, so a new run's worker ran in the previous
        engagement's checkout. Found on the Phase 4 live run: every worker sat on
        a commit from before three waves of fixes, and the integrate worktree
        still held the twelve files of the last integration, where a new record
        naming a path it failed to overwrite would have shipped stale content.

        A worktree at the current commit is kept: that is a remediation
        re-entering its own previous attempt, which the loop relies on. One at
        another commit is renamed rather than deleted, because its result.json
        and logs are the only record of what that run's agent said.
        """
        commit = self._worktree_commit(wt_dir)
        if commit is None or commit == self._head():
            return None
        aside = "%s.stale-%s" % (wt_dir, commit[:8])
        suffix = 1
        while os.path.exists(aside):
            suffix += 1
            aside = "%s.stale-%s-%d" % (wt_dir, commit[:8], suffix)
        os.rename(wt_dir, aside)
        self._git(["worktree", "prune"])
        self.stream_ipc_events("EVT_STALE_WORKTREE_RETIRED",
                               {"task_id": task_id, "from_commit": commit[:12],
                                "moved_to": aside})
        return aside


    def _resolve_agent_command(self) -> List[str]:
        """Resolve the agent executable, handling Windows batch shims.

        `claude` installed via npm is `claude.cmd`, and CreateProcess cannot run a
        .cmd directly: with shell=False Windows looks for a binary and raises
        ENOENT. The dispatcher this adapter replaced used shell=True for that
        reason; wrapping in `cmd.exe /c` is the same fix without the quoting
        hazards of a shell, and matches how the spec configures MCP servers.
        """
        command = list(self.agent_command)
        exe = command[0]
        if os.path.sep in exe or (os.path.altsep and os.path.altsep in exe):
            return command                      # already an explicit path
        resolved = shutil.which(exe)
        if resolved is None:
            return command                      # let the preflight report it
        if os.name == "nt" and resolved.lower().endswith((".cmd", ".bat")):
            return ["cmd.exe", "/c", resolved] + command[1:]
        return [resolved] + command[1:]

    def preflight(self) -> Dict[str, Any]:
        """Check what a dispatch needs before spawning anything.

        Spawning N doomed processes and reporting N failures wastes the operator's
        time and buries the one fact that matters. Checked up front instead.
        """
        exe = self.agent_command[0]
        resolved = (exe if (os.path.sep in exe or os.path.isfile(exe))
                    else shutil.which(exe))
        report = {
            "executable": exe,
            "resolved_path": resolved,
            "executable_found": bool(resolved),
            "repo_root": self.repo_root,
            "is_git_repo": os.path.isdir(os.path.join(self.repo_root, ".git"))
                           or os.path.isfile(os.path.join(self.repo_root, ".git")),
        }
        if not report["executable_found"]:
            report["hint"] = (
                "'%s' is not on PATH. The Claude Code CLI is a separate install "
                "from the desktop app; without it this adapter cannot spawn "
                "agents. Use --adapter simulated to exercise the orchestration "
                "without it." % exe)
        return report

    # -- PRIMITIVE 1 --------------------------------------------------------

    def register_agent(self, agent_name, system_prompt, tools, isolation_policy):
        """Record a role. Claude Code reads agents from .claude/agents/ on disk.

        Compilation into that directory is `agent_compiler.py`'s job, so this
        primitive records the binding rather than duplicating the compiler. It
        reports whether the manifest actually exists: a role Claude Code cannot
        find is a task that will fail with a generic assistant instead of the
        specialist, which is the catalog-amnesia failure under another name.
        """
        manifest = os.path.join(self.repo_root, ".claude", "agents",
                                "%s.md" % agent_name)
        record = {
            "agent_name": agent_name,
            "manifest_path": manifest,
            "manifest_exists": os.path.isfile(manifest),
            "tools": list(tools or ()),
            "isolation_policy": isolation_policy,
        }
        self.registered_agents[agent_name] = record
        if not record["manifest_exists"]:
            self.stream_ipc_events("EVT_AGENT_MISSING",
                                   {"agent_name": agent_name, "path": manifest})
        return record

    # -- PRIMITIVE 2 --------------------------------------------------------

    def spawn_isolated_worker(self, task_id, agent_name, isolation_mode):
        """Create the worktree and replicate the agent catalog into it.

        `-B` forces branch recreation so a retry or remediation cycle does not
        collide with the branch its previous attempt left behind. The catalog is
        copied rather than linked: creating a symlink fails on a standard Windows
        account with [WinError 1314] (verified), and a physical copy gives stronger
        isolation than a link to shared files anyway.
        """
        wt_dir = self._worktree_path(task_id)
        if self.create_worktrees:
            os.makedirs(os.path.dirname(wt_dir), exist_ok=True)
            self._retire_stale_worktree(task_id, wt_dir)
            added = self._git(["worktree", "add", "-B", "subagent/%s" % task_id,
                               wt_dir, "HEAD"])
            # A failed add used to be ignored, and the worker then ran in whatever
            # sat at that path. Reusing this commit's worktree is intended (a
            # remediation re-enters its own previous attempt); anything else is
            # a worker with no isolation guarantee, so it is refused.
            if added.returncode != 0 and self._worktree_commit(wt_dir) != self._head():
                raise hc.HarnessError(
                    "could not create the worktree for '%s' at %s: %s"
                    % (task_id, wt_dir,
                       added.stderr.decode("utf-8", "replace").strip()[:300]))
            target_claude = os.path.join(wt_dir, ".claude")
            os.makedirs(target_claude, exist_ok=True)
            for source in (os.path.join(self.repo_root, ".claude", "agents"),
                           os.path.join(self.repo_root, "agents")):
                if os.path.isdir(source):
                    shutil.copytree(source, os.path.join(target_claude, "agents"),
                                    dirs_exist_ok=True)
                    break
            skills = os.path.join(self.repo_root, "skills")
            if os.path.isdir(skills):
                shutil.copytree(skills, os.path.join(target_claude, "skills"),
                                dirs_exist_ok=True)
        else:
            os.makedirs(wt_dir, exist_ok=True)

        worker = {
            "task_id": task_id,
            "agent_name": agent_name,
            "isolation_mode": isolation_mode,
            "workspace": wt_dir,
            "result_path": os.path.join(wt_dir, "result.json"),
            "stderr_path": os.path.join(wt_dir, "agent.stderr.log"),
            "proc": None,
            "pid": None,
            "state": "PENDING",
        }
        self.workers[task_id] = worker
        return worker

    # -- PRIMITIVE 3 --------------------------------------------------------

    def dispatch_frontier(self, superstep, frontier_tasks):
        """Spawn every frontier task concurrently, one process per task."""
        gated = [t.get("id", "?") for t in frontier_tasks
                 if t.get("requires_approval") and not t.get("_approved")]
        if gated:
            raise hc.HarnessError(
                "refusing to dispatch steps awaiting human approval: %s"
                % ", ".join(gated))

        check = self.preflight()
        if not check["executable_found"]:
            raise hc.HarnessError(check["hint"])

        dispatched = []
        for task in frontier_tasks:
            tid = task["id"]
            agent = task.get("agent")
            if not agent:
                raise hc.HarnessError(
                    "step '%s' declares no `agent`. Refusing to guess: defaulting "
                    "an unassigned step to some specialist is how a workflow ends "
                    "up dispatching the architect's contracts to a designer. "
                    "Declare the owner in the workflow." % tid)
            mode = "branch" if task.get("type", "action") == "action" else "inherit"
            worker = self.workers.get(tid) or self.spawn_isolated_worker(
                tid, agent, mode)
            worker["step"] = task

            # Flags verified against `claude --help` (2.1.x), not assumed:
            #   -p/--print is a BOOLEAN. The prompt is a positional argument, and
            #     a long multi-line one is exactly what gets mangled on a Windows
            #     command line - the agent replied "I don't see a specific task in
            #     your message", which is what an empty prompt looks like from the
            #     inside. It goes on stdin instead, the documented pipe usage.
            #   --max-turns DOES NOT EXIST in this version; passing it was an
            #     invented flag that broke argument parsing.
            #   --max-budget-usd does exist, and gives every dispatched agent a
            #     real spend ceiling - the `budget` exit condition with teeth.
            cmd = self._resolve_agent_command() + [
                "--agent", agent,
                "-p",
                "--allowedTools", self.allowed_tools,
                "--output-format", "json",
                "--max-budget-usd", str(self.max_budget_usd),
            ]
            prompt = self._build_prompt(task)
            # stdout and stderr go to SEPARATE files. Merging them (as the previous
            # dispatcher did) means one diagnostic line makes result.json invalid
            # JSON - a corruption nothing noticed because nothing parsed the file.
            out_fh = open(worker["result_path"], "w", encoding="utf-8")
            err_fh = open(worker["stderr_path"], "w", encoding="utf-8")
            try:
                proc = subprocess.Popen(
                    cmd, cwd=worker["workspace"], stdin=subprocess.PIPE,
                    stdout=out_fh, stderr=err_fh, shell=False)
                # Hand over the prompt and close the pipe: the CLI reads until EOF,
                # so leaving stdin open would hang the barrier forever.
                try:
                    proc.stdin.write(prompt.encode("utf-8"))
                finally:
                    proc.stdin.close()
            except OSError as exc:
                out_fh.close()
                err_fh.close()
                worker["state"] = "FAILED"
                worker["error"] = str(exc)
                self.stream_ipc_events("EVT_SPAWN_FAILED",
                                       {"task_id": tid, "error": str(exc)})
                continue

            worker.update({"proc": proc, "pid": proc.pid, "state": "RUNNING",
                           "_out_fh": out_fh, "_err_fh": err_fh})
            self._assign_to_job_object(proc.pid)
            dispatched.append(tid)

        self.dispatched.append({"superstep": superstep, "task_ids": dispatched})
        self.stream_ipc_events("EVT_DISPATCHED",
                               {"superstep": superstep, "task_ids": dispatched})
        return dispatched

    def _build_prompt(self, task: Dict[str, Any]) -> str:
        """Instruct the worker, naming the contract it owes.

        The first version asked for "a Canonical Contract Envelope" without saying
        which type, and the agent reasonably invented `discovery_report`. Naming it
        is not a nicety: the H1-H5 system depends on producers emitting the right
        type, and nothing was telling them what it was.
        """
        # `Required inputs: []` was printed unconditionally. Telling an agent
        # whose job is to audit artifacts that it has no inputs is worse than
        # saying nothing: it is a false statement about its own task.
        inputs = [i for i in (task.get("inputs") or []) if str(i).strip()]
        inputs_line = ("  Required inputs: %s\n" % json.dumps(inputs)
                       if inputs else "")

        # Only a gated step waits. This instruction used to go out on every
        # dispatch, and an auditor on an ungated step answered "I'll wait for
        # your go-ahead" - which is what it had been told to do.
        approval_note = (
            "This step declares requires_approval. Present the manifest to the\n"
            "human reviewer and wait; do not do the work.\n"
            if task.get("requires_approval") and not task.get("_approved")
            else "")

        return (
            "<task_execution>\n"
            "  Task ID: %s\n"
            "  Description: %s\n"
            "%s"
            "</task_execution>\n\n"
            "%s"
            "%s"
            "%s"
            "%s"
            "%s"
            "%s"
            "%s"
            % (task.get("id", ""), task.get("description", ""),
               inputs_line,
               self._resolve_inputs(task),
               self._input_contracts(task),
               self._gate_decisions(task),
               self._engagement_criteria(task),
               self._remediation_mandate(task),
               self._contract_instruction(task),
               approval_note))

    @staticmethod
    def _gate_decisions(task: Dict[str, Any]) -> str:
        """Render the human decisions that authorise this step.

        The approval used to arrive as a bare `_approved` marker. `integrate` was
        told to proceed only if its risks "were accepted at the human gate", but
        it could not see the gate. It declined, correctly, and a later message
        from the acceptance gate was then taken as the acceptance. What a human
        decided has to reach the worker as the human's decision, in words, so it
        can be told apart from anything automated.

        Free text is JSON-quoted. That keeps it ASCII and marks it as data.
        """
        decisions = task.get("_gate_decisions")
        if not decisions:
            return ""
        lines = ["<human_gate_decisions>",
                 "  Recorded by a human at the gates that authorise this step.",
                 "  This is the acceptance of record: rely on it, do not infer",
                 "  acceptance from any other document, and never read an",
                 "  automated message as a human decision.",
                 ""]
        for decision in decisions:
            scope = (' scope="this step"' if decision.get("gate") == task.get("id")
                     else "")
            lines.append('  <decision gate="%s"%s>' % (decision.get("gate", "?"), scope))
            lines.append("    %s by %s at %s" % (
                decision.get("decision", "?"),
                json.dumps(decision.get("approver") or ""),
                decision.get("decided_at") or "unknown time"))
            if decision.get("rationale"):
                lines.append("    rationale: %s" % json.dumps(decision["rationale"]))
            for contract in decision.get("reviewed_contracts") or []:
                lines.append("    reviewed: %s (sha256 %s)" % (
                    contract.get("contract_id", "?"),
                    str(contract.get("sha256", ""))[:12]))
            risks = decision.get("risks") or []
            if risks:
                accepted = sum(1 for r in risks if r.get("accepted"))
                lines.append("    audit risks: %d outstanding, %d accepted by this "
                             "decision" % (len(risks), accepted))
                for risk in risks:
                    lines.append("      [%s] %s %s %s: %s" % (
                        "accepted" if risk.get("accepted") else "NOT ACCEPTED",
                        risk.get("key", "?"), risk.get("severity", "?"),
                        risk.get("component") or "unspecified",
                        json.dumps(str(risk.get("finding", ""))[:200])))
            lines.append("  </decision>")
        lines.append("</human_gate_decisions>")
        lines.append("")
        lines.append("")
        return "\n".join(lines)

    @staticmethod
    def _engagement_criteria(task: Dict[str, Any]) -> str:
        """Render the engagement criteria the integration record is judged by.

        The H7 note said the approved inventory's engagement criteria run on
        what ships, and named none of them. A criterion the worker cannot see
        is a bar it meets only by accident. Each one is shown as the JSON the
        gate runs, which also keeps it ASCII.
        """
        attached = task.get("_engagement_criteria") or {}
        criteria = attached.get("criteria") or []
        if not criteria:
            return ""
        lines = ['<engagement_criteria inventory="%s" sha256="%s">'
                 % (attached.get("inventory") or "?",
                    str(attached.get("sha256") or "")[:12]),
                 "  From the approved inventory. The engine runs each criterion,",
                 "  exactly as written, on the files you ship, with paths",
                 "  relative to target_path. A failed criterion rejects this",
                 "  record.",
                 ""]
        for criterion in criteria:
            lines.append("  %s" % json.dumps(criterion, sort_keys=True))
        lines.append("</engagement_criteria>")
        lines.append("")
        lines.append("")
        return "\n".join(lines)

    def _input_contracts(self, task: Dict[str, Any]) -> str:
        """Inline the upstream contracts the engine attached to this step.

        A consumer step's real input is another step's contract, which lives in
        the ledger and not on disk. Without this the auditor received its own
        description and nothing else, went looking in the working tree, found
        the repository's own agents and escalated rather than audit artifacts
        that were not the ones under review.
        """
        contracts = task.get("_input_contracts")
        if not contracts:
            return ""
        blocks = ["<input_contracts>",
                  "  These are the artifacts this step consumes, taken from the",
                  "  run ledger. They are the ONLY artifacts in scope. Do not",
                  "  audit, integrate or report on anything else in the working",
                  "  tree, and do not go looking for more.",
                  ""]
        for contract in contracts:
            blocks.append('  <contract type="%s" producer="%s">'
                          % (contract.get("contract_type", "?"),
                             contract.get("producer_task", "?")))
            blocks.append(json.dumps(contract.get("payload", {}), indent=2))
            blocks.append("  </contract>")
        blocks.append("</input_contracts>")
        blocks.append("")
        blocks.append("")
        return "\n".join(blocks)

    def _remediation_mandate(self, task: Dict[str, Any]) -> str:
        """Render the defects a previous attempt must fix, if this is a retry.

        A remediation re-enters the same worktree as the attempt that failed, so
        the worker is looking at its own work. What it does not have without this
        block is the verdict: which criterion it missed and by how much. Telling
        it only to "try again" is how a producer re-emits the same artifact and
        trips the oscillation guard for a reason that was the orchestrator's
        fault, not its own.
        """
        report = task.get("_remediation")
        if not report:
            return ""
        defects = report.get("defects", []) or []
        lines = [
            "<remediation_mandate>",
            "  A previous attempt at this task was rejected by the acceptance",
            "  gate. Patch only what the defects below name; change nothing else.",
            "  Attempt: %s of %s" % (
                report.get("metadata", {}).get("attempt_number", "?"),
                report.get("metadata", {}).get("max_attempts", "?")),
            "  Verdict: %s (score %s, threshold %s)" % (
                report.get("verdict", "FAIL"), report.get("score", "?"),
                report.get("evaluation", {}).get("score_threshold", "?")),
        ]
        for defect in defects:
            lines.append("  - [%s/%s]%s %s" % (
                defect.get("severity", "MAJOR"),
                defect.get("defect_id", "?"),
                (" (%s)" % defect["component"]) if defect.get("component") else "",
                defect.get("finding", "")))
        previous = report.get("previous_contracts") or []
        if previous:
            # Without this the worker had only the defects. Told to change
            # nothing else, a live architect had nothing to keep, and it
            # regenerated the whole inventory.
            lines.append("")
            lines.append("  Your previous contract is below. Patch it: change only")
            lines.append("  what the defects name, keep everything else exactly as")
            lines.append("  it is, and return the whole corrected contract.")
            for contract in previous:
                lines.append('  <previous_contract type="%s" id="%s">'
                             % (contract.get("contract_type", "?"),
                                contract.get("contract_id", "?")))
                lines.append(json.dumps(contract.get("payload", {}), indent=2,
                                        sort_keys=True))
                lines.append("  </previous_contract>")
        lines.append("")
        lines.append("  These defect ids are the closed set for this cycle.")
        lines.append("  Address each one and report what you did per id, so the")
        lines.append("  next review can check THESE were closed instead of")
        lines.append("  starting a fresh review and finding different things.")
        lines.append("  Do not claim a fix you did not make: the last time a")
        lines.append("  remediation summary asserted a tool did not exist, the")
        lines.append("  auditor found it in the same package and raised it as a")
        lines.append("  new critical defect.")
        lines.append("  Return the corrected contract in the same envelope type.")
        lines.append("</remediation_mandate>")
        lines.append("")
        lines.append("")
        return "\n".join(lines)

    def _resolve_inputs(self, task: Dict[str, Any]) -> str:
        """Inline the content of any input that names a file in the repository.

        `inputs` was printed as a bare list and never resolved, which made it
        decorative in the same way `outputs` was: the step said it required a brief
        and the worker never received one. An architect asked to decompose work
        with no brief in front of it correctly escalates rather than inventing
        components - which is exactly what happened on the first real run.
        """
        blocks = []
        for item in task.get("inputs", []) or []:
            candidate = os.path.join(self.repo_root, str(item))
            if not os.path.isfile(candidate):
                continue
            try:
                with open(candidate, encoding="utf-8", errors="replace") as fh:
                    content = fh.read()
            except OSError:
                continue
            blocks.append("<input path=\"%s\">\n%s\n</input>\n\n" % (item, content))
        return "".join(blocks)

    @staticmethod
    def required_contract_type(task: Dict[str, Any]) -> Optional[str]:
        """The typed contract this step owes, or None if it declares no output.

        `outputs` is what says a step produces a contract. A read-only discovery
        step declares none and owes none; demanding an H2 from it is a design
        error, not a worker failure.
        """
        outputs = task.get("outputs") or []
        if not outputs:
            return None
        return str(outputs[0]).split("_")[0] or None

    @staticmethod
    def normalize_contract_type(reported: str, expected: Optional[str]) -> str:
        """Reduce a reported contract type to its canonical short form.

        A step declaring `outputs: ["H1_Component_Inventory"]` owes an "H1". A
        producer that answers "H1_Component_Inventory" has identified the right
        contract, and rejecting it over a naming detail would discard correct work.
        Deterministic code reconciles that rather than requiring the model to read
        past an ambiguity.
        """
        reported = (reported or "").strip()
        if not reported:
            return expected or ""
        if expected and reported.split("_")[0] == expected:
            return expected
        return reported

    @classmethod
    def _contract_instruction(cls, task: Dict[str, Any]) -> str:
        contract = cls.required_contract_type(task)
        if contract is None:
            return ("This step declares no contractual output. Report what you did\n"
                    "in plain prose; no JSON envelope is required.\n")
        return ("Return your result as a Canonical Contract Envelope: a JSON object\n"
                "with exactly these fields:\n"
                "  contract_type: \"%s\"   (this exact value, do not expand it)\n"
                "  task_id:       \"%s\"\n"
                "  payload:       an object with these required fields: %s\n"
                "%s"
                "A brief sentence before the JSON is fine.\n"
                % (contract, task.get("id", ""),
                   ", ".join(cls.required_payload_fields(contract)) or "(unspecified)",
                   cls._schema_notes(contract)))

    @staticmethod
    def required_payload_fields(contract: str) -> List[str]:
        """The fields this contract's validator demands.

        The schema lives in the repository; the producer was being asked to guess
        it. That is how an H1 came back with `team_budget` where the validator
        requires `budget_total` - a correct inventory rejected over a field name
        nobody had told the agent.
        """
        try:
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            import workflow_runner
            return list(workflow_runner.CONTRACT_SCHEMAS.get(
                contract, {}).get("required", []))
        except Exception:
            return []

    @staticmethod
    def _schema_notes(contract: str) -> str:
        """Validation rules beyond field presence, stated up front."""
        # Criteria used to be asked for as "something a machine can run", and
        # the inventory that came back held four shell one-liners and ten
        # descriptions of checks. Nothing ran any of them; the components closed
        # green while failing ten of fourteen. The vocabulary below is generated
        # from the checks the gate implements, so the two cannot drift apart.
        vocabulary = "".join("    %s\n" % line
                             for line in acceptance_checks.describe_vocabulary())
        notes = {
            "H1": "  `components` is a non-empty list. Each entry carries `id`,\n"
                  "  `type`, `purpose`, `assigned_role` (which agent produces it)\n"
                  "  and `acceptance_criteria`: a list of typed checks. Prose is\n"
                  "  rejected. The gate runs every check exactly as written, so\n"
                  "  what the human approves is what gets checked. A check is an\n"
                  "  object {\"id\", \"check\", \"target\", ...parameters}; ids are\n"
                  "  unique, because a rejection names a criterion by its id.\n"
                  "  `target` is a path inside the ecosystem. A component's check\n"
                  "  must target a file a contract lays out:\n"
                  "  agents/<agent_name>.md holds the spec and\n"
                  "  agents/tools/<agent_name>.tools.json the tool schema. Checks\n"
                  "  (? marks an optional parameter):\n" + vocabulary +
                  "  Whole-tree checks such as paths_within belong in\n"
                  "  `engagement_acceptance_criteria`, which the gate runs on what\n"
                  "  the integration ships. Example:\n"
                  '    {"id": "AC1.1", "check": "loop_auditor_min_score",\n'
                  '     "target": "agents/cs-example.md", "min_score": 90}\n'
                  "  Before you submit, confirm that a correct artifact would pass\n"
                  "  each check. A check that correct work cannot meet is a defect\n"
                  "  in the inventory, and a human will be asked to approve it.\n"
                  "  Each component also carries `type` and `agent_name`. `agent`\n"
                  "  is the only type this workflow builds, and its spec arrives\n"
                  "  as an H2. `assigned_role` must be the owner of the step that\n"
                  "  returns that contract, or the inventory is rejected: a role\n"
                  "  the workflow never routes the work to cannot do it.\n"
                  "  `budget_total` with `budget_unit: \"dispatches\"` is the\n"
                  "  ENGAGEMENT budget: how many agent runs the team may spend\n"
                  "  building this, counted across every run, remediation\n"
                  "  included. Exhausting it stops the team. An agent's own runtime\n"
                  "  budget (tool calls per pull request, say) is not this one; it\n"
                  "  belongs in that agent's spec.\n",
            # The producer used to be told one of the fifteen criteria it would
            # be judged on: the six exit conditions, and nothing else. A sound
            # 8,646-character spec came back scoring 80 for omitting words
            # nobody had said mattered. What follows states the CONTROLS the
            # rubric looks for, deliberately not the regexes that look for them
            # - handing over the patterns would teach the producer to write the
            # magic words, and the score would stop measuring anything.
            "H2": "  One envelope per task, whatever the inventory assigned you.\n"
                  "  If you own several components, put each one in a `components`\n"
                  "  list, every entry carrying its own agent_name, spec_markdown,\n"
                  "  tool_schema and exit_conditions. Do not return several\n"
                  "  envelopes, and do not concatenate two agents into one\n"
                  "  spec_markdown: each component is audited on its own and must\n"
                  "  reach the bar by itself.\n"
                  "  `exit_conditions` must define all six canonical types, none empty:\n"
                  "  max_iterations, no_progress, oscillation, budget,\n"
                  "  success_predicate, escalation_trigger.\n"
                  "  `spec_markdown` is scored by the repository's loop-safety\n"
                  "  rubric and must reach 90 out of 100. State each of these\n"
                  "  controls in prose, in the agent's own terms - a list of bare\n"
                  "  keywords earns nothing, and neither does text in a comment:\n"
                  "    - the four loop brakes above, each with a real threshold;\n"
                  "    - an approval gate before work the human must sanction, and\n"
                  "      confirmation before any action that cannot be undone;\n"
                  "    - an escalation path that names who is escalated to;\n"
                  "    - the phases it runs: read-only discovery, an explicit\n"
                  "      manifest of intended changes, a human gate, and a closing\n"
                  "      self-review;\n"
                  "    - its boundaries: allowed paths, forbidden paths, and the\n"
                  "      tools it may use;\n"
                  "    - the structured handoff it produces when it finishes.\n"
                  "  If the agent cannot change anything, declare its tools and say\n"
                  "  plainly that it performs no writes; the irreversible-action and\n"
                  "  manifest controls are then waived rather than expected. Never\n"
                  "  claim a control the agent does not actually have - a spec that\n"
                  "  describes guards it lacks is worse than one that scores low.\n"
                  "  On top of that floor, your acceptance criteria are the approved\n"
                  "  inventory's (the attached H1). Each one runs as written against\n"
                  "  the files your contract becomes: agents/<agent_name>.md holds\n"
                  "  spec_markdown and agents/tools/<agent_name>.tools.json holds\n"
                  "  tool_schema. You are shown them because the approved inventory\n"
                  "  is the contract, not a hint. Meeting a criterion's letter while\n"
                  "  defeating its rationale is a defect the audit reports. If you\n"
                  "  judge a criterion wrong, say so in `criteria_objections` rather\n"
                  "  than working around it.\n",
            # Shape, not just threshold. Four contracts have now been rejected
            # for structure while their content was correct: an H1 using
            # `team_budget` for `budget_total`, an H2 returned as an array of
            # envelopes, an H4 with an explanatory object in `score`, and this
            # field three separate times. Telling a producer the acceptance bar
            # without telling it the shape is most of the way to guaranteeing a
            # rejection of sound work.
            "H3": "  `baseline_scores` maps each component name to its metrics:\n"
                  '    {"cs-example": {"relevance": 0.91, "faithfulness": 0.95}}\n'
                  "  relevance and faithfulness are required for every component\n"
                  "  and must be at or above 0.85. Put any other metric, average,\n"
                  "  caveat or regression note in a sibling field of the payload,\n"
                  "  not inside `baseline_scores` and not wrapped around it.\n"
                  "  `exit_conditions` maps each component name to the six\n"
                  "  canonical conditions, copied VERBATIM from the H2 agent\n"
                  "  specification you were given. You are writing the prompt that\n"
                  "  deploys an agent someone else specified; where the two\n"
                  "  disagree, the specification is not true of the thing that\n"
                  "  ships. Restating them in your own words is how a spec saying\n"
                  "  '8 tool calls, 5 minutes' shipped as a prompt saying '5 tool\n"
                  "  calls, 90s'. If a condition is genuinely wrong, say so in\n"
                  "  `spec_objections` rather than silently changing it.\n",
            "H5": "  `deviations` must be an empty list to certify closure.\n",
            # This step had no output contract at all, so "the process exited"
            # and "the integration happened" were the same signal - in the one
            # step that cannot be undone. On its first live run the architect
            # assembled the files, audited them itself, found a blocking
            # condition and correctly did not commit; the ledger recorded
            # SUCCEEDED.
            "H7": "  `files_written` lists every path you created or changed.\n"
                  "  How a destination is integrated depends on whether the\n"
                  "  repository commits it at all. Run `git check-ignore` on\n"
                  "  `target_path` and follow the answer:\n"
                  "    - not ignored: integration means committing. Set\n"
                  "      `integrated: true` and put the sha in `commit_sha`.\n"
                  "    - ignored (a private ecosystem, e.g. under\n"
                  "      ecosystems/_local/): the tree is where it lives and there\n"
                  "      is nothing to commit. Set `integrated: true` with an\n"
                  "      empty `commit_sha`. Do NOT override the ignore rule; the\n"
                  "      engine copies your files out of this worktree once the\n"
                  "      record is accepted.\n"
                  "  If you decide not to commit, that is a legitimate outcome and\n"
                  "  the record must say so: `integrated: false` with every\n"
                  "  blocking condition in `blocked_by`. What is not acceptable is\n"
                  "  reporting completion without saying which of the two happened.\n"
                  "  When a human decision is attached to this step, it names each\n"
                  "  audit risk it accepted; that record is the acceptance of\n"
                  "  record. If you still decline, the run stops and a human\n"
                  "  decides. A refusal is recorded as a decision and is never\n"
                  "  sent back to you as a defect to fix.\n"
                  "  Ship audited artifacts verbatim. Every file at\n"
                  "  agents/<agent_name>.md or agents/tools/<agent_name>.tools.json\n"
                  "  must carry the committed H2's content: the engine compares\n"
                  "  them before it accepts this record, and a changed copy ships\n"
                  "  something no auditor has seen. Nothing may be written outside\n"
                  "  `target_path`, and the approved inventory's engagement\n"
                  "  criteria are run on exactly what you ship.\n"
                  "  Ship a MANIFEST.md, but do not write the inventory or the\n"
                  "  iteration ledger tables in it. The engine renders both from\n"
                  "  the run ledger between its BEGIN/END GENERATED markers, and\n"
                  "  anything you write between those markers is replaced.\n"
                  "  `verification` holds the checks you ran and their results -\n"
                  "  the ones you ran yourself, not the ones an upstream contract\n"
                  "  claims to have run.\n",
            # The engine runs the deterministic checks before a contract is
            # promoted, and an auditor that recomputes them is paid to duplicate
            # arithmetic. Its value is the judgement no regex makes: on the first
            # live run it found a prompt-injection path through diff content,
            # markdown injection into a human-posted comment, and unbounded
            # string fields in three tool schemas. So ask for that - and say
            # exactly what the engine ran. This note used to claim "the
            # deterministic scores" were computed when only the rubric floor
            # was, and the approved criteria fell into the gap between the two:
            # the engine did not run them, and the auditor was told it had.
            "H4": "  The engine has already run, deterministically: the loop-safety\n"
                  "  floor (>= 90) on every agent spec, and every acceptance\n"
                  "  criterion the approved inventory (the attached H1) declares\n"
                  "  for these files. Do not re-derive those. Spend this audit on\n"
                  "  what they cannot see: untrusted input reaching a reasoning step,\n"
                  "  output rendered somewhere a human will act on, authority a\n"
                  "  component holds but does not need, and any control that is\n"
                  "  stated but would not actually hold.\n"
                  "  `verdict` is one of three values, and the distinction is the\n"
                  "  point. FAIL means you judge this unfit to integrate at all.\n"
                  "  PASS_WITH_RISKS means the outstanding findings are real and\n"
                  "  named, but a human can reasonably accept them - use it\n"
                  "  freely; it is the expected answer for anything that handles\n"
                  "  untrusted input, because such a component always has an\n"
                  "  untrusted-input path and saying so is not the same as saying\n"
                  "  it is broken. PASS means you found nothing worth carrying.\n"
                  "  Reserve CRITICAL for a defect that must be fixed before this\n"
                  "  ships; it blocks. HIGH and MEDIUM are carried to the human\n"
                  "  gate as declared risks, so grade honestly rather than\n"
                  "  defensively - inflating a risk to CRITICAL does not make the\n"
                  "  review stronger, it stops the work and hides the real one.\n"
                  "  `score` must be a plain integer from 0 to 100, your own\n"
                  "  judgement of the package. Any breakdown, caveat or note goes\n"
                  "  in `score_breakdown`; an object in `score` cannot be read\n"
                  "  and is recorded as a rejection.\n"
                  "  Every finding is an object with exactly these fields:\n"
                  "    severity      CRITICAL | HIGH | MEDIUM | LOW\n"
                  "    component     the component name, e.g. cs-pr-reviewer\n"
                  "    contract_type H2 or H3, whichever artifact holds the defect\n"
                  "    description   what is wrong, in one or two sentences\n"
                  "  The engine routes a FAIL back to whoever produced that\n"
                  "  artifact, so a finding naming neither cannot be sent\n"
                  "  anywhere, and one with no description reaches the human gate\n"
                  "  as a severity with no reason attached.\n",
        }
        return notes.get(contract, "")

    @staticmethod
    def _assign_to_job_object(pid: Optional[int]) -> bool:
        """Bind a child to a Windows Job Object so it cannot outlive the parent."""
        if os.name != "nt" or not pid:
            return False
        try:
            sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
            import team_dispatcher
            return team_dispatcher.WindowsJobObjectGuard.assign_process(pid)
        except Exception:
            return False

    # -- PRIMITIVE 4 --------------------------------------------------------

    def await_synchronization_barrier(self, superstep, task_ids, timeout_seconds):
        """Block until every dispatched worker exits, or the deadline passes.

        Returning early with workers still running would let the orchestrator stage
        a partial superstep, so a timeout raises rather than reporting what it has.
        """
        for tid in task_ids:
            if tid not in self.workers:
                raise hc.HarnessError(
                    "barrier waited on task '%s', which was never dispatched" % tid)

        deadline = time.time() + float(timeout_seconds)
        results = {}
        for tid in task_ids:
            worker = self.workers[tid]
            proc = worker.get("proc")
            if proc is None:
                worker["state"] = worker.get("state", "FAILED")
                results[tid] = {"task_id": tid, "state": worker["state"],
                                "returncode": None}
                continue
            remaining = max(0.0, deadline - time.time())
            try:
                proc.wait(timeout=remaining)
            except subprocess.TimeoutExpired:
                self.enforce_circuit_breaker(tid, proc.pid, worker["workspace"])
                self._close_handles(worker)
                raise hc.HarnessTimeout(
                    "superstep %d barrier expired after %.0fs waiting on '%s'"
                    % (superstep, timeout_seconds, tid))
            self._close_handles(worker)
            worker["state"] = "SUCCEEDED" if proc.returncode == 0 else "FAILED"
            results[tid] = {"task_id": tid, "state": worker["state"],
                            "returncode": proc.returncode}

        self.stream_ipc_events("EVT_BARRIER_RELEASED",
                               {"superstep": superstep, "results": results})
        return results

    @staticmethod
    def _close_handles(worker: Dict[str, Any]) -> None:
        for key in ("_out_fh", "_err_fh"):
            handle = worker.pop(key, None)
            if handle is not None:
                try:
                    handle.close()
                except Exception:
                    pass

    # -- PRIMITIVE 5 --------------------------------------------------------

    def collect_contract_envelope(self, task_id):
        """Read and parse the worker's result. The primitive that never existed.

        Extraction is defensive by design: the exact shape of
        `claude -p --output-format json` is not verified here, and a harness that
        breaks entirely on an added wrapper key is a harness that breaks on the next
        CLI release. Tried in order, then a clear error naming what was found.
        """
        worker = self.workers.get(task_id)
        if worker is None:
            raise hc.ContractEnvelopeError("no worker for task '%s'" % task_id)
        if worker.get("state") == "FAILED":
            detail = worker.get("error") or ""
            stderr_tail = ""
            err_path = worker.get("stderr_path")
            if err_path and os.path.isfile(err_path):
                try:
                    with open(err_path, encoding="utf-8", errors="replace") as fh:
                        stderr_tail = fh.read().strip()[-400:]
                except OSError:
                    pass
            raise hc.ContractEnvelopeError(
                "task '%s' failed%s. %s%s"
                % (task_id,
                   (": " + detail) if detail else "",
                   ("Agent stderr: " + stderr_tail) if stderr_tail
                   else "The agent wrote nothing to stderr.",
                   (" Full log: %s" % err_path) if err_path else ""))

        path = worker["result_path"]
        if not os.path.isfile(path):
            raise hc.ContractEnvelopeError(
                "task '%s' produced no result file at %s" % (task_id, path))
        with open(path, encoding="utf-8", errors="replace") as fh:
            raw = fh.read().strip()
        if not raw:
            raise hc.ContractEnvelopeError(
                "task '%s' produced an empty result file" % task_id)

        # The CLI reports its own terminal condition in the result wrapper. An agent
        # that exhausted its budget after 21 turns produced no envelope for a
        # specific, actionable reason, and burying that under "no envelope found"
        # makes the operator dig for what the file already says.
        try:
            wrapper = json.loads(raw)
        except ValueError:
            wrapper = None
        if isinstance(wrapper, dict):
            subtype = str(wrapper.get("subtype", ""))
            if subtype.startswith("error"):
                raise hc.ContractEnvelopeError(
                    "task '%s' stopped on '%s' after %s turn(s); no contract was "
                    "produced.%s" % (
                        task_id, subtype, wrapper.get("num_turns", "?"),
                        " Raise --max-budget-usd for this step if the work "
                        "legitimately needs more." if "budget" in subtype else ""))

        envelope = self._extract_envelope(raw)
        if envelope is not None:
            envelope["contract_type"] = self.normalize_contract_type(
                envelope.get("contract_type", ""),
                self.required_contract_type(worker.get("step", {})))
            hc.normalize_envelope(envelope)
        if envelope is None:
            raise hc.ContractEnvelopeError(
                "task '%s' returned no Canonical Contract Envelope. First 200 "
                "characters of its output: %s" % (task_id, raw[:200]))
        return hc.validate_envelope(envelope)

    @staticmethod
    def _extract_envelope(raw: str) -> Optional[Dict[str, Any]]:
        def looks_like_envelope(obj):
            return (isinstance(obj, dict) and "contract_type" in obj
                    and "payload" in obj)

        # 1. The whole file is the envelope.
        try:
            parsed = json.loads(raw)
        except ValueError:
            parsed = None
        if looks_like_envelope(parsed):
            return parsed

        # 2. The CLI wrapped it in a field.
        if isinstance(parsed, dict):
            for key in ("result", "content", "output", "text", "message"):
                inner = parsed.get(key)
                if looks_like_envelope(inner):
                    return inner
                if isinstance(inner, str):
                    found = ClaudeCodeHarnessAdapter._extract_envelope(inner)
                    if found is not None:
                        return found

        # 3. A fenced json block inside prose.
        match = RE_JSON_BLOCK.search(raw)
        if match:
            try:
                candidate = json.loads(match.group(1))
            except ValueError:
                candidate = None
            if looks_like_envelope(candidate):
                return candidate
        return None

    # -- PRIMITIVE 6 --------------------------------------------------------

    def enforce_circuit_breaker(self, task_id, pid, cleanup_path):
        """Kill the process tree and release the worktree's locks."""
        killed = False
        worker = self.workers.get(task_id, {})
        proc = worker.get("proc")
        if proc is not None and proc.poll() is None:
            try:
                proc.kill()
                proc.wait(timeout=2.0)
                killed = True
            except Exception:
                pass
        self._close_handles(worker)
        if worker:
            worker["state"] = "KILLED"

        target = cleanup_path or worker.get("workspace")
        if target and os.path.isdir(target):
            # index.lock in a worktree lives beside the real gitdir, not in .git/.
            git_marker = os.path.join(target, ".git")
            lock_dir = target
            if os.path.isfile(git_marker):
                try:
                    with open(git_marker, encoding="utf-8") as fh:
                        content = fh.read().strip()
                    if content.startswith("gitdir:"):
                        lock_dir = content.split(":", 1)[1].strip()
                except Exception:
                    pass
            lock = os.path.join(lock_dir, "index.lock")
            if os.path.isfile(lock):
                try:
                    os.remove(lock)
                except OSError:
                    pass

        self.stream_ipc_events("EVT_PROCESS_KILLED",
                               {"task_id": task_id, "killed": killed})
        return True

    def shutdown(self) -> None:
        """Release every open handle and kill anything still running.

        dispatch_frontier opens a stdout and a stderr file per worker and the
        barrier closes them; a dispatch that is never awaited would otherwise leak
        both. An orchestration that aborts mid-superstep is exactly when that
        happens, so cleanup cannot depend on the happy path.
        """
        for task_id, worker in list(self.workers.items()):
            proc = worker.get("proc")
            if proc is not None and proc.poll() is None:
                try:
                    proc.kill()
                    proc.wait(timeout=2.0)
                except Exception:
                    pass
            self._close_handles(worker)

    def prune_worktree(self, task_id: str) -> bool:
        """Remove one ephemeral worktree. Not a primitive; housekeeping."""
        worker = self.workers.get(task_id, {})
        path = worker.get("workspace") or self._worktree_path(task_id)
        self._git(["worktree", "remove", "--force", path])
        self._git(["worktree", "prune"])
        return not os.path.isdir(path)

    # -- PRIMITIVE 7 --------------------------------------------------------

    def stream_ipc_events(self, event_type, payload):
        event = {"event": event_type, "data": payload}
        self.events.append(event)
        if self.event_sink is not None:
            try:
                self.event_sink.emit(event_type, payload)
            except Exception:
                pass

    # -- operator help ------------------------------------------------------

    @staticmethod
    def smoke_test_command(workflow: str = "workflows/team-development.md") -> str:
        """One cheap real run, to validate the unverified binary integration.

        Everything in this adapter is covered by tests against a stub executable.
        What those cannot prove is the output shape of the real CLI. Run this once
        and check that a Canonical Contract Envelope comes back.
        """
        return ("python scripts/workflow_runner.py --workflow %s "
                "--execute --adapter claude-code --max-dispatches 1 "
                "--db .workflow_smoke.db" % workflow)
