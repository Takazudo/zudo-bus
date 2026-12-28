# zudo-bus documentation authoring policy

This file is the single editorial policy for the documentation site in `doc/`. The root `CLAUDE.md` and `AGENTS.md`, `doc/CLAUDE.md` and `readme.md` point here. Keep category rules in this file only, and do not copy them into other files.

## How to read this file

- **[decision]**: decided by the project owner.
- **[fact]**: stated in existing documentation, configuration or code.
- **[hypothesis]**: an author's or AI agent's inference that the owner has not confirmed. It is not a rule yet.
- **TBD**: undecided. Do not guess a value for it. Ask the owner or leave it TBD.

## Readers and purpose

- Primary readers: people who want to order, test and mount a zudo-bus board in a Eurorack case [hypothesis].
- Secondary readers: people who review the design or change the KiCad files, with or without an AI agent [hypothesis].
- What the documentation helps them do: decide whether the board fits their case and supply, order it with the right options, test it safely, and see what is proven and what is not [hypothesis].

## Scope

- In scope: the current board revision, its order files, its evidence and its open questions [hypothesis].
- Only `overview/earlier-revisions.md` describes older revisions. Every other page describes the current one [fact].
- Out of scope: how the site, the exports and the generated records are maintained. That lives in `doc/CLAUDE.md`, `circuit/WORKFLOW.md`, `manufacturing/README.md` and `project/bus-preview/README.md` [fact].
- The hardware is untested. No page may state a result that only a real board can prove [fact].

## Entry points and reading order

- Entry points: the home page and `/docs/overview/introduction/` [hypothesis].
- Recommended reading order for a builder: introduction, order, print the legs, prepare the wires, bench acceptance, then mount. Mounting comes last because the terminals and test points face the case floor afterwards [fact].
- Design, Verification and Components are read on demand [hypothesis].

## Categories

A directory under `src/content/docs/` is a category. Its `index.mdx` is a short landing page that lists the pages below it [fact]. The owner asked for a structure that follows the zudo-doc guide [decision]. The table itself is [hypothesis].

| Category        | Contains                                                                          | Does not contain                                 | Boundary with neighbours                                                            |
| --------------- | --------------------------------------------------------------------------------- | ------------------------------------------------ | ----------------------------------------------------------------------------------- |
| `overview/`     | What the board is, the project's status, and what owners of older boards need     | Steps, design reasons, measurements              | Orients a reader and sends them on. Anything to follow or to look up goes elsewhere |
| `build/`        | What a builder does and buys: order, print, wire, mount                           | Why the design is so, or proof that it works     | "What do I do?" goes here. "Does it work?" goes to `verification/`                  |
| `design/`       | How the board works and is laid out, with reasons and the parts list              | Calculated results and test criteria             | Describes the board as drawn. `components/` holds the evidence for one part         |
| `verification/` | Calculations, automated checks, open questions and bench tests, with their limits | Ordering or mounting steps                       | Every claim about how the board performs or fits belongs here                       |
| `components/`   | Generated records for each purchased part and the rules across parts              | Anything written by hand                         | One part at a time. `design/` covers the parts working together                     |
| `assembly/`     | The interactive 3D model                                                          | Dimensions and fit results                       | Shows placement only. Dimensions go to `design/`, and fit goes to `verification/`   |
| `how-to/`       | Changing the KiCad files and libraries                                            | Steps for building a board, and site maintenance | For people who change the design. Steps for people who build it go to `build/`      |

Important exceptions (pages that differ from the pattern, and why):

- `assembly/index.mdx` holds the viewer itself instead of a page list, because it is a one-page section with a published URL [fact].
- `design/bom.md` is written by `scripts/components.py`. Change the script, never the page [fact].
- `verification/integration.md`, `power-budget.md`, `bench-acceptance.md` and `case-fit.md` are copied into each order package. See the constraint below [fact].
- `build/mounting-legs.md` holds both printing and mounting, although testing comes between them, because both need the same leg dimensions [hypothesis].

## Constraints

- **Order packages**: the four pages above are stored in a package at `source/doc/src/content/docs/overview/`. `scripts/package_paths.py` maps that path to the live one. Keep the four pages in one directory, link between them as `name.md`, and link to every other page with an absolute `https://zudo-bus.zudolab.dev/docs/...` URL. The package verifier rejects links that leave the package [fact].
- **URLs**: a page's URL follows its file path, so moving a file changes its URL. Released packages link to old URLs [fact]. When you move a published page, add a permanent redirect for it to `public/_redirects`, with and without the trailing slash, and point it at the final page. `pnpm check:site` checks that every target exists and that no source is still a page [fact].
- **Links**: link between pages with relative `.md` or `.mdx` paths, except in the four package pages [fact].
- **Page metadata**: every hand-written page has a `title`, a `description` and a `sidebar_position`, in sentence case, and no `h1` in the body [hypothesis].
- **Generated content**: `src/content/docs/components/` is generated from the reviewed records [fact].
- **Navigation**: a category needs an entry in `src/sidebars.ts` to have its own sidebar. The header holds at most six entries [fact].
- **Translation**: single locale `en` [fact].

## Adding or changing content

1. **Typo, wording, or formatting fix only**: follow the normal writing rules and stop here.
2. **Adding a page, a new reader task or topic, or changing a page's role**: answer four questions.
   1. Who can do what with this content?
   2. Does an existing page already serve that role? Search titles, descriptions, and category listings.
   3. Why this category, and is there a competing destination? Use the boundaries above.
   4. Does this addition change what the category means?
3. **Answers are clear**: place the content and report the placement reason in one line. Do not record routine placements here.
4. **Evidence of a category conflict, duplication, a new independent cluster of reader tasks, or a findability problem**: review the structure.
   - Write the concrete reader problem first.
   - Read the category map and this file, then only the related, competing, or exception pages. Say which part you surveyed.
   - Compare: add to an existing page, improve while keeping the structure, a local reorganization, or related links.
   - Keep only the options that solve the reader problem, then prefer the smaller change among them. Keeping the structure is a valid outcome. Do not decide by page count or category balance.
5. **Important goals conflict and this file does not resolve it**: ask the owner, with the concrete options and what each affects. Otherwise do not ask.

## Reorganizations

- **2026-12-28: `overview/` was split by reader need.** It held one list of thirteen pages that mixed four needs: what the board is, how to order and mount it, how it is designed, and what is proven. Wiring advice needed for a build sat in `inbox/` under "Design notes", and `learning/` held only links. The pages moved to `build/`, `design/` and `verification/`. `inbox/` and `learning/` were removed, and every old URL redirects [fact].

## Maintaining this policy

- Record category meaning, important exceptions, and the reasons for reorganizations that actually happened. Label each entry [decision], [fact], or [hypothesis].
- Do not turn a [hypothesis] into a rule until the owner confirms it, and do not reorganize the same category again without new evidence.
- When you move a category or this file, update the references in `CLAUDE.md`, `AGENTS.md`, `doc/CLAUDE.md` and `readme.md` in the same change.

Background reading, optional: [Maintaining documentation structure](https://github.com/zudolab/zudo-doc/blob/main/src/content/docs/guides/maintaining-documentation-structure.mdx) in zudo-doc.
