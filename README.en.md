# Downloads Cleanup

[한국어](README.md)

Preview where loose downloads could go. The tool checks filenames before extensions, reads existing folder names and moves one selected file at a time. It never deletes files or reorganizes subfolders.

## Try it in 30 seconds

From the project root, run the synthetic example. It uses temporary files and leaves your downloads alone.

```sh
tool=plugins/downloads-cleanup/scripts/main.py
python3 "$tool" example
```

```text
File | Destination | Reason
"note.txt" | - | review only
"report.png" | "Documents" | name
"research.pdf" | "Reading" | name
"sky.jpg" | "Pictures" | extension
Ready 3 | Review 1 | Moved 0 | Deleted 0
```

The name of report.png takes priority over its extension. Review the short note yourself.

## Install

Clone or unzip the project on macOS or Linux. Use Python 3.9 or newer. No additional packages are required. Codex and other tools can run the same commands.

For Claude Code, run these commands from the project root. In a new session, enter `/downloads-cleanup:downloads-cleanup` and ask for a preview. Disable it from the plugins menu at any time.

```sh
claude plugin marketplace add .
claude plugin install downloads-cleanup@downloads-cleanup-catalog
```

## Set up your folder

Choose an existing directory in the same terminal.

```sh
python3 "$tool" setup --directory "$HOME/Downloads"
python3 "$tool" config
```

Edit `~/.config/downloads-cleanup/config.json` to match your subfolder names. If set, XDG_CONFIG_HOME replaces the configuration base. See the [sample](config.example.json). Preview the plan first.

```sh
python3 "$tool" preview
```

To perform one real move, supply both names from the preview. For example, if that file and destination exist, run the following command.

```sh
python3 "$tool" move --file="report.png" --to="Documents"
```

To undo a move, check for conflicts and move the file back with your file manager.

## Settings

For the directory, the first available choice wins in this order. The `--directory` argument precedes `DOWNLOADS_CLEANUP_DIRECTORY`, then local settings and the built-in default. Setup saves your first selection. Edit the file to change it later.

| Key | Default | Purpose |
|---|---|---|
| version | 1 | Identifies the schema |
| directory | Downloads under your home directory | Selects the source |
| folders | Documents, Pictures and others | Maps categories to existing folders |
| patterns | *report* and others | Selects the first matching file pattern |
| extensions | png, csv and others | Provides fallback categories |

## Update

Run `git pull --ff-only` or extract the new ZIP in a fresh directory. For Claude Code, refresh the marketplace and update the plugin. New keys inherit defaults at runtime. Your local file stays outside the repository and is never rewritten. Set up each new machine once.

## FAQ

**Will it touch nested files?** It skips hidden items, links and nested files, except for reading a same-name destination to compare contents.

**Does the demo move files?** Both the demo and preview only print a plan. Review short notes and installers manually.

## Troubleshoot

- For missing folder, compare your folder names with the folders map.
- Duplicate means identical contents. Conflict means another entry occupies the destination. Both stay in place.
- For a path error, check the directory. Set the tool variable again in a new terminal.
- If a move fails, check both locations. Use a file manager on disks without hard links.

See [contributing](CONTRIBUTING.md), [security](SECURITY.md) and the [MIT license](LICENSE).
