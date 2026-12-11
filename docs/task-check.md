# Task checks

A **task** is one thread of a film's making (what a person directed, over several steps, until they called it right:
the blender-film-write-tasks skill), cut out so that another agent can be asked to do it again: the scene as it was
before (`start.blend`), an instruction that says what is wrong or wanted, the scene the person accepted
(`reference.blend`), and a list of scoring points (**items**). `tools/task-check.py` proves a task on its own
two scenes and scores any other scene against it.

```
python3 tools/task-check.py spans <film>             # every step with the direction it served, and the runs between saved scenes (SPANS.md)
python3 tools/task-check.py threads <film>           # the film's task threads: directions, steps, plan, verdict
python3 tools/task-check.py snapshot <film> <name> --start <step> --reference <step>   # the two scenes, from step checkpoints
python3 tools/task-check.py validate <task>          # the task file alone
python3 tools/task-check.py check <task>             # measure both scenes: VALID / INVALID / NEEDS JUDGE; writes CARD.md
python3 tools/task-check.py grade <task> <scene.blend> --out <dir>    # reward 0..1 for another scene
python3 tools/task-check.py grade <task> <scene.blend> --out <dir> --only R05   # read that check alone (a ladder step): reading.json, no reward
python3 tools/task-check.py regrade <task>           # every clip the person answered about again: only where a check and their answer on its thing disagree
python3 tools/task-check.py split <task> --out <dir> # the solver's half: the instruction and start.blend
python3 tools/task_check/probe_tests/run.py          # the checker's own test, on scenes it builds itself
```

**Blind builds.** `solve <task> --nudge "<one line>" [--kind method|reading|unsaid] [--limit 900]` runs the same
fresh headless agent as `solve`, with the instruction, the start and that one line, told to make one pass. It
needs no proved task and grades nothing. Kept in `<task>/builds/<time>-<kind>/` (`prompt.md`, `record.jsonl`,
`outside.json`, `scene.blend`, `run.json` with the nudge). A build is material to show the person and to try
checks on; `run.json` marks it as not counting as a solver run.

**The bundle.** `bundle <task>` writes `tasks/<slug>/<task name>.bundle.zip` with `harbor/` (both Harbor folders,
made by `harbor`), `task/` (the task folder), `film/` (the film's task files), `session/<id>/` (the rows of the
film's recording for every session that named the task folder, and that agent's transcript files where they are
still on the machine) and `MANIFEST.json`. Rendered pictures and clips are left out except those under `ask/` and each scene's `card.png`; so are caches and earlier bundles. It needs Blender
and no Docker. Exit code 2 when the Harbor folders could not be made or the solution script does not solve the task.

**The reference is proved again before anything is graded.** `check` writes `check/REFERENCE.md` (every check and
part: its reading on the start and on the reference, its pass mark, met or not) and stores a stamp of what the
proof rests on: the checks, the pass marks, the weights, the measures' code and the two scenes. `grade`, `regrade`
and `harbor` compare that stamp first. When it differs they run `check` again (only changed readings are read in
Blender; a judge's earlier answers are kept) and stop with the list of what is wrong when the reference no longer
meets every check or the untouched start meets one. Nothing is graded by a task that does not prove.

**Tidy.** `tidy <task>` is for a task that has been handed over (its bundle exists beside it; otherwise it
stops). It lists, by folder, the still pictures (`.png`, `.jpg`, `.jpeg`, `.exr`), `.blend1` backups and Python
caches in the task folder, and with `--delete` removes them and records what went in `tidy.json` and
`changes.md`. Kept: everything under `ask/`, each scene's `card.png`, viewers' sheets (`sheet*.png`,
`statements/`), every scene, clip, reading, grade, answer and record. A later `check`, `grade` or `regrade` still
works from the saved readings and renders again only what it has to.

**Whole-film tasks.** `"kind": "whole_film"` is a task for the entire film from its empty scene. `validate`
refuses one while another task of the same film (a folder beside it with a `task.json`) has no bundle. A task
may list files under `"inputs"` (paths inside the task folder, by convention `inputs/`): `solve` copies them to
`reference/` beside the solver's scene and names them in its prompt, `harbor` puts them in
`/app/input/reference/` and names them in `instruction.md`, and `bundle` and `tidy` keep them. `"script_seconds"`
sets how long the solver's script may run (600 when absent).

**Points before the floor.** `grade` prints, and `grade.json` and `examples/REGRADE.md` carry, the points a result
earned before the score is floored at 0 (`points`, `positive_total`): the positive weight met less the weight of
the errors that happened.

**Rules on how checks are built.** `validate` warns about a positive check with more than three parts, and about
one whose parts read different measures (different files under `measures/`, or different probes): every part
must pass, so a check that mixes properties is lost on any one of them. `regrade` lists, under "Checks often lost
by one part", each check that at least two results, and at least half of those that missed it, missed by a
single part, with the part. No part of a
positive check may be met by the untouched start: such a part cannot earn anything and can only lose the whole
check, so `check` says INVALID and names the part. Make it an error check.

**Built another way.** `otherways <task>` asks whether any check cares how a thing was made. `--lint` reads the
measure code for lines that read the base mesh as stored, pick objects by kind, read a material's nodes or settings,
or look for a name the brief does not give (the names in backticks in the instruction); a line is answered with a
comment `# built-any-way: <why>`. Without `--lint` it also makes copies of `reference.blend` with every other name
changed, everything put under one moved and turned empty, and each plain mesh's shape moved into a modifier; renders
the frames of the task's stills for each; keeps the ways whose stills match the reference's; stacks those into
`otherways/another_way.blend` and grades it (`--no-grade` to skip). `otherways/OTHERWAYS.md` lists the lines, the ways
and any check that answers differently. On a whole-film task `ready` waits for it.

**Audit.** `audit <task>` copies what the solver gets into `audit/1_what_the_builder_gets/` and the checks, marks
and measure code into `audit/2_grader/`, and starts one fresh agent there that may only read (Codex from Claude Code,
Claude from Codex, or `--agent`). It reads the first folder blind, then the second, and writes `audit/REPORT.md`.
`--prepare` makes the folders and `PROMPT.md` only. Nothing is run, so every line of the report is a claim to test.

**An early solver run.** `solve <task> --early` makes the attempt before the task is ready and does not grade it:
`run.json` gets `"early": true` and `"given"`, a hash of the instruction, the start scene, the pictures handed over,
the form of the answer and the script's time limit. `solve <task> --grade <run folder>` grades it once `ready` says
READY, and refuses (the run does not count) if that hash no longer matches.

**Ready.** `ready <task>` lists what a real solver run and an export still wait for, and `solve` (without `--nudge`)
and `harbor` stop with that list. A task is ready when: every positive check has a ladder the person answered
(`selftest/ladders/<check>/answers.json`, as `tools/ask-page.py` saves it: a cut-off, or an older row with every
step marked; "I can't see a difference", "all of them" and "none of them" do not count: the row is rebuilt or
extended); viewers could put its steps in order
(`selftest/ladders/<check>/order.json` with `"ordered": true`); that ladder is
listed in `selftest/ladders/<check>/steps.json` (example names in order, three or more, each graded under
`examples/_grade/`, with `--only <check>` at least), every part of the check reads differently somewhere along
it, the check's answer changes along it, the two steps either side of that change are graded in full, and no
other check is lost on the one the check accepts (the one it turns down may be turned down by others too); every error
check has fired on something made to trip it (`selftest/keep/<check>/grade/grade.json`, where the error fires and
every positive check is still met, or any judged clip in `examples/_grade/`); and `examples/regrade.json` was made
on the task as it stands (it stores the proof's stamp) with no check disagreeing with the person on its thing; and
the three tests of where the points sit pass (`tools/task_check/share.py`, read by `regrade` from the readings each
blind build's and solver result's last grade saved, without starting Blender; an attempt graded on older checks is
left out until it is graded again; written at the end of `examples/REGRADE.md`): the checks the brief answers outright
(`"stated": true`, which every positive check of a whole-film task says or denies) carry at most 15% of the
positive points; the checks every attempt meets carry at most 25% (three attempts or more; a whole-film task needs
three); and no three checks give the same answer as one another on every one of five or more attempts, two meeting
them and two not, unless each says why it is its own thing (`"apart": "<why>"`). So
any change to a check, a pass mark, a measure or a scene makes the task not ready until `regrade` is run again.
Exit code 0 when ready, 4 when not.

**Saved readings.** `check`, `grade` and `regrade` keep each reading in `readings.json` beside the pictures, with a
stamp made from the scene file (size and time), the query, the start's object names and the code that reads it
(`tools/blender/task_probe.py`; for a measure of the task's own, its file, every file in a subfolder of `measures/`
and any other measure file it names). A reading whose stamp is unchanged is not read again, and when none changed
Blender is not started. A reading that ended in an error is always read again. `--fresh` reads everything.
`regrade` compares each check with the person's answer on that check's thing (`"things": {"R02": "has" | "lacks"}`
on the example's line); a line with only an overall `"verdict"` is listed apart as a record and never counts as a
disagreement. It grades every example with an answer into `examples/_grade/<name>/` and every `solver_runs/*/scene.blend`
into its `grade/`, and writes `examples/REGRADE.md`: the disagreements first (accepted and failing a check or not
solved; turned down and solved; turned down for a check, by `"fails"`, that passes), then every clip. Exit code 4
when there is a disagreement.

A task is a folder beside the films, never inside one (`<BFF_ROOT>/tasks/<film slug>/<task name>/`): `task.json`,
`start.blend`, `reference.blend`, then `check/` (measurements, pictures, `result.json`) and `CARD.md` once checked.
`task.json` also names its thread (`"thread": {"slug": .., "directions": [row ids]}`), its `difficulty` (`medium` or
`hard`) and, optionally, the frame and camera of the card's two pictures (`"card": {"frame": .., "camera": ..}`). The two scenes are the truth of the task: they are stored, not rebuilt.

## Rules of a task

1. **Outcomes, not implementations.** An item measures what the scene is like, never how it was made. A different
   solution that is as good earns the same. _(why: the solver is free to choose its route)_
2. **Only names the solver knows.** An item may select an object by name only when that object is in the start
   scene or the instruction gives the name. Anything else is selected by what it is (`type`, `new`, `near`) or by
   shot number. The checker refuses a name that only the reference has.
3. **The untouched start earns 0.** Every positive item fails on `start.blend`, and no negative item is tripped.
4. **The reference solves it.** Every positive item is fully met on `reference.blend` and no negative item is
   tripped. An item that measures nothing on the reference makes the task INVALID.
5. **One item, one thing.** No item counts something another item already counts, and no item gives points and
   takes points for the same thing.
6. **Nothing hidden.** Every item follows from the instruction: word for word (`Explicit`) or as a consequence
   nobody could dispute (`Implicit`). A preference the instruction does not state is not scored.
7. **Measure first, and never ask a judge about taste.** A judge item asks one plain fact about what a picture shows, a
   fact two people would answer the same way ("is there a cup on the table", "is the face visible"). It never asks
   whether something is good, balanced, appealing, intentional or well made: taste is scored only by measurements that
   were tested against people's own judgements, or it is left to a person. What decides the task (the +10 items) is
   measured. **No more than 20% of a task's score rests on a judge** (owner's rule): the weights of its judge items,
   positive and negative together, add up to at most a fifth of its positive weight, or the task is INVALID.
8. **Never ease a check to make it pass.** If the reference fails an item, the item or the task is wrong: fix that.

## task.json (`film-task/1`)

```json
{"schema": "film-task/1", "name": "cup-on-the-table", "title": "The cup hovers and reads as grey",
 "phase": "look", "kind": "correction", "difficulty": "easy",
 "seed": {"film": "<slug>", "start": 31, "reference": 36},
 "instruction": "The cup hovers above the table. It should stand on the table top. ...",
 "items": [ ... ]}
```

`phase`: `layout`, `look`, `motion_light`, `final` (the review the correction came from). `kind`: `correction`,
`bug_fix`, `feature`, `change`. `seed.start` / `seed.reference`: the steps the scenes were taken at. The
instruction describes what is seen and what is wanted, as a reviewer would; it names no cause and no method.

### An item

```json
{"id": "R01", "description": "The cup stands on the table top: neither hovering nor sunk in.",
 "dimension": "staging", "criterion_type": "Objective", "criterion_necessity": "Explicit",
 "type": "binary", "weight": 10, "required": true,
 "measure": {"probe": "object", "select": "Cup", "frame": 1, "field": "gap_below", "abs": true},
 "expect": {"op": "<=", "value": 0.02}}
```

| Field | Values |
|---|---|
| `id` | `R01`, `R02`, ... kept through revisions |
| `description` | one sentence: the thing judged, the condition, the expected result |
| `dimension` | `completeness`, `requirement_alignment`, `staging`, `modelling`, `materials`, `lighting`, `motion`, `render_quality`, `engineering` |
| `criterion_type` | `Objective` (measured) or `Subjective` (judged from pictures) |
| `criterion_necessity` | `Explicit` (the instruction says it) or `Implicit` (it must follow from it) |
| `type` | `binary` (0 or 1) or `gradient` (0, 0.25, 0.5, 0.75, 1) |
| `weight` | `10` decides the task, `7` important, `3` finish; `-3`, `-7`, `-10` an error of that size |
| `required` | kept for older task files; no longer used: a task is solved by its score |

A task has at least two `+10` items, at least three required positive items that are measured, and at least one
negative item; the negative weights add up to less than half the positive ones.

**A positive item** says what must be there. **A negative item** describes an error, and its `expect` is true
when the error has happened: what was right and is now broken ("the lamp was moved": `{"op": "changed"}`), or a
fault the fix tends to bring with it.

`measure`: a `probe`, its parameters, then how the rows become one value: `where` (keep rows whose fields equal
these), `field` (a dotted path, `loc.2` is z), `agg` (`first`, `last`, `count`, `any`, `all`, `share`, `distinct`,
`min`, `max`, `sum`, `mean`, `median`, `range`, `delta`), `abs`.

`expect`: `op` is `>=`, `<=`, `>`, `<`, `==`, `!=` (with `tol`), `between`, `in`, `contains`, `true`, `false`,
`changed`, `unchanged` (against the start, with `tol`; positions compare as a whole). The number compared against is
`value`, or `calibrate: 0.5` (half-way from the start's value to the reference's), or `start_plus`, or
`start_times`. A gradient item has `{"gradient": {"from": "start", "to": "reference"}}` (or numbers): how far the
value has come, rounded down to a level.

**An item with several parts.** A check that needs more than one reading has `parts` in place of `measure` and
`expect`: `"parts": [{"measure": {..}, "expect": {..}}, ..]`. Each part is measured and compared alone. A positive
item passes when every part passes. Until then its credit is the average over the parts the start scene did not
already meet (a part the start meets earns nothing by staying met, and counts as zero if the result breaks it); a negative item's error has
happened when any part says so. It is one item with one weight. `grade.json` lists each part's reading under
`parts`.

**A judge item** has `judge` in place of `measure` and `expect`: `shots` (frames to render, each with a camera by
name or `{"shot": k}`), one `question` a picture can answer, and for a gradient item the five `levels` described.
The checker renders the pictures for the start, the reference and the scene being graded; the answers come from a
file. Until they do, the verdict is NEEDS JUDGE and no `reward.json` is written.

Set `BFF_JUDGE` to a command and the checker asks it instead of waiting for a file: one JSON request per judge item on
stdin (`question`, `type`, `levels`, `pictures`), one JSON answer on stdout (`answer` 0..1, `reason`). The judge sees the
question and the pictures only. Its reasons are kept in `result.json` and `grade.json` (`judge_reasons`). A judge that
fails leaves the item waiting; it never becomes a guessed score (`tools/task_check/judge.py`).

### Selectors

`"Cup"` or `{"name": "Cup"}`; `{"glob": "Chair_*"}`; `{"type": "LIGHT"}`; `{"new": true}` (not in the start scene);
`{"near": {"point": "Table", "radius": 1.0}}` (a name or `[x, y, z]`); `{"top_level": true}`; `{"prop": "figure"}`.
Keys combine: `{"type": "MESH", "new": true, "near": {...}}` is "a new mesh near the table". An object stands for
itself and everything parented under it.

## Probes

All lengths in metres, angles in degrees. Each returns rows; `frame` or `frames` (`[1, 12]` or
`{"from": 1, "to": 24}`) says when.

| Probe | Parameters | Fields of a row |
|---|---|---|
| `object` | `select` | `loc`, `rot_deg`, `scale`, `centre`, `size`, `bottom_z`, `top_z`, `gap_below` (0 standing, positive hovering, negative sunk in), `hide_render`, `parts`, `tris`, `verts`, `materials`, `material_count`, `meshes_without_material`, `modifiers`, `animated`, `default_name`, `type`, `parent` |
| `material` | `select` | per material of the object: `base_color`, `hue_deg`, `saturation`, `value`, `roughness`, `metallic`, `alpha`, `emission_strength`, `transmission`, `*_linked` (driven by nodes: the value itself is then empty, since the number left on a plugged socket is not what is rendered; measure the picture), `nodes`, `image_textures`, `procedural_textures`, `principled`, `default_name` |
| `light` | `select`, `at` (a point or object) | `light_type`, `energy`, `color`, `loc`, `shadow`, `spot_deg`; with `at`: `distance`, `reaches` (power per square metre arriving, before shadows), `share`, `total_reaching` |
| `world` | | `color`, `strength`, `luminance`, `environment_texture`, `nodes` |
| `render` | | `engine`, `resolution_x`, `resolution_y`, `fps`, `frames`, `seconds`, `samples`, `denoise`, `view_transform`, `look`, `exposure`, `gamma`, `film_transparent`, `motion_blur`, `compositing`, `compositor_nodes`, `active_camera` |
| `shots` | | per shot: `shot`, `camera`, `frame_start`, `frame_end`, `frames` |
| `framing` | `select`, `camera` | `centre_in_frame`, `corners_in_frame`, `height`, `width` (share of the frame), `centre_x`, `centre_y`, `off_centre`, `distance`, `pitch_down_deg`, `occluded`, `lens`, `dof`, `defocus` (how wide the camera's depth of field smears a point at the middle of the object, as a share of the frame's width: 0 in focus or with depth of field off) |
| `motion` | `select`, `frames`, `camera` | per object: `displacement`, `path_length`, `peak_speed`, `mean_speed`, `largest_step`, `turn_deg`, `reversals`, `hard_start`, `hard_stop` (first / last moving step as a share of the fastest: 1 is a dead start, near 0 is eased), `largest_speed_jump`, `first_moving_frame`, `last_moving_frame`, `lowest_bottom_z`, `highest_bottom_z`, `turn_ccw_deg` (which way round it turns as the camera sees it: degrees counterclockwise in the picture, negative clockwise; `camera` as for framing) |
| `contact` | `a`, `b` | `rests_gap` (a's bottom above b's top), `over` (share of a's footprint above b), `sunk`, `box_overlap`, `box_distance`, `centre_distance` |
| `file` | | `objects`, `meshes`, `lights`, `cameras`, `materials`, `tris`, `libraries`, `images_unpacked`, `images_missing`, `images_outside`, `default_named_objects`, `meshes_without_material` |
| `screen` | `camera`, `width` | `luminance` (mean brightness of the rendered frame, 0 to 1), `dark_share`, `bright_share`. The only pixel statistic; use it calibrated or against the start |
| `picture` | `select` (the subject), `camera`, `width` | The rendered frame in numbers. Whole frame: `luminance`, `luminance_low`, `luminance_high`, `luminance_range`, `clipped_share`, `crushed_share`, `saturation`, `coloured_share`, `colourfulness`, `hue_groups`, `hue`. With `select` (the subject, found by rendering a mask of it): `in_frame`, `area_share`, `visible_share`, `centre_x`, `centre_y`, `box`, `headroom`, `footroom`, `edge_margin`, `touches_edge`, `centre_offset`, `thirds_offset`, `silhouette_fill`, `subject_luminance`, `surround_luminance`, `background_luminance`, `separation`, `subject_saturation`, `surround_saturation`, `hue_distance`, `subject_clipped_share`, `subject_crushed_share`, `highlights_on_subject`, `edge_width` (how wide the picture takes to go from the subject to what is behind it across its outline, as a share of the frame's width, whatever makes the edge soft; the middle value over the stretches of outline with enough contrast to judge, and never under about a pixel and a half of the render), `edge_judged` (the share of the outline that was judged). Positions are shares of the frame, x from the left, y from the top |
| `change` | `select` (optional: the part of the picture to read), `camera`, `frames` (a span), `width`, `max_frames` (default 16) | How the rendered picture changes between neighbouring frames, for anything that moves without its object moving (a flame, water, a screen). Reads consecutive frames from the middle of the span. `change` (mean change of a pixel's brightness, 0 to 1), `change_largest`, `change_smallest`, `change_unevenness`, `change_local` (change left once the region's overall brightness is taken out), `change_whole` (the region getting brighter and darker as one), `whole_share`, `changed_share` (share of the region that changes visibly), `two_frame_ratio` (change over two frames against one: near 1 every frame is new, near 2 the change is slow and smooth), `late_to_early` (second half of the frames against the first: dying down or growing), `brightness_range`, `still` |
| `script` | `file` (`measures/<name>.py` in the task folder), any parameters of the task's own | The task's own measuring code. The file defines `measure(q, tools)` and returns rows like any probe; `tools` gives `bpy`, `scene`, `np`, `pick`, `family`, `box`, `frames_of`, `shot_list`, `camera_of`, `render_still`, `render_mask`, `read_picture`, `hsv_of`, `mean_hue`, `edge_fields`, `pictures` and `exclude`. A task is not limited to the probes in this table: what it measures is written for it |
| `lighting` | `camera` | Where the light in the frame comes from, by geometry: 144 rays from the camera find the surfaces seen, and every shadow-casting light that reaches each one unblocked is counted. `key_light` (the one that gives most over the frame), `key_share` (its share of what the shadow-casting lights give), `key_reach` (share of the seen surfaces it reaches), `key_spread_deg` (the widest angle between the directions it arrives from at any two of them: 0 for a sun, wide for a lamp close to what it lights), `points` |

A `camera` is a name, `{"shot": k}`, or left out for the camera the timeline shows at that frame.

A query with `"sweep": ["start", "mid", "end"]` runs once per shot at those moments of it (`["span"]`: over the whole
shot); with `"each": true` it also runs once per object that has a shape, as the subject. Its rows carry `shot` and
`at`. Tasks do not use it; `moved` does.

## Which measurements a direction moved

```
python3 tools/task-check.py moved <film> [--thread <name>] [--before <step> --after <step>] [--out <dir>]
```

For every direction a person gave that steps carry, and every closed thread, it measures the scene saved just before
the work and the scene saved after it with every probe that needs no task: objects, materials, lights, world, render,
shots and the file, and per shot the framing, the motion, the lighting and the rendered picture, whole and per object. It writes
`MOVED.md` and `moved.json` to `<BFF_ROOT>/tasks/<slug>/moved/` (or `--out`): what switched (a yes/no, a named
value, a row that came or went), then the numbers that moved, by field. The film is only read.

It is how the checker grows from what people say. Read a direction's list this way:

- **a field moved that says what the person asked**: the direction can already be checked; take the threshold from
  these two scenes;
- **fields moved, none of them what the person asked**: they are side effects (the spoon was turned, so its place
  changed; the person asked that it be recognisable). A new field is needed;
- **nothing moved**: no probe reads this change at all. A new field is needed.

A field that moved is a candidate, never proof. A new field is tried the same way: add it to the probe, run `moved`
again, and it must move for the direction it was written for; then run it on other films to see what else it moves
for. A number counts as moved when it differs by more than 0.004 and by more than 2 % (a picture read at 320 pixels
is not steadier than that). `contact` is left out (every pair of objects is too many) and `screen` is inside `picture`.

## Which measurements separate the verdicts

```
python tools/task-check.py separate <task> [--width 320] [--fresh] [--shared]
```

Reads `<task>/examples/examples.jsonl`. A rejected example may carry `"fails": [<check numbers>]`, the checks its
reasons name: with an empty list it is read as accepted (it was turned down only for things nothing scores), and the
report shows the list so that its readings are taken as rejected for those checks alone. Every example with a `verdict` (`"yes"` or `"no"`) and a `.blend` beside the
list is measured with every file in the task's `measures/` folder (and, with `--shared` or when the task has none, the sweep `moved` uses), as are `start.blend` (rejected) and `reference.blend` (accepted).
For each measurement it gives the range over the accepted examples and the rejected examples that read outside it.
A measurement is a **candidate** for a scoring point when every accepted example has it, they come from at least two
bases, and at least one rejected example reads outside their range. The base named in `examples/kept_out.json` is
never read. It writes `examples/SEPARATE.md` (the candidates, then each rejected example with the candidates that
catch it; a rejected example with none is something no measurement reads yet) and `examples/separate.json`.
Measurements of an object that only one way of building it has are listed as not candidates.

## Can the checker see what a reviewer saw

```
python3 tools/task-check.py cover <film> [<notes.json>] [--step <n> | --scene <file>] [--out <dir>] [--width 320] [--fresh]
```

A reviewer's report on a released film is split into notes, each naming the field that should read the problem
(`tools/task_check/skills/checker-from-review/SKILL.md`; the notes format is at the top of `tools/task_check/cover.py`).
The command measures the scene once with every field (the released `out/scene.blend`, or a step, or a file) and, per
note, sets the field's reading on what the reviewer flagged beside its reading on everything comparable in the same
film and beside what the reviewer called right. Without a notes file it prints the fields and the objects a note may
name. It writes `SHEET.html` (one file, the frames inside, the flagged thing boxed and enlarged), the page the owner signs
off before a new field is merged, with `SHEET.md` and `cover.json`. Under each note it lists what else reads nearly
as badly and what reads best. A fault one film cannot show is set between two built shapes instead (`anchors`):
`tools/task_check/probe_tests/build_fields.py` builds shapes with known readings, `fields.json` says what each must
read, and `probe_tests/run.py --shapes <name>` prints them.

A field "sees" a note when the flagged thing reads worse than at least four in five of the comparable readings and
worse than everything called right. Exit code 0 when every note is seen, 3 when any is open, unmeasured or not seen.

## Reward and verdict

`reward = max(0, (weight earned by positive items + weight lost to negative items) / all positive weight)`, from 0
to 1. **Solved**: the reward is 0.9 or more (`"pass_threshold"` in `task.json` sets another mark), every item of weight
+10 passes, and no error of -7 or worse has happened.

**The weight rules are checked at hand-over.** `validate` and `check` only warn when a task has fewer than two
+10 items, no negative item, or negative weights adding up to half the positive weights or more: weights are
provisional until the task is handed over. `bundle` refuses a task that breaks any of the three; `harbor` run by hand before hand-over only warns.

**Pass or fail.** Every measured item passes or not against its pass mark and earns all of its weight or none;
there is no part credit. A check with `parts` passes when every part passes. `"zero"` and `"partial"` in `expect` are
read from older task files and ignored. `grade.json` gives each item's `value`, `passed` and `hit` (1 or 0).

**The rubric in words, for whoever receives the task.** With a `"tolerance"` on every item of `task.json` (what
is read and the limit, in words), the Harbor export writes `tests/rubric.md`: the formula and a row per item with
its weight, what is asked and when it is met, and `rubric.json` carries the same `tolerance`. Both are in `tests/`,
which the solver never sees. Nothing about the checks or their limits is ever put in `instruction.md`.
`"expert_time_estimate_hours"` in `task.json` goes into `task.toml`, and the reference's card picture is copied to
the task folder as `preview.png`.

**A script as the answer.** `grade <task> <script.py>` runs the script on a fresh copy of `start.blend`
(`blender -b scene.blend --python`), once, and scores the scene it leaves as any scene is scored. Gate: it runs
without an error in time. A failed gate gives reward 0; `grade.json` carries `gates` and `reward_before_gates`.
`--repeat` runs the script a second time on another fresh copy and adds a second gate: every measured check gives
the same answer on the second run as on the first. A reading that moves between the two runs (by more than 0.004
or 2 %) while every check answers the same is listed under `readings_that_moved` and costs nothing: render noise
and a random number with no seed do that in a good scene too. The second run is off by default: it doubles the
grading time (a slow film script took about three hours for both runs), the Harbor verifier has a time limit, and
no recipient of the tasks asked for it.

**An isolated attempt.** The answer is one bpy script unless `--answer scene` is given: the script form is the task
that is delivered and tested to the end. `solve <task> [--agent claude|codex] [--answer script|scene] [--limit 7200] [--model m]`
starts the agent's command line headless in a new empty folder outside the film root, holding only the start scene,
and gives it the instruction word for word plus the hand-in lines. It writes `<task>/solver_runs/<time>-<agent>-<answer>/`:
`prompt.md`, `record.jsonl`, the answer, `grade/`, `run.json` and `outside.json` (every action in the record that
names a path under the film root, the task or the film, or searches the whole disk). The solver receives a private workspace and a Blender tool. The tool has no network access and can write only in
that workspace. A nonempty outside-access audit, a missing submission or an incomplete grade excludes the run.
Submitted Python runs in a second disposable workspace. The measurement worker can read the submission and
the trusted measurement code. macOS uses a native deny-by-default worker. Other hosts require a Codex CLI
with permission-profile sandbox support. A platform that cannot enforce its profile fails the operation.

To retry a submitted answer with the same isolation, run `grade <task> <submission> --out <new-directory> --isolated`.
On macOS a trusted operator can add `--grader-graphics` to a solve or isolated grade for a task whose authored renderer needs the local
window and application registration services. Only the measurement worker gets that access. The solver
and the process that executes its submitted Python use the original policy.

**Harbor.** `harbor <task> --out <dir> [--answer scene|script|both] [--solution f.py] [--no-verify]` writes one
Harbor task per way of answering: `instruction.md`, `task.toml`, `environment/`, `data/input_files/`, `solution/`,
`tests/` (`test.sh`, `rubric.json`, a copy of this checker, the task and both scenes). The script form's solution
is the span's own step scripts bundled as one script (found through `start_build/steps_left_out.txt`, or the steps
between `seed.start_step` and `seed.reference_step`), run and graded once on export. The verifier image runs
`check` at build time, so a task that is not VALID in that image does not build. Author fields for `task.toml` come
from `<tasks root>/harbor.json` (`namespace`, `id_prefix`, `author_name`, `author_email`, `author_organization`).
Judge items are not exported yet.

`leftovers <task>` lists what `start.blend` stores that nothing in its scene uses, and which of those the reference
also stores (part of the answer left in the file). It exits 2 unless the start is clean.

`check` says **VALID** when the task file is in order, rule 2 holds, the start earns exactly 0, and the reference
solves the task; **NEEDS JUDGE** when only judge answers are missing; **INVALID** with one line per problem
otherwise. `grade` writes `grade.json` (every item's value) and, when no judge is waiting, `reward.json`:
`{"reward": 0.875}`. A scene that cannot be measured earns nothing for it: an item that measures nothing is not met.

## CARD.md

What a person reads to review a task without opening Blender: the instruction, then each item as a sentence, how it
is measured in plain words, what it read on the start and on the reference, and the verdict. The reviewer's
questions are at its end. `check` writes it; a VALID verdict is needed, and it is not enough: a person still reads
each item against the instruction.

The archive `regrade` command accepts the same `--isolated --grader-graphics` switches as an isolated scene grade. Only verified input caches keyed by the exact scene SHA-256 are copied into the private probe room. The original cache, the film reference, and other scenes remain outside the worker.
