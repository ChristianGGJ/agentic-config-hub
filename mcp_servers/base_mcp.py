#!/usr/bin/env python3
"""
mcp_servers/base_mcp.py - JSON-RPC 2.0 base server for the Model Context Protocol
100% Python Standard Library. Zero external dependencies.
MCP specification: 2024-11-05.
"""
import json
import os
import sys
from typing import Any, Callable, Dict, List, Optional


class BaseMCPServer:
    """
    Base server for MCP micro-servers communicating over stdio.
    Handles JSON-RPC 2.0 and the MCP 2024-11-05 specification lifecycle.
    """

    def __init__(self, server_name: str, server_version: str = "1.0.0"):
        self.server_name = server_name
        self.server_version = server_version
        self.tools: Dict[str, Dict[str, Any]] = {}
        self.tool_handlers: Dict[str, Callable[[Dict[str, Any]], Any]] = {}
        self._ensure_utf8_io()

    def _ensure_utf8_io(self) -> None:
        """Encoding hardening on Windows against UnicodeEncodeError (cp1252)."""
        if hasattr(sys.stdout, "reconfigure"):
            sys.stdout.reconfigure(encoding="utf-8")
        if hasattr(sys.stderr, "reconfigure"):
            sys.stderr.reconfigure(encoding="utf-8")
        if hasattr(sys.stdin, "reconfigure"):
            sys.stdin.reconfigure(encoding="utf-8")

    def log(self, message: str) -> None:
        """Write diagnostics to stderr only, keeping stdout clean for the protocol."""
        sys.stderr.write(f"[{self.server_name}] {message}\n")
        sys.stderr.flush()

    def register_tool(
        self,
        name: str,
        description: str,
        input_schema: Dict[str, Any],
        handler: Callable[[Dict[str, Any]], Any]
    ) -> None:
        """Register an MCP tool with its JSON schema and handler function."""
        self.tools[name] = {
            "name": name,
            "description": description,
            "inputSchema": input_schema
        }
        self.tool_handlers[name] = handler

    def _send_response(self, response: Dict[str, Any]) -> None:
        """Send a JSON-RPC 2.0 response on stdout, newline-terminated and flushed."""
        payload = json.dumps(response, ensure_ascii=False)
        sys.stdout.write(payload + "\n")
        sys.stdout.flush()

    def _send_error(self, req_id: Any, code: int, message: str, data: Optional[Any] = None) -> None:
        """Send a formal error per the JSON-RPC 2.0 specification."""
        err_obj: Dict[str, Any] = {"code": code, "message": message}
        if data is not None:
            err_obj["data"] = data
        self._send_response({
            "jsonrpc": "2.0",
            "id": req_id,
            "error": err_obj
        })

    def run(self) -> None:
        """Main JSON-RPC message processing loop over stdio."""
        self.log(f"Starting MCP server v{self.server_version} over stdio...")

        while True:
            try:
                line = sys.stdin.readline()
                if not line:
                    # EOF detected (client closed the stream)
                    break
                line = line.strip()
                if not line:
                    continue

                try:
                    req = json.loads(line)
                except json.JSONDecodeError as jde:
                    self._send_error(None, -32700, f"Parse error: {str(jde)}")
                    continue

                req_id = req.get("id")
                method = req.get("method")
                params = req.get("params", {})

                # 1. Notifications (methods without an id that expect no response)
                if req_id is None:
                    if method == "notifications/initialized":
                        self.log("Client finished initialization (initialized notification received).")
                    elif method == "notifications/cancelled":
                        self.log(f"Client cancelled operation: {params}")
                    continue

                # 2. Handshake Initialize
                if method == "initialize":
                    client_proto = params.get("protocolVersion", "2024-11-05")
                    res = {
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "result": {
                            "protocolVersion": "2024-11-05",
                            "capabilities": {
                                "tools": {}
                            },
                            "serverInfo": {
                                "name": self.server_name,
                                "version": self.server_version
                            }
                        }
                    }
                    self._send_response(res)

                # 3. Ping
                elif method == "ping":
                    self._send_response({"jsonrpc": "2.0", "id": req_id, "result": {}})

                # 4. Tool catalog (tools/list)
                elif method == "tools/list":
                    tool_list = list(self.tools.values())
                    self._send_response({
                        "jsonrpc": "2.0",
                        "id": req_id,
                        "result": {
                            "tools": tool_list
                        }
                    })

                # 5. Tool execution (tools/call)
                elif method == "tools/call":
                    tool_name = params.get("name")
                    arguments = params.get("arguments", {})

                    if tool_name not in self.tool_handlers:
                        self._send_error(req_id, -32601, f"Unknown tool: {tool_name}")
                        continue

                    handler = self.tool_handlers[tool_name]
                    try:
                        result_data = handler(arguments)
                        # Formal MCP result format
                        if isinstance(result_data, str):
                            text_content = result_data
                        else:
                            text_content = json.dumps(result_data, ensure_ascii=False, indent=2)

                        self._send_response({
                            "jsonrpc": "2.0",
                            "id": req_id,
                            "result": {
                                "content": [
                                    {
                                        "type": "text",
                                        "text": text_content
                                    }
                                ],
                                "isError": False
                            }
                        })
                    except Exception as exc:
                        self.log(f"Error executing '{tool_name}': {str(exc)}")
                        self._send_response({
                            "jsonrpc": "2.0",
                            "id": req_id,
                            "result": {
                                "content": [
                                    {
                                        "type": "text",
                                        "text": f"Error executing tool '{tool_name}': {str(exc)}"
                                    }
                                ],
                                "isError": True
                            }
                        })

                # 6. Unsupported method
                else:
                    self._send_error(req_id, -32601, f"Method not found: {method}")

            except Exception as exc:
                self.log(f"Unhandled exception in the main loop: {str(exc)}")
                break

        self.log("Servidor MCP finalizado.")
