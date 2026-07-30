from __future__ import annotations

import argparse
import importlib.machinery
import importlib.util
import io
import os
import subprocess
import sys
import unittest
from contextlib import redirect_stdout
from pathlib import Path
from types import ModuleType
from typing import Protocol, TypeAlias, TypeGuard, TypedDict
from unittest.mock import patch


REPOSITORY_ROOT = Path(__file__).resolve().parents[1]
CLI_PATH = REPOSITORY_ROOT / "scripts" / "mcd"
SKILL_PATH = REPOSITORY_ROOT / "SKILL.md"
EXPECTED_TOOLS = {
    "auto-bind-coupons",
    "available-coupons",
    "calculate-price",
    "campaign-calendar",
    "create-order",
    "delivery-create-address",
    "delivery-query-addresses",
    "delivery-query-stores",
    "list-nutrition-foods",
    "mall-create-order",
    "mall-order-detail",
    "mall-order-list",
    "mall-points-products",
    "mall-product-detail",
    "now-time-info",
    "order-list",
    "query-meal-assistance",
    "query-meal-detail",
    "query-meals",
    "query-my-account",
    "query-my-coupons",
    "query-nearby-stores",
    "query-order",
    "query-store-coupons",
}


JsonValue: TypeAlias = str | int | float | bool | None | list["JsonValue"] | dict[str, "JsonValue"]


class Tool(TypedDict):
    name: str


class McdCli(Protocol):
    APPROVED_TOOLS: set[str]
    WRITE_TOOLS: set[str]

    def decode_response(self, raw: bytes) -> dict[str, JsonValue]: ...

    def extract_content(self, result: dict[str, object]) -> JsonValue: ...

    def is_business_failure(self, value: JsonValue) -> bool: ...

    def snapshot(self) -> list[Tool]: ...

    def command_doctor(self, args: argparse.Namespace) -> None: ...

    def find_tool(self, tools: list[Tool], name: str) -> Tool: ...

    def command_call(self, args: argparse.Namespace) -> None: ...


def load_cli() -> ModuleType:
    loader = importlib.machinery.SourceFileLoader("mcd_cli_under_test", str(CLI_PATH))
    specification = importlib.util.spec_from_loader(loader.name, loader)
    if specification is None:
        raise RuntimeError("unable to create CLI module specification")
    module = importlib.util.module_from_spec(specification)
    sys.modules[specification.name] = module
    loader.exec_module(module)
    return module


def is_mcd_cli(module: ModuleType) -> TypeGuard[McdCli]:
    required_functions = (
        "decode_response",
        "extract_content",
        "is_business_failure",
        "snapshot",
        "command_doctor",
        "find_tool",
        "command_call",
    )
    return (
        isinstance(getattr(module, "APPROVED_TOOLS", None), set)
        and isinstance(getattr(module, "WRITE_TOOLS", None), set)
        and all(callable(getattr(module, function_name, None)) for function_name in required_functions)
    )


loaded_mcd = load_cli()
if not is_mcd_cli(loaded_mcd):
    raise RuntimeError("loaded module does not implement the expected CLI contract")
mcd: McdCli = loaded_mcd


class McdCliTest(unittest.TestCase):
    def test_decode_response_when_json_body(self) -> None:
        # Given
        raw = b'{"jsonrpc":"2.0","result":{"protocolVersion":"2025-06-18"}}'

        # When
        decoded = mcd.decode_response(raw)

        # Then
        self.assertEqual(decoded, {"jsonrpc": "2.0", "result": {"protocolVersion": "2025-06-18"}})

    def test_decode_response_when_sse_body(self) -> None:
        # Given
        raw = b'event: message\ndata: {"jsonrpc":"2.0",\ndata: "result":{"tools":[]}}\n\n'

        # When
        decoded = mcd.decode_response(raw)

        # Then
        self.assertEqual(decoded, {"jsonrpc": "2.0", "result": {"tools": []}})

    def test_extract_content_when_markdown_envelope_has_business_json(self) -> None:
        # Given
        result: dict[str, object] = {
            "content": [
                {
                    "type": "text",
                    "text": "# Service response\n```json\n{\"success\": false, \"code\": \"INVALID\"}\n```",
                }
            ]
        }

        # When
        extracted = mcd.extract_content(result)

        # Then
        self.assertEqual(extracted, {"success": False, "code": "INVALID"})

    def test_is_business_failure_when_success_is_false(self) -> None:
        # Given
        payload: JsonValue = {"success": False, "message": "not available"}

        # When
        failed = mcd.is_business_failure(payload)

        # Then
        self.assertTrue(failed)

    def test_is_business_failure_when_success_is_not_false(self) -> None:
        # Given
        payload: JsonValue = {"success": True}

        # When
        failed = mcd.is_business_failure(payload)

        # Then
        self.assertFalse(failed)

    def test_approved_tools_when_checked_against_snapshot(self) -> None:
        # Given / When
        snapshot_tools = mcd.snapshot()
        snapshot_names = {tool["name"] for tool in snapshot_tools}

        # Then
        self.assertEqual(mcd.APPROVED_TOOLS, EXPECTED_TOOLS)
        self.assertEqual(snapshot_names, EXPECTED_TOOLS)
        self.assertEqual(len(snapshot_tools), 24)

    def test_doctor_when_token_is_missing_prints_safe_guidance_without_network(self) -> None:
        # Given
        output = io.StringIO()
        with patch.dict(os.environ, {}, clear=True):
            with patch.object(mcd, "initialize", side_effect=AssertionError("network must not run")):
                # When
                with redirect_stdout(output):
                    with self.assertRaises(Exception) as raised:
                        mcd.command_doctor(argparse.Namespace())

        # Then
        self.assertIn("token: missing", output.getvalue())
        self.assertIn("read -r -s", str(raised.exception))
        self.assertIn("Do not paste the token", str(raised.exception))

    def test_find_tool_when_name_is_unknown_rejects_it(self) -> None:
        # Given
        tools = mcd.snapshot()

        # When
        with self.assertRaises(Exception) as raised:
            _ = mcd.find_tool(tools, "unknown-tool")

        # Then
        self.assertEqual(str(raised.exception), "unknown tool: unknown-tool")

    def test_tools_when_run_through_cli_prints_all_approved_tools(self) -> None:
        # Given
        environment = {key: value for key, value in os.environ.items() if key != "MCD_MCP_TOKEN"}

        # When
        completed = subprocess.run(
            [str(CLI_PATH), "tools"],
            check=False,
            capture_output=True,
            env=environment,
            text=True,
        )

        # Then
        self.assertEqual(completed.returncode, 0)
        self.assertEqual(len(completed.stdout.splitlines()), 24)
        self.assertEqual(completed.stderr, "")

    def test_guarded_writes_when_confirmation_is_absent_reject_before_token_or_network(self) -> None:
        # Given
        arguments = argparse.Namespace(confirm_write=False, arguments="{}", json=False)

        for tool in sorted(mcd.WRITE_TOOLS):
            with self.subTest(tool=tool):
                arguments.tool = tool
                with patch.dict(os.environ, {}, clear=True):
                    with patch.object(mcd, "token", side_effect=AssertionError("token must not be read")) as token_mock:
                        with patch.object(mcd, "rpc", side_effect=AssertionError("network must not run")) as rpc_mock:
                            # When
                            with self.assertRaises(Exception) as raised:
                                mcd.command_call(arguments)

                # Then
                self.assertIn("explicit user confirmation", str(raised.exception))
                token_mock.assert_not_called()
                rpc_mock.assert_not_called()

    def test_skill_frontmatter_when_checked_is_well_formed(self) -> None:
        # Given
        lines = SKILL_PATH.read_text(encoding="utf-8").splitlines()

        # When
        frontmatter = lines[:4]

        # Then
        self.assertEqual(frontmatter[0], "---")
        self.assertEqual(frontmatter[1], "name: mcdonald")
        self.assertTrue(frontmatter[2].startswith("description: "))
        self.assertEqual(frontmatter[3], "---")
