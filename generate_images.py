#!/usr/bin/python3

import asyncio
import os
import re

import aiohttp

from github_stats import Stats


################################################################################
# Helper Functions
################################################################################


def generate_output_folder() -> None:
    """
    Create the output folder if it does not already exist
    """
    if not os.path.isdir("generated"):
        os.mkdir("generated")


################################################################################
# Individual Image Generation Functions
################################################################################


async def generate_overview(s: Stats) -> None:
    """
    Generate an SVG badge with summary statistics
    :param s: Represents user's GitHub statistics
    """
    with open("templates/overview.svg", "r") as f:
        output = f.read()

    output = re.sub("{{ name }}", await s.name, output)
    output = re.sub("{{ stars }}", f"{await s.stargazers:,}", output)
    output = re.sub("{{ forks }}", f"{await s.forks:,}", output)
    output = re.sub("{{ contributions }}", f"{await s.total_contributions:,}", output)
    changed = (await s.lines_changed)[0] + (await s.lines_changed)[1]
    output = re.sub("{{ lines_changed }}", f"{changed:,}", output)
    output = re.sub("{{ views }}", f"{await s.views:,}", output)
    output = re.sub("{{ repos }}", f"{len(await s.repos):,}", output)
    output = re.sub("{{ commits }}", f"{await s.total_commits:,}", output)
    output = re.sub("{{ pull_requests }}", f"{await s.pull_requests:,}", output)
    output = re.sub("{{ reviews }}", f"{await s.total_reviews:,}", output)
    output = re.sub("{{ repos_owned }}", f"{await s.repos_owned:,}", output)
    output = re.sub("{{ public_repos }}", f"{await s.public_repos:,}", output)
    output = re.sub("{{ private_repos }}", f"{await s.private_repos:,}", output)
    output = re.sub("{{ followers }}", f"{await s.followers:,}", output)
    output = re.sub("{{ member_since }}", await s.member_since, output)

    generate_output_folder()
    with open("generated/overview.svg", "w") as f:
        f.write(output)


# Markup, style, template and document languages get their own section after
# the programming languages.
MARKUP_LANGUAGES = {
    "html", "css", "scss", "sass", "less", "stylus", "postcss", "blade", "mdx",
    "markdown", "handlebars", "ejs", "pug", "twig", "liquid", "nunjucks",
    "jinja", "smarty", "mustache", "xslt", "tex", "restructuredtext",
    "asciidoc", "svg",
}


def language_section(title: str, langs: list, start_delay: int) -> str:
    """
    One section of the languages card: a heading, a bar and the list, with
    each language's share of the repos in that section.
    :param langs: (name, repo count, color) sorted by repo count
    """
    total = sum(count for _, count, _ in langs)
    progress = ""
    lang_list = ""
    delay_between = 150
    for i, (lang, count, color) in enumerate(langs):
        color = color if color is not None else "#000000"
        share = 100 * count / total
        progress += (
            f'<span style="background-color: {color};'
            f'width: {share:0.3f}%;" '
            f'class="progress-item"></span>'
        )
        lang_list += f"""
<li style="animation-delay: {start_delay + i * delay_between}ms;">
<svg xmlns="http://www.w3.org/2000/svg" class="octicon" style="fill:{color};"
viewBox="0 0 16 16" version="1.1" width="16" height="16"><path
fill-rule="evenodd" d="M8 4a4 4 0 100 8 4 4 0 000-8z"></path></svg>
<span class="lang">{lang}</span>
<span class="percent">{share:0.1f}%</span>
</li>
"""
    plural = "repo" if total == 1 else "repos"
    return f"""
<h3>{title} · {total} {plural}</h3>
<div>
<span class="progress">
{progress}
</span>
</div>
<ul>
{lang_list}
</ul>
"""


async def generate_languages(s: Stats) -> None:
    """
    Generate an SVG badge of the languages used, counted by each repo's main
    language: programming languages first, then markup, styles and docs
    :param s: Represents user's GitHub statistics
    """
    with open("templates/languages.svg", "r") as f:
        output = f.read()

    langs = sorted(
        (
            (name, data.get("repos", 0), data.get("color"))
            for name, data in (await s.main_languages).items()
            if data.get("repos", 0) > 0
        ),
        key=lambda t: (-t[1], t[0].lower()),
    )
    programming = [t for t in langs if t[0].lower() not in MARKUP_LANGUAGES]
    markup = [t for t in langs if t[0].lower() in MARKUP_LANGUAGES]

    sections = ""
    if programming:
        sections += language_section("Programming", programming, 0)
    if markup:
        sections += language_section(
            "Markup, styles &amp; docs", markup, 150 * len(programming)
        )

    # The list is two columns; size the card to its content.
    rows = sum((len(group) + 1) // 2 for group in (programming, markup) if group)
    groups = sum(1 for group in (programming, markup) if group)
    height = 70 + groups * 58 + rows * 21

    output = re.sub(r"{{ name }}", await s.name, output)
    output = re.sub(r"{{ sections }}", sections, output)
    output = re.sub(r"{{ height }}", str(height), output)
    output = re.sub(r"{{ inner_height }}", str(height - 34), output)

    generate_output_folder()
    with open("generated/languages.svg", "w") as f:
        f.write(output)


################################################################################
# Main Function
################################################################################


async def main() -> None:
    """
    Generate all badges
    """
    access_token = os.getenv("ACCESS_TOKEN")
    if not access_token:
        # access_token = os.getenv("GITHUB_TOKEN")
        raise Exception("A personal access token is required to proceed!")
    user = os.getenv("GITHUB_ACTOR")
    if user is None:
        raise RuntimeError("Environment variable GITHUB_ACTOR must be set.")
    exclude_repos = os.getenv("EXCLUDED")
    excluded_repos = (
        {x.strip() for x in exclude_repos.split(",")} if exclude_repos else None
    )
    exclude_langs = os.getenv("EXCLUDED_LANGS")
    excluded_langs = (
        {x.strip() for x in exclude_langs.split(",")} if exclude_langs else None
    )
    # Convert a truthy value to a Boolean
    raw_ignore_forked_repos = os.getenv("EXCLUDE_FORKED_REPOS")
    ignore_forked_repos = (
        not not raw_ignore_forked_repos
        and raw_ignore_forked_repos.strip().lower() != "false"
    )
    async with aiohttp.ClientSession() as session:
        s = Stats(
            user,
            access_token,
            session,
            exclude_repos=excluded_repos,
            exclude_langs=excluded_langs,
            ignore_forked_repos=ignore_forked_repos,
        )
        await asyncio.gather(generate_languages(s), generate_overview(s))


if __name__ == "__main__":
    asyncio.run(main())
