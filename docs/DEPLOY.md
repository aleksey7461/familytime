# Deploy through GitHub

Keep the GitHub repository private. Older commits include the household database and configuration. Removing files from the current version leaves older copies in history. See [GitHub's cleanup guide](https://docs.github.com/en/authentication/keeping-your-account-and-data-secure/removing-sensitive-data-from-a-repository). Change the parent password on the server and anywhere else you reused it.

## 1. Push from the development PC

After committing your changes, run this from the development copy.

```bash
git status -sb
git push -u origin main
```

The first push sets GitHub's `origin/main` as the upstream. Use `git push` for later commits. If Git rejects a push, inspect the remote changes before proceeding. Avoid force-pushing.

## 2. Move an existing Ubuntu installation to GitHub once

**Skip this section if you already completed this migration.** The old server checkout tracked live files. Pulling the commit that removes them could delete the server's database or configuration. Use a fresh clone and keep the original directory as a private backup. A new installation without existing data can clone the project and run `bash setup.sh` instead.

Sign in to Ubuntu as the usual Familytime owner. Start inside the current Familytime folder containing `compose.yaml`, `.env` and `data/family.db`. Check the path with `pwd`. The commands below assume a standard Compose installation with a writable parent directory. Git must have read access to the private repository.

```bash
(
  set -eu
  umask 077
  test -f compose.yaml && test -f .env && test -s data/family.db || exit 1
  live=$(pwd -P)
  staging=$(mktemp -d "../familytime-migration.XXXXXXXX")
  staging=$(cd "$staging" && pwd -P)
  git clone --depth 1 --branch main https://github.com/aleksey7461/familytime.git "$staging/new"
  if test -e "$staging/new/data" || test -e "$staging/new/.env"; then
    echo "Stop. Push the commit that untracks the database first."
    exit 1
  fi
  echo "Backup location is $staging/backup"
  docker compose stop dashboard
  trap 'cd "$live" && docker compose start dashboard' EXIT
  cp -a .env data "$staging/new/"
  cd "$staging"
  mv "$live" backup
  trap 'mv backup "$live" && cd "$live" && docker compose start dashboard' EXIT
  mv new "$live"
  trap - EXIT
  cd "$live"
  docker compose up -d --build --force-recreate
  docker compose ps
  bash make-client.sh
) && cd "$PWD"
```

Check the dashboard shows the paired PC and its history. Retain the backup securely. If the rebuild fails after the switch, the original project and database are in the printed backup directory. Fix the build before restarting or stop the new dashboard and restore the backup to the original path.

Change the parent password. This also signs out existing dashboard sessions.

```bash
docker compose run --rm --no-deps dashboard python -m server.admin
```

## 3. Deploy later updates on Ubuntu

After pushing a new commit from the development PC, run these commands inside the migrated installation. Back up the database before deploying, as described in the [operations guide](../README.md#operations-and-recovery).

```bash
git pull --ff-only origin main &&
docker compose up -d --build &&
docker compose ps &&
bash make-client.sh
```

## 4. Update Windows when agent code changes

Transfer the newly generated `windows-client.zip` from Ubuntu to the parent account on Windows and extract it. From the extracted folder in an elevated PowerShell, run the [Windows updater](WINDOWS.md#update).

```powershell
powershell.exe -NoProfile -ExecutionPolicy Bypass -File .\windows\Install.ps1 -Update
```

This step is required for the video and game time fix. Future website list edits sync automatically.
