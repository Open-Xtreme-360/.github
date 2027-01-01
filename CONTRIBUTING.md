# Taking part

Thank you! Everything here takes five minutes to read.

1. **For something large, open an issue first,** so that nobody works in vain.
2. **One subject for each pull request,** in a branch of yours.
3. **English, as [Conventional Commits](https://www.conventionalcommits.org):** `feat: …`, `fix: …`, `docs: …`. The pull
   request's title too, as it becomes the commit.
4. **Tests pass:** `tools/test.sh`. What you fix or add has a test, if it can run on a PC.
5. **It's fast:** within [the limits](https://github.com/Open-Xtreme-360/open-xtreme360/blob/main/docs/performance.md), measured with the
   [test kit](https://github.com/Open-Xtreme-360/open-xtreme360-testkit).
6. **It's simple:** clear names, little code, comments only for what the code can't say, and nothing unused. Texts on the
   screen are short, in English and Portuguese.

## Where it came from

Anyone can find, at any time, where each part came from, and take it out without stopping the project:

- **Sign your commits off:** `git commit -s`. It says that [you may send this code](https://developercertificate.org), under
  the project's license. A nickname is fine.
- **Every source file says its license** in an `SPDX-License-Identifier` line.
- **Code adapted from elsewhere says so** in the file, as `Origin: https://… (License)`, and in `THIRD_PARTY_NOTICES.md`.
  What is someone else's as it is goes in `third_party`. Keep it in a commit of its own.
- **Written with an AI's help?** Say so in the pull request. You answer for it as for what you typed.

[`tools/origins.py`](tools/origins.py) checks it in each pull request. It also counts what is whose (`report`), looks for code
equal to another project's (`compare`), and lists what someone sent (`who`).

**If a part can't stay,** open an issue. It's found with `who` or `Origin`, taken out in a commit, and written again by someone
who hasn't seen the original. Until then, that part is off, not the project.

## Not accepted

- Anything from the official development kit (XDK), its leaked copies or its system files
- Games, ROMs, BIOS files, or addresses to get them. Tests use free games only
- Anything that gets around a protection, or makes an online service, a store or a shared library of games
- Names of commercial games or the console maker's brand, in texts, pictures, tests or examples
- Private or leaked code, or any you can't say the origin of
- Code whose license doesn't allow it here: GPL-3.0 and compatible ones, credited in `THIRD_PARTY_NOTICES.md`
- Names, addresses, passwords or console keys, in files, pictures or logs
