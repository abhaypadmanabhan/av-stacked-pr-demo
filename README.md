# av-stacked-pr-demo

A tiny changelog tool (Python stdlib only), built as **three stacked pull requests** with the open-source [`av` CLI](https://github.com/aviator-co/av). The point of the repo is the stack, not the tool.

## The stack

```
main
 └─ changelog-parser   PR #1  parse CHANGELOG.md into releases
     └─ changelog-cli  PR #2  `changelog check`: validate versions, dates, duplicates
         └─ release-notes  PR #3  `changelog notes`: print release notes for one version
```

Each PR targets the branch below it, so each diff is small and reviewable on its own: #2 only shows the CLI, #3 only shows `notes`. Open the PRs in order, bottom to top.

## Try it

```sh
python3 -m unittest -q                 # 13 tests
python3 -m changelog check             # validate CHANGELOG.md
python3 -m changelog notes 1.1.0       # markdown release notes for one version
```

## How the stack was made with `av`

Free plan only: the open-source CLI and a normal GitHub login. No Aviator GitHub App, no trial, no Aviator workspace or API token.

```sh
brew install aviator-co/tap/av
av init                                          # once per clone
av commit -A -m "Add changelog parser" --branch-name changelog-parser
av pr --title "1/3 ..." --body -                 # PR #1 targets main
av branch changelog-cli                          # new branch stacked on the current one
av commit -A -m "Add changelog check command"
av pr --title "2/3 ..." --body -                 # PR #2 targets changelog-parser
av branch release-notes
av commit -A -m "Add changelog notes command"
av pr --title "3/3 ..." --body -                 # PR #3 targets changelog-cli
av tree                                          # see the whole chain and PR links
```

`--title` and `--body` keep `av pr` non-interactive.

### Restack

After the stack existed, the bottom branch changed (`Parser: accept * bullets as well as -`). `av commit` on `changelog-parser` rebased the two branches above it automatically, and `av pr --all` pushed all three. The PR chain stayed intact.

### When the bottom PR merges

`av sync` fetches `main`, deletes the merged branch and rebases the rest onto `main`, so the next PR retargets `main`. It asks for confirmation through a menu, so run it in a terminal. This repo leaves the stack open on purpose.

## Layout

```
changelog/parser.py   Release dataclass and parse()
changelog/cli.py      check, notes
tests/                unittest, one file per slice
CHANGELOG.md          sample input used by the commands above
```
