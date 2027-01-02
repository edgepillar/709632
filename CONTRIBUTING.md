# Contributing

Corrections, theories and better words are welcome. This is an independent community project, not an official
Zenon Network site.

## Do you know how the drawing was made?

That is the one thing nobody has found out: which program, which picture, and why four characters differ. A yes, a file
name or a screenshot is enough, and you don't need to say who you are:
[issue 5](https://github.com/edgepillar/709632/issues/5), or read [the question](https://709632.com/#open) first.

## Without code

Use a form: [a theory](https://github.com/edgepillar/709632/issues/new?template=theory.yml),
[a correction](https://github.com/edgepillar/709632/issues/new?template=correction.yml) or
[a problem with the page](https://github.com/edgepillar/709632/issues/new?template=problem.yml). A theory needs a way to
check it. [The notes](https://709632.com/notes#what-was-searched) list what has been tried, so nobody has to repeat it.

## With a pull request

1. Edit `src/template.html` for the page, or `docs/PUZZLE.md` for the notes. Never edit `public/`, the next build overwrites it.
2. Run `python3 scripts/build.py`. It needs nothing but Python and writes `public/`. Commit both.
3. Run `python3 tests/test_site.py` if you can (the README says what it needs). If you can't, open the pull request
   anyway: GitHub runs it once somebody has looked at the changes.

What decides whether a change goes in:

- Every claim has a source, or a way to repeat it. The page's five labels follow the evidence, not the hope.
- Plain English, short sentences, no filler. A button says what it does.
- No guesses about who made the puzzle, and no names of private people.
- No libraries, and nothing loaded from other sites. The page has to work offline and in old browsers.
- The first screen keeps saying that the puzzle is solved and the prize is gone.

By contributing you agree that your part is published under the [MIT license](LICENSE) like the rest.
