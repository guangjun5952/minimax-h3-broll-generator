# Security

## API keys

The generator reads credentials only from `MINIMAX_API_KEY`. Never store credentials in:

- `broll-plan.json`
- prompts or transcript files
- source code
- review documents
- generation manifests
- Git history

Use an environment variable supplied by a system keychain, password manager, or CI secret store.

## Paid generation gate

Real API submission requires explicit shot approval in the plan and the `--approved` CLI flag. Always run `--dry-run` and inspect the outgoing payload before a paid call.

## Reporting

If you find a security issue, open a GitHub security advisory rather than a public issue when possible. Revoke and rotate any credential that has been pasted into a chat, terminal recording, issue, or commit.

