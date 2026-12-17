# Igor — design

## Intent

Igor is a new Discord lurker bot for RadioSpiral, separate from Spud. He's tied to
the Outer Limits channel and he's weird. He's built from Spud's codebase: he lurks
everywhere, and when someone addresses him he answers with a random line from his
response files. Every letter is then randomly capitalized, lIkE tHiS.

## Goals

- Igor answers when someone says his name (`BOT_NAME` in `.env`, default `igor`),
  @-mentions him, or DMs him. This works in every channel, the same as Spud.
- Categories: greeting, goodnight, thanks, and snark as the catch-all, matched the
  same way Spud does it (same regexes and priority order).
- A category whose response file is empty falls back to snark, so Igor always
  answers in character. Today only snark has content.
- Every reply goes through `weirdcase()`.

## Non-goals

- Oblique Strategies. They're Spud's thing. The category, the matcher and the tests
  are removed, and `strategies.yml` has already been deleted.
- Any change to Spud, or to the untracked `spud-snarking/` folder.
- A shared engine for multiple bots.

## Approaches considered

1. **Reshape this repo in place into Igor.** Chosen. The repo is already a copy of
   Spud, so this is the smallest change.
2. A shared engine with per-bot config. Tidier, but it means rebuilding Spud too.
3. Spud and Igor side by side in one repo. Tangles two personalities together.

## Response file format

Plain text, one response per line: `data/greetings.txt`, `goodnight.txt`,
`thanks.txt`, `snark.txt`.

- Blank lines are skipped, and so are lines whose first non-space character is `#`.
- The loader strips surrounding whitespace and reads the file as UTF-8, because the
  data contains curly quotes, ellipses and en dashes.
- An empty file, or a file that's all comments, gives an empty pool.
- A missing file is an error at startup, the same as Spud today.
- PyYAML is no longer needed and comes out of `requirements.txt`.

The current `data/*.yml` files (snark content plus three empty files) are renamed to `.txt`.

## weirdcase()

- Each **lowercase** letter is uppercased with about 50% probability.
- Letters that are **already uppercase in the data stay uppercase**, so emphasis
  like "NEVER" and "HELL" survives.
- Non-letters are unchanged.
- Discord tokens pass through untouched: user, role and channel mentions (`<@123>`,
  `<@!123>`, `<@&123>`, `<#123>`), custom emoji (`<:name:id>`, `<a:name:id>`),
  `:shortcode:` emoji, and URLs.
- It takes an optional `random.Random` (or an injectable source of randomness)
  so tests can be deterministic.

## Renames

Logger name, module docstrings, the `on_ready` log line, the compose service name,
and the README all become Igor. The README describes Igor and the `.txt` format.
`.env.example` gains `BOT_NAME=igor`.

## Tests

- Update the handler tests: remove the oblique tests and keep the rest.
- New tests for the text loader: comments, blanks, UTF-8, an empty file, a missing file.
- New tests for `weirdcase()`: existing caps preserved, Discord tokens preserved,
  some letters flipped under a seeded RNG, non-letters unchanged.
- A test for the snark fallback when a category's pool is empty.

## Left to the builder

Where the fallback logic lives (bot.py or a small helper in responses.py), and the
exact regex for protected tokens.
