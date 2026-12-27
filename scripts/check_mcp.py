"""Check the packaged skills and a local Studio 5000 stdio server without starting Echo."""

import argparse
import asyncio
import os
import sys
from datetime import timedelta
from pathlib import Path

from mcp import ClientSession, StdioServerParameters
from mcp.client.stdio import stdio_client


ROOT = Path(__file__).resolve().parents[1]
SKILL = Path("skills/studio5000-echo-engineering/SKILL.md")
DEFAULT_SERVER = Path.home() / ".codex/tools/studio5000-mcp/server.py"

# Required arguments supplied by the skill, plus options the workflow may omit.
ROUTINE = {"path", "program_name", "routine_name"}
EDIT = ROUTINE | {"expected_old_text", "new_text"}
PAGING = {"start_item", "item_limit"}
TOOLS = {
    "environment_report": (set(), set()),
    "inspect_l5x": ({"path"}, set()),
    "validate_l5x": ({"path"}, set()),
    "list_routines": ({"path"}, PAGING | {"program_name"}),
    "read_routine": (ROUTINE, PAGING),
    "search_l5x": ({"path", "query"}, {"max_results"}),
    "compare_l5x": ({"path_a", "path_b"}, {"max_chars"}),
    "replace_ladder_rung_text": (EDIT | {"rung_number"}, set()),
    "replace_st_line_text": (EDIT | {"line_number"}, set()),
    "full_build": ({"path"}, {"output_dir"}),
    "full_build_status": ({"build_dir"}, {"wait_seconds"}),
}


def check_tools(tools):
    schemas = {tool.name: tool.inputSchema for tool in tools}
    errors = []
    for name, (supplied, optional) in TOOLS.items():
        if name not in schemas:
            errors.append(f"Missing tool: {name}")
            continue
        schema = schemas[name]
        missing = (supplied | optional) - schema.get("properties", {}).keys()
        unexpected = set(schema.get("required", [])) - supplied
        if missing:
            errors.append(f"{name} has no arguments named {sorted(missing)}")
        if unexpected:
            errors.append(f"{name} requires extra arguments {sorted(unexpected)}")
    return errors


async def probe(server: Path) -> list[str]:
    # The SDK forwards basic process variables. Add only relevant local overrides.
    overrides = ("STUDIO5000_SCHEMA_V35", "ProgramFiles(x86)")
    params = StdioServerParameters(
        command=sys.executable,
        args=["-B", str(server)],
        env={key: os.environ[key] for key in overrides if key in os.environ},
    )
    async with stdio_client(params) as streams:
        async with ClientSession(*streams, read_timeout_seconds=timedelta(seconds=20)) as session:
            await session.initialize()
            errors = check_tools((await session.list_tools()).tools)
            if errors:
                return errors
            result = await session.call_tool("environment_report")

    report = result.structuredContent or {}
    if result.isError or not report.get("ok"):
        return [f"environment_report failed: {report.get('error', result.content)}"]
    try:
        schema_available = report["studio5000_v35_xsd"]["available"]
        missing = report["full_build"]["missing"]
    except (KeyError, TypeError):
        return ["environment_report did not return the expected XSD and build details."]
    print(f"Verified {len(TOOLS)} tool names and their arguments.")
    print("v35 XSD available:", schema_available)
    print("Missing build files:", missing)
    print("Echo service, license and firmware were not tested.")
    return []


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "server", type=Path, nargs="?", default=DEFAULT_SERVER,
        help="Path to the trusted studio5000 server.py",
    )
    server = parser.parse_args().server.expanduser().resolve()
    if not server.is_file():
        parser.error(f"Server file not found: {server}")
    if (ROOT / SKILL).read_text("utf-8") != (ROOT / ".cursor" / SKILL).read_text("utf-8"):
        sys.exit("Skill copies differ. Sync the Cursor copy with skills/.")
    errors = asyncio.run(probe(server))
    if errors:
        sys.exit("\n".join(errors))


if __name__ == "__main__":
    main()
