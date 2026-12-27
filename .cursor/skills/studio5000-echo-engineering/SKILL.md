---
name: studio5000-echo-engineering
description: >-
  Use the studio5000 MCP for Studio 5000 Logix Designer v35 ACD or controller L5X
  full builds (全编译、整机编译、编译验证) on a fresh local FactoryTalk Logix Echo
  controller, offline L5X inspection and comparison, PackML logic review,
  or separate Ladder and Structured Text drafts (梯形图、ST 草稿).
---

# Studio 5000 v35 and Logix Echo

## Choose the requested operation

- **Inspect, compare or edit** an existing exported `.L5X`. If only an ACD is available, obtain a current offline export for these tasks. Never rename a binary project or start a build just to inspect it.
- **Full build** a complete v35 `.ACD` or controller `.L5X` with `full_build` and `full_build_status`. An ACD needs no separate export for this path. Use the requested revision. Prefer the current ACD over a stale export. If asked to compile a change, use the verified draft containing it.
- **Runtime requests** are outside this server's capabilities. Offer offline analysis of logic or supplied traces. Never enter RUN, write or force tags, access hardware or reuse an existing Echo controller.
- Use absolute local paths. When checking setup, call `environment_report`. Check `studio5000_v35_xsd.available` for drafts and `full_build.missing` for build dependencies. Echo service, license and exact firmware are checked during a build.
- If tools appear stale, reconnect to the configured `studio5000` stdio server. If still unavailable, limit work to offline inspection and disclose the missing checks. Never use Computer Use, GUI automation or keyboard macros for a build.

## Protect the project

Keep safety-related projects read-only. Never change signatures, locks, protection or encrypted code. Signed or locked safety projects are inspection-only. For unsigned, unlocked GuardLogix projects, only an unmodified isolated copy may undergo a full build. Redundant pairs are unsupported.

Before an export/import round trip, including a full build, check available module information and previous diagnostics for missing EDS files. The MCP cannot inventory installed EDS files. A module name alone does not establish a missing EDS. If there is credible unresolved risk of losing I/O tags, identify the modules and get the user's choice before proceeding.

> 模块 [名称] 可能缺少可用 EDS，导入导出时可能丢失 I/O 标签。请选择 A 使用单独准备的精简副本，B 安装对应 EDS 后再继续，或 C 取消本次导入导出。

Never strip modules, disable dependent logic, change controller type or bypass checks to obtain a passing build. A reduced copy can establish results only for that copy. Offline review of an existing export can continue independently.

## Inspect or compare L5X

1. Run `inspect_l5x` and `validate_l5x`. Record the source SHA-256, revision, target, safety evidence, task scheduling and baseline issues. Distinguish a missing XSD check from a failed one. Top-level `ok` alone says nothing about validity.
2. Use `list_routines` and `search_l5x` to locate candidates. Confirm the exact program, routine, language, numbered item and text with `read_routine`. Page through truncated lists and routine reads. Narrow truncated searches. Search can omit ST lines, so read the routine before concluding a reference is absent.
3. Use `compare_l5x(path_a, path_b)` for two exports. Report truncation and check the relevant routines directly. A redacted, bounded diff cannot establish byte identity.

For PackML, trace `Selected`, Resetting, Idle, Starting, Execute, master motion and the equipment module's gates in order. Check for circular dependencies such as `StartExecutionDone` depending on a state that waits for that same Done bit. Separate observed source from inferred behavior. Only independent runtime evidence can demonstrate the state sequence and motion.

## Create a draft only when requested

1. Require a v35 export with `xsd.schema_checked=true` and `xsd.schema_valid=true`. Resolve ambiguous targets first. Stop on safety evidence, protected source, a routine with `LogicHash`, or a source hash change.
2. For one existing RLL rung use `replace_ladder_rung_text` with `rung_number`. For one existing ST line use `replace_st_line_text` with `line_number`. Pass `path`, `program_name`, `routine_name`, the exact text just read as `expected_old_text`, and `new_text`. Take the number from the item's `number` field. Pagination uses a separate offset. Re-read on a stale edit. Never bypass a refusal with raw XML edits.
3. Check `status=draft_created`, a distinct `output_file`, and the source and output hashes. Re-read the edited routine, compare the draft with its input and validate again. Stop on unintended changes or new issues. Chain multiple changes through the last verified draft.
4. Report input and draft paths, hashes, changed identifiers, XSD results, `structural_issues` and `logic_hygiene_issues`. Flag any partial draft. If the user also requested a build, continue with the final verified draft and check the job’s `source_sha256` against its `output_sha256`. Otherwise report compilation as unperformed.

## Full build (全编译)

1. Call `full_build(path, output_dir)` once. Use an existing local history or working directory outside live PLC/HMI folders, or omit `output_dir` for the server default. Each accepted request creates a unique `build_dir`. If the request fails before returning a directory, report the error.
2. Keep the MCP session open. While `status=running`, call `full_build_status(build_dir, wait_seconds=20)` repeatedly using that exact directory. Initial acceptance and `compile_status=pending` are intermediate results. Run one job per user at a time.
3. Only report success when **both** `status=passed` and `compile_status=passed`. Verify the hashes of the source, candidate and readback. Review import diagnostics, readback checks and Echo evidence. The first download must target only this job's new matching loopback controller, with `controller_mode=HardProgram`, `in_run=false`, `load_confirmed=true` and `cleanup=removed`.
4. On failure or unknown status, report the phase and error. Check the returned directory, `worker.log`, `import.log`, `feedback.jsonl` and `echo.json` as available. Recheck the same job if interrupted. Confirm cleanup before retrying a corrected failure in a fresh job. Never delete unidentified resources.
5. Report the build directory. Identify `candidate.ACD` and `readback.L5X` as a review pair only on success. Separate import warnings from the unavailable compiler warning count. No compiler cache is saved, no logic ran and functional safety remains unvalidated.

A build leaves the original intact. Only replace a formal baseline on explicit request after a successful build. Compare against the current baseline, retain a backup and stop on concurrent saves. Use the matched candidate and readback from one job and verify both hashes after copying. Never deploy to hardware.
