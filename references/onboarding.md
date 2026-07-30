# Token Onboarding

## Obtain and use a token

1. Open the official console at https://open.mcd.cn/mcp, sign in with a mainland China phone number, activate the MCP service, accept its terms, and copy the token.
2. Put the token in the process environment only for the session that will use the skill. The CLI reads only `MCD_MCP_TOKEN`.
3. Verify without exposing it: `mcd doctor` prints only whether a token is present, the negotiated protocol, and tool count.

For a single shell session, use the matching commands below. `read` accepts the token without echoing it or placing its value in shell history; the `export` affects only the current shell. Keep using that shell for later `mcd` calls, then remove the variable when finished.

```bash
# bash
read -r -s -p "MCD MCP token: " MCD_MCP_TOKEN; printf '\n'; export MCD_MCP_TOKEN
mcd doctor

# zsh
read -r -s "MCD_MCP_TOKEN?MCD MCP token: "; printf '\n'; export MCD_MCP_TOKEN
mcd doctor

# Run this only after all mcd commands are finished.
unset MCD_MCP_TOKEN
```

The CLI is a child process, so it cannot export a token into its parent shell. Do not paste a token into prompts, chat, source files, shell startup files, issue trackers, or command arguments. A password manager may inject the secret into the process environment when available; keep that integration outside this Skill and never record a vendor-specific item ID here.

## Persistence warning

Persistent shell profiles, application configuration, and source-controlled `.env` files increase accidental disclosure risk. Prefer a short-lived environment or password-manager injection. If persistence is explicitly required, use the user's approved secret-management mechanism, apply restrictive permissions, and do not write the token into this Skill.

## MCP-disabled mode

The hosted MCP is optional for this Skill. When an MCP client does not load the remote server, use the standalone command directly. If no optional global `mcd` symlink is available, run the equivalent Skill-relative command from the directory containing `SKILL.md`:

```bash
mcd doctor
mcd schema query-meals
mcd call now-time-info --json
```

```bash
./scripts/mcd doctor
./scripts/mcd schema query-meals
./scripts/mcd call now-time-info --json
```

`doctor` initializes `2025-06-18` and the CLI makes direct HTTPS requests. It neither edits an MCP configuration nor needs an `mcp-session-id`.
