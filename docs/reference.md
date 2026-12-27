# Studio 5000 MCP reference

The [skill](../skills/studio5000-echo-engineering/SKILL.md) describes when to use each workflow. These notes cover the local `studio5000` stdio interface, how to read its results and how to review existing PackML code without running it.

## Tool map

All paths below are absolute Windows paths. Arguments in brackets are optional.

| Tool | Arguments | What to check |
| --- | --- | --- |
| `environment_report` | none | `studio5000_v35_xsd.available`, `full_build.local_files_available`, `full_build.missing` |
| `inspect_l5x` | `path` | Revision, target, CPU, tasks, scheduled programs, safety evidence, SHA-256 and summary of up to 500 routines |
| `validate_l5x` | `path` | XML, `xsd`, `structural_issues`, `logic_hygiene_issues` and `safety_project` |
| `list_routines` | `path`, [`program_name`, `start_item`, `item_limit`] | `routines.items`, counts and `routines.truncated` |
| `search_l5x` | `path`, `query`, [`max_results`] | Case-insensitive matches, up to 200. Text may be shortened and some elements excluded. |
| `read_routine` | `path`, `program_name`, `routine_name`, [`start_item`, `item_limit`] | `source_sha256` and `routine_data.rungs` or `routine_data.lines`. Other languages can return metadata only. |
| `replace_ladder_rung_text` | `path`, `program_name`, `routine_name`, `rung_number`, `expected_old_text`, `new_text` | One existing RLL rung in a separate draft |
| `replace_st_line_text` | `path`, `program_name`, `routine_name`, `line_number`, `expected_old_text`, `new_text` | One existing ST line in a separate draft |
| `compare_l5x` | `path_a`, `path_b`, [`max_chars`] | Both hashes, redacted unified diff and `truncated`. The limit defaults to 16,000 characters and caps at 40,000. |
| `full_build` | `path`, [`output_dir`] | Acceptance, exact `build_dir`, source hash and phase |
| `full_build_status` | `build_dir`, [`wait_seconds`] | Progress, terminal status, diagnostics, hashes and Echo evidence |

For routine lists and reads, `start_item` is a zero-based offset. Page by the actual number of returned items while `truncated` is true. Search can skip ST text stored directly in a `Line` element. Use the routine reader for the final check.

## Example — one offline ST change

Suppose inspection identifies an ordinary v35 controller export, validation passes and the target is unprotected. Read `Main/Sequence` from the input and confirm its SHA-256. If the returned item is numbered `22` and the requested change is to increment by two, the arguments to `replace_st_line_text` would be

```json
{
  "path": "D:/Engineering/Review.L5X",
  "program_name": "Main",
  "routine_name": "Sequence",
  "line_number": 22,
  "expected_old_text": "Count := Count + 1;",
  "new_text": "Count := Count + 2;"
}
```

For RLL use the rung's `number` as `rung_number` and preserve the complete neutral text, including its final semicolon. A single change cannot add tags, create routines, schedule a program or convert an ACD.

1. Check `source_sha256` against the read and `status=draft_created`. On a stale edit, reload the input and reassess the change.
2. Use the returned `output_file` for a second read. Compare the input and draft with `compare_l5x`. Verify `sha256_a` and `sha256_b` against `source_sha256` and `output_sha256`.
3. Run `validate_l5x` again. Report new issues separately from baseline ones. An unchecked schema has `schema_checked=false` and `schema_valid=null`. A checked but invalid schema has `schema_valid=false`. Both prevent drafting.
4. For a requested build of the change, pass the final verified draft to `full_build`. Confirm the job's source hash matches the draft. A draft alone has `compile_status=not_run`.

The server defaults to `generated/` beside `server.py` for drafts. `STUDIO5000_MCP_OUTPUT_DIR` overrides that location. `STUDIO5000_SCHEMA_V35` selects an alternate local v35 XSD. Keep outputs outside live project folders.

## Full build and diagnostics

Use a current complete v35 ACD or a controller export containing programs and tasks. A routine export is insufficient. Resolve any known EDS risk first. The server snapshots the source, exports an ACD if needed, imports into a fresh project, reopens and compares the readback, then performs the first download to a fresh matching local Echo controller.

Example arguments for `full_build` with an existing local history folder

```json
{
  "path": "D:/Engineering/Line.ACD",
  "output_dir": "D:/History/Line"
}
```

Omit `output_dir` to use the server's `generated/builds/`. The server creates a unique subdirectory. Keep the session open and pass the **returned** `build_dir` to `full_build_status` with `wait_seconds=20` until the job finishes. Do not submit a second build to poll the first.

| Observation | Interpretation and next step |
| --- | --- |
| `ok=true`, `status=running`, `compile_status=pending` | Accepted. Continue polling the same directory. |
| `status=failed`, `compile_status=not_run` | Check the input, job startup or missing dependencies. A rejected request may have no directory. |
| `status=unknown` or `compile_status=unconfirmed` | Success is unproven. Verify the returned path, check the worker and any Echo cleanup evidence. Recheck the same job before considering a retry. |
| `status=passed` and `compile_status=passed` | Inspect the evidence below. Report import warnings separately and identify the candidate pair. |

### Evidence in the job directory

- **Source and import** — `status.json` records the phase, model, revision and hashes as they become available. Check `worker.log` and `import.log` for errors and warnings. `compile_warning_count=null` means unavailable.
- **Readback** — compare `source.L5X` with `readback.L5X` if the native comparison fails. Check structural and logic findings. The build records XSD results separately. Protected content comparison covers visible metadata only.
- **Echo** — `feedback.jsonl` and `echo.json` record download and cleanup when reached. Confirm the loaded project, candidate hash, temporary controller identity, completion at 100%, `HardProgram`, `in_run=false`, `is_faulted=false`, `load_confirmed=true` and `cleanup=removed`. Never delete a controller of uncertain identity.
- **Candidate files** — pair `candidate.ACD` with `readback.L5X` from the same successful job. Check `candidate_sha256` and `readback_sha256`. No compiler cache is written back. The build does not execute the machine sequence or validate functional safety.

## JOYO / Damin review notes

These examples come from earlier machine projects. Verify identifiers and dependencies in the current export before drawing conclusions.

### Missing EDS and I/O tags

Historical cases involved `weight_plc`, `Festo`, `ArrangleIO`, `PressureF`, `Host` and `SecondCount`. These names are leads only. Check available module information and prior import diagnostics. Neither `environment_report` nor `inspect_l5x` confirms local EDS registration.

If a round trip risks losing I/O tags, pause that operation and follow the [skill's EDS decision](../skills/studio5000-echo-engineering/SKILL.md#protect-the-project). Prefer restoring the matching EDS when the goal is to validate the original project. On a separately supplied reduced copy, review dependencies such as `EM13_SpaceFeeder01`, `EM30_IO_Status`, consumed tag `ReceiveFrom170` and PF525 AOI types. Record omissions and limit conclusions to that copy.

### PackML and motion

Use source references and any **existing** trace supplied for review. The MCP cannot sample live tags. For an EM such as `EM16_SealingDown`, follow the chain in order.

| Review question | Useful evidence |
| --- | --- |
| Is the EM scheduled and participating? | Task program order, main routine calls, `EMxx_Conditions.Selected`, `UN01.Commands.*` and `UN01.EMConditions_ALL.*` |
| Did Resetting complete? | `Wrk_SEQ_Resetting`, Enable, Home and Prepare acknowledgements, then `Sts_Idle`. A residual sequence value of 1000 alone is inconclusive. |
| Can Starting reach Execute? | Trace the writers of `StartExecutionDone`, `Sts_Started` and `Wrk_EM_Executing`. Check whether each waits on the next in a cycle. |
| Was the master moving in Execute? | Time-aligned `UN01_MachineStateModel.Sts_*`, `EM00_MachineMaster.CommandVelocity` and position changes. |
| Did the EM act in its intended window? | Review `Unit01_Auto`, `G_SealAllowRun`, HMI gates, `LIM` boundaries and wraparound on `Ref_MasterAxis.CommandPosition`. Trace trigger set/reset paths and `MAM` status through completion or fault. |

A sampled trace can miss a one-scan pulse. Compare `.IP` and `.PC` with commanded and actual position over time. Flag gaps in the evidence. A successful build alone cannot show Idle → Execute, master motion or EM behavior.
