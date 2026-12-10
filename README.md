# GitHub Stats

Two cards for my GitHub profile, rebuilt every day by GitHub Actions. They count private repositories and repositories I have contributed to, not only public ones, and switch between GitHub's light and dark themes.

<a href="https://github.com/exfeen/github-stats">
<img src="https://github.com/exfeen/github-stats/blob/master/generated/overview.svg#gh-dark-mode-only" />
<img src="https://github.com/exfeen/github-stats/blob/master/generated/languages.svg#gh-dark-mode-only" />
<img src="https://github.com/exfeen/github-stats/blob/master/generated/overview.svg#gh-light-mode-only" />
<img src="https://github.com/exfeen/github-stats/blob/master/generated/languages.svg#gh-light-mode-only" />
</a>

## What the cards show

**Statistics:** all-time contributions, lines of code changed, repository views in the past two weeks, repositories with contributions, all-time commits, pull requests, code reviews, repositories owned (public and private), followers and the date the account was created.

**Languages:** each repository counts once, under its main language. Programming languages come first; markup, style and document languages (HTML, CSS, Blade, MDX and similar) have their own section below. Percentages are shares of the repositories in each section.

## How it works

`.github/workflows/main.yml` runs every day at 00:05 UTC, on every push and on demand. It runs `generate_images.py`, which reads the numbers from the GitHub GraphQL and REST APIs (`github_stats.py`), fills in the templates in `templates/` and commits the results to `generated/`.

## Setup

1. Create a classic personal access token with the `repo` and `read:user` scopes.
2. Add it to this repository as an Actions secret named `ACCESS_TOKEN`.
3. Optional secrets: `EXCLUDED` (comma-separated `owner/repo` names to skip) and `EXCLUDED_LANGS` (comma-separated languages to skip).
4. Run the workflow from the Actions tab, or push a commit.

## License

GPL-3.0, see [LICENSE](LICENSE). This is a modified version of an open-source GPL-3.0 project.
