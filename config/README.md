# Agent configuration

Keep settings here that the installer cannot link, such as text to paste
into an app. The rulebook belongs in `instructions/AGENTS.md`, task playbooks
in `playbooks/`, and reusable procedures in `skills/`.

For Cursor, paste `cursor/user-rule.md` into a global User Rule in
Customize → Rules. The installer links skills into Cursor's personal skills
directory. It does not change Cursor settings.

The installer links the instructions, playbooks and skills. Add explicit
mappings to `install.sh` when adding other configuration.
