---
name: release-ready
description: "Get a repository ready to publish and cut a release: scan for personal details, machine paths, chat links, secrets and broken skill frontmatter, then bump the version, add the changelog entry and prepare the tag. Use before making a repository public, before a release, or when the user asks to bump, tag or cut a version."
---

# release-ready

Two stages, in order: nothing is released until the scan is clean or the user accepts what it found.

## 1. Scan

From the repository root:

```
python3 scripts/scan_public.py . --history
```

(`scripts/` is this skill's folder.) It checks tracked files for home-folder paths, email addresses (noreply and example addresses pass), AI chat links and session trailers, common secret formats and `SKILL.md` frontmatter, and with `--history` commit messages too. Add `--deny TERM` once per name, handle, employer or client the user says must not appear. The script finds known patterns only; also read changed text for private scenarios it cannot recognise.

For each finding:

- **Secret:** stop. Tell the user to revoke or rotate it first; removing it from the files does not remove it from history.
- **Allowed by design** (an author credit in a licence or manifest, a cited source): mark the line with `scan-public: ignore` only if the user agrees.
- **Anything else:** fix it in the file, or list it for the user if fixing needs their decision.
- **In commit history:** do not rewrite history yourself. Report how many commits are affected and offer the user a rewrite to run themselves.

## 2. Cut the release

1. **Find the version source.** The repository's agent files or contributing guide win. Otherwise the manifest the project ships: `package.json`, `pyproject.toml`, `Cargo.toml`, a plugin or marketplace manifest, or a `VERSION` file. In a monorepo, each package has its own.
2. **Pick the bump** from the changes since the last tag (`git describe --tags --abbrev=0`, then `git log --oneline <tag>..HEAD`), by [semantic versioning](https://semver.org): breaking change → major, new feature → minor, fix only → patch. Below 1.0.0, a breaking change bumps minor. State the choice and reason in one line.
3. **Changelog.** Add one line per user-facing change under today's date, in the file's existing format (usually [Keep a Changelog](https://keepachangelog.com): Added, Changed, Fixed, Removed). Do not list internal refactors unless the user wants them.
4. **Commit** the bump and changelog on a branch named for the release, following the repository's commit rules.
5. **Tag** only on a green commit on the default branch, after merge, and only when the user asks. Use the repository's tag format (`v<version>`, or `<package>-v<version>` in a monorepo) as an annotated tag whose message is the changelog lines. Push the tag only with the user's go-ahead: pushing a tag can trigger release workflows. Where the github-best-practices skill is installed, its release rules win.

## Report

Scan result (findings fixed, findings left with reason), the version change and why, the changelog lines added, and the exact tag command still to run if it was not run.
