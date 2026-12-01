## Summary
<!-- What does this change and why? Link the issue if there is one (e.g. "Closes #12"). -->

## Checks run
- [ ] `uv run pytest`
- [ ] `uv run ruff check . && uv run ruff format --check . && uv run mypy src`
- [ ] `uv run pre-commit run --all-files`
- [ ] `cd web && npm run lint && npm run build` (if the web demo changed)
- [ ] Byte check (if anything that produces results changed; see the README)
- [ ] Docs, CHANGELOG ("Unreleased") or an ADR updated where needed

## Privacy
- [ ] No data, patient IDs, trained models or screenshots are added.
- [ ] No personal information (names, email addresses, home paths, hostnames, device or
      account details) in the files, commit messages, this title, this description or the
      branch name.
- [ ] Commits use Conventional Commits, `+0000` dates and no AI co-author trailers.
