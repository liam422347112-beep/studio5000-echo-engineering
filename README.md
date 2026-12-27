# studio5000-echo-engineering

A Cursor and Codex skill for **Studio 5000 Logix Designer v35**. It uses the local `studio5000` MCP server to review L5X exports, create separate Ladder or ST drafts, and verify full builds on a new temporary FactoryTalk Logix Echo controller.

**中文速览**　检查和改逻辑用导出的 L5X。全编译可直接用当前 ACD 或完整控制器 L5X。只在本次新建的本机 Echo 上以 HardProgram 模式首次下载，核对结果后清理。原工程保持不变，编译通过不代表设备动作已验证。

## What to ask

| Example request | What the skill does |
| --- | --- |
| 检查这份 L5X，找出 EM16 卡在 Starting 的可能原因。 | Inspect scheduling and follow PackML dependencies offline. Identify what would require a runtime trace. |
| 把 Main/Sequence 第 22 行改成指定的 ST 语句，给我草稿和差异。 | Check the v35 schema, read the current line, create a separate draft, compare and revalidate it. |
| 用当前 ACD 全编译，保留历史目录里的结果。 | Start `full_build` and poll `full_build_status` through import, readback, first download and cleanup. |

The older GUI and online tag workflow has been retired from this skill. The current server does not provide GUI Build, online reads or writes, forcing, RUN, hardware access or downloads to existing Echo controllers. A successful build leaves logic execution and safety validation outstanding.

## Install the skill

This repository contains the skill and a compatibility check. Install the **companion Python stdio server** separately. If your client already exposes `studio5000`, keep that registration and check it below.

- **Cursor** loads the [project copy](.cursor/skills/studio5000-echo-engineering/SKILL.md) in this checkout. For another project, copy the whole `studio5000-echo-engineering` folder under its `.cursor/skills/`.
- **Codex** can use the [same skill](skills/studio5000-echo-engineering/SKILL.md) under the target project's `.agents/skills/` or your personal `~/.agents/skills/`. If you already use `studio5000-l5x`, select one skill for the task to avoid duplicate instructions.

For example, from this repository in PowerShell, install a personal Codex copy if one does not already exist.

```powershell
$skills = Join-Path $HOME '.agents\skills'
New-Item -ItemType Directory -Force -Path $skills | Out-Null
if (-not (Test-Path (Join-Path $skills 'studio5000-echo-engineering'))) {
    Copy-Item -Recurse -LiteralPath .\skills\studio5000-echo-engineering -Destination $skills
}
```

## Connect the local MCP

Use the Windows server distribution containing `server.py`, `l5x.py`, `full_build.py`, `native_build.ps1`, `echo_build.ps1` and `requirements.txt`. The local setup uses Python 3.12 and MCP SDK 1.26.0. On a fresh install, run `py -3.12 -m pip install -r requirements.txt` from the **server** directory. Adapt the absolute paths below to your installation.

**Cursor** — merge this server entry into your MCP settings.

```json
{
  "mcpServers": {
    "studio5000": {
      "command": "C:/Tools/Python312/python.exe",
      "args": ["-B", "C:/Tools/studio5000-mcp/server.py"]
    }
  }
}
```

**Codex** — for a new registration with the Windows npm launcher and the server installed under `$HOME\.codex\tools`, run the following in PowerShell.

```powershell
$python = py -3.12 -c "import sys; print(sys.executable)"
$server = Join-Path $HOME '.codex\tools\studio5000-mcp\server.py'
codex.cmd mcp add studio5000 -- $python -B $server
```

Reconnect the client and call `environment_report`. Drafts require the Studio 5000 v35 XSD. Full builds require native v35 services, x86 Windows PowerShell, PowerShell 7 and a licensed local Echo service with matching firmware. No target IP or slot is configured by the skill.

## Check compatibility

From this checkout, use the same Python environment as the server. The [check script](scripts/check_mcp.py) compares the two skill copies, starts a trusted local stdio server, checks the 11 tool names and argument names, and calls only `environment_report`. It takes no project file and starts no build. Omit the path to use the default shown here.

```powershell
py -3.12 .\scripts\check_mcp.py "$HOME\.codex\tools\studio5000-mcp\server.py"
```

A successful check confirms the interface. Review any missing dependencies it prints. Echo service availability, license and firmware are verified at build time.

## Before a build

- Resolve suspected missing EDS files before an import/export round trip. Never silently remove modules or retarget the CPU.
- Only `status=passed` **and** `compile_status=passed` indicate build success. Review import warnings separately. The compiler warning count is unavailable.
- Keep `candidate.ACD` and `readback.L5X` together in the job directory. Publishing them requires a separate, explicit decision.

See the [agent instructions](skills/studio5000-echo-engineering/SKILL.md) and [tool reference, diagnostics and PackML review notes](docs/reference.md).

## License

[MIT](LICENSE)
