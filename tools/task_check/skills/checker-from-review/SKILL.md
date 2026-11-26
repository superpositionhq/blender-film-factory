---
name: checker-from-review
description: 'How the task checker grows from what a reviewer saw: take a reviewer''s report on a released film (rubric section, shot, thing, what they saw), split it into notes, and for every note name the measurement that reads the problem: a field the checker already has, a new field on an existing probe, or a new probe, written as working code and shown on the film itself, with a sign-off sheet for the owner. Use whenever a review report, reviewer feedback or a sent-back film is to be turned into checker changes, when someone asks whether the checker can already test for something a reviewer noticed, or asks for new probes or fields from review notes. For the checker''s maintainer only: never a film session, and it is not installed with the film skills.'
---

# From a reviewer's report to checker changes

A reviewer watches a released film and writes what is wrong with it. Each thing they saw is something a viewer can
see, and the checker exists to measure what a viewer can see. So every line of a review is a test of the checker: can
one of its fields already read this, and if not, what measurement would.

This skill takes one review and ends with a sheet the owner signs off: one row per note, each with a measurement and
its reading on this film. Accepted rows are merged; the film's tasks are then written again with the larger checker.

You work in a clone of blender-film-factory on a branch, and you only read the film. A film session never runs this.

## What you are given

- the released film (`<BFF_ROOT>/films/<slug>`, with `out/scene.blend`), or a step of it (`--step <n>`);
- the reviewer's report, their star rating and their decision. The report follows the review rubric: one line per
  problem, starting with the rubric section, then the shot, the thing and what they saw; sometimes also something in
  the film that gets it right.

**Not a source: the film's own history.** Do not read `workflow.jsonl`, the directions the film's maker gave, the
treatment, or the step scripts to find or to prove a measurement. _(why: those directions already define the film's
tasks. A measurement drawn from them and then used to score them is circular. The reviewer is a second person, and
only what they saw counts here)_

## 1. See what the checker reads

```
python3 tools/task-check.py cover <film> [--step <n>] --out <dir>
```

measures the scene once with every field (about half a minute) and prints the fields of every probe, whether each is
read per object, per shot or once per film, and every object with the shots it is seen in. The stills it rendered
stay in `<dir>/measured/`: look at the frames a note is about before you name a measurement.

**While you work, use whatever helps.** Look at every frame, render more views, open the scene, ask a picture model
what it sees, have it sort frames, run other agents on a hard note. None of that is limited. _(why: the limits on
judges are about what ends up scoring a task, not about how a measurement is found. Finding one is research)_ What
you hand over is different: a field is computed, the same way every time, with no model in it. Read [docs/task-check.md](../../../../docs/task-check.md) for what each field means. Keep `<dir>` outside the
film and outside this repo.

## 2. Split the report into notes

One note per problem the reviewer saw. Write them to `<dir>/notes.json` (the format is at the top of
`tools/task_check/cover.py`).

- **Quote the reviewer.** `quote` is their words, unchanged. Your reading of them goes in the other keys.
- **One problem, one note.** A line that names two problems is two notes. Two lines about one problem are one.
- **Say where.** The shot, the moment (`start`, `mid`, `end`; `span` for a motion field) when they gave one, and the
  objects by the names the listing printed. Flag the objects the reviewer named even when the note is about a shot
  ("too wide: the mug is in it"); leave `flagged` empty only when the measurement is of the whole frame.
- **Keep what they praised.** Something the reviewer said gets it right goes in `right` on the notes it bears on.
  _(why: it is the only reading of "good" this film has for that quality)_
- Leave nothing out because it looks hard to measure, and add nothing the reviewer did not say.

## 3. Name a measurement for every note

For each note, in this order:

1. **A field the checker already has** (`existing`). Try this first, and try more than one.
2. **A new field on an existing probe** (`new_field`), when a probe already looks at the right thing (the object, the
   shot, the rendered frame, the motion) but reports no number for what the reviewer saw.
3. **A new probe** (`new_probe`), only when nothing looks at that kind of thing at all.

The order is the order to try them in, not a ranking of the result: when an existing field only stands in for what
the reviewer saw and a new field would read it directly, write the new field and list the existing one under `tried`.

Then write, for the owner, who judges with their eye and not from code:

- `measures`: one plain sentence saying what the number is. "How much of the spoon lies outside the frame", not
  "bbox clip ratio".
- `better`: `higher` or `lower`.
- `quality`: `direct` when the number is the thing the reviewer saw; `stand_in` when it follows that thing but is not
  it. Say which honestly: a stand-in is a fine result, a stand-in called direct is not.
- `misleads`: one case where the number would pass and the picture still be wrong, or where a good film would fail.

A measurement between two things ("no steam comes from under the lid") is a field on the first that finds the second
by what it is: the nearest surface, the thing below it, the nearest thing of a kind. Never by name.

Small things need pixels: at the default width a teaspoon in a wide shot is about ten pixels across. Pass
`--width 640` (to every run of this review) when a note is about something small or about detail inside a surface.

Rules a measurement keeps:

- **It measures what a viewer gets, and it is computed.** Geometry, scene data, or arithmetic on the rendered pixels.
  A field never calls a model. **A question of taste asked of a picture judge is not a measurement** (owner's rule),
  and a task may rest at most 20% of its score on judge items of any kind, so a note is not answered by proposing a
  judge item: find the field.
- **It means the same on any film.** No object names, no constants picked so that this film's flagged thing fails. If
  the field needs a size or a share to compare against, take it from the picture itself (the frame, the subject's own
  box, its surround).
- **It reads; it never changes the scene.** Hiding other objects for one render and putting them back is fine; the
  file is never saved. Put back by restoring what was there, and check after a frame change: an animated
  `hide_render` returns to its keyed value when the frame is set, which silently undoes a mask.
- **Mind the shot markers.** A camera bound to a timeline marker takes over whenever the frame is set, so an extra
  render "from the shot's camera" has to set the frame first and the camera after.
- **It stays cheap.** The sweep runs every field on every object in every shot. A field that needs its own render
  per object turns half a minute into many; say the cost in `misleads`, or compute it only when asked for.

**Come to a conclusion.** A note stalls most often not because nothing can be measured but because the work stops
between two answers. Three ways to keep moving:

- **Say what the viewer's trouble is before measuring anything**, in one sentence, from their words. "I can't tell
  whether that mark is a shadow or a reflection" is a complaint about not being able to tell, not a request for
  shinier or duller tiles. Finding the cause (it is a reflection) is useful for knowing where to measure; it is not
  the thing to measure, and it is never your job to choose the fix.
- **When both ends are fine and the middle is the fault, measure the middle.** A matt wall and a clean mirror are
  both right; a faint smear that could be either is wrong. A number with no better direction is turned into one
  that has it: how far the reading sits from the nearer good end, or how legible, sharp or even the thing is. Do
  not drop a measurement for having no direction until you have tried folding it this way.
- **An idea you can name is an attempt you owe.** If your notes say "what is still missing is a number for X",
  build X. An open note lists measurements that were built and failed on the film, never ones that were only
  thought of. When two candidates look equally good, build the one nearer the viewer's words, show it, and list
  the other: a shown measurement the owner refuses teaches more than two that were never run.

**Correct is not the same as complete.** A field can be right and still read only part of a note: one cause of a
fault that has several (focus blur, when an edge can also be soft from motion blur, noise or a low-detail texture),
or how the film was made where the reviewer spoke of what they saw. Keep it, and say plainly in `misleads` what it
leaves out. Then add the field that reads the rest, as its own row with the same quote (`N06a`, `N06b`): usually
the one that measures the picture itself, which holds whatever the cause. A note is covered when its rows together
would catch the fault however it arose, not when one of them passes.

**A note is never closed as not measurable.** _(why: every such verdict so far has been a measurement nobody had yet
thought of. The point of this work is to find it)_ If nothing you tried holds, the note stays `open` and lists every
attempt and why it was dropped, so the next person starts further on.

## 4. Write the code for new fields

A new field goes in the probe that already looks at the thing, in `tools/blender/task_probe.py`. A new probe is a new
`p_<name>` there, one line in `queries()` in `tools/task_check/moved.py` so the sweep runs it, and its name in
`PROBES` in `tools/task_check/tasks.py` and in `tools/task_check/card.py` so a task can use it. Then:

- describe the field in `docs/task-check.md`, beside its probe;
- give it built shapes. `tools/task_check/probe_tests/build_fields.py` builds a scene of shapes whose right reading
  is known without looking at any film (a cube 0.8 above the floor, a pale card before a dark wall). Add one shape
  that plainly has what the field measures and one that plainly does not, each by its own name, and a line per
  shape in `fields.json`: the exact reading with a tolerance (`is`, `within`) when it follows from how the shape is
  built, a bound (`min`, `max`) when only the side does. Shapes glow by themselves, so nothing depends on lights; a
  shape that needs something to reflect needs it built too.
- run `python3 tools/task_check/probe_tests/run.py`: it checks every line. _(why: the film shows the field agrees
  with one reviewer once; the built shape shows it computes what its sentence says)_
  `python3 tools/task_check/probe_tests/run.py --shapes <name> ...` prints every reading of the named shapes: those
  are the numbers a note cites as anchors.

**Add; never change what is there.** Tasks already written were proven on today's readings, so an existing field
keeps computing exactly what it computes. When one half-covers a note, leave it as it is, write the new field beside
it under its own name, and list the old one under `tried` with why it falls short. When you think an existing field
is wrong, do not fix it here: say so in your reply, so it is fixed as its own change and the tasks that use it are
proven again. A shared helper that existing fields go through counts as existing.

Standard library outside Blender; inside Blender only what ships with it.

## 5. Show each measurement on the film

```
python3 tools/task-check.py cover <film> <dir>/notes.json [--step <n>] --out <dir> [--fresh]
```

(`--fresh` after the probe code changed.) For each note it sets the field's reading on what the reviewer flagged
beside what it is fair to compare it with, and beside what the reviewer called right. It prints one line per note
and writes `<dir>/SHEET.md`. To try several candidates for one note at once, give each its own note in a scratch
notes file and a scratch `--out`.

**Choose what the flagged thing is set beside**, because the comparison is the proof:

- `"beside": "others"` (the default): the other things in the same shot at the same moment. For a note that says
  this thing is worse than the things around it. Narrow it with `"among": [...]` to the things that could have the
  same problem: a steel kettle's reflections are set beside other shiny things, not beside a wall.
- `"beside": "itself"`: the same thing in the film's other shots and moments. For a note about one moment or one
  shot ("still thick at the end", "too small in shot 3").
- a whole-shot field (no object) is set beside the other shots and moments.

**When the film has nothing fair to set it beside, use anchors.** Three kinds of note cannot be shown by comparing
inside one film: a fault the whole film shares ("every surface is flat"), a fault that falls short of the script
and not of anything in the film ("the steam should be gone by the end"), and a field read once per film or with
fewer than five different comparable readings. For these, build the two ends in the probe tests' scene: a shape
that plainly has the problem and one that plainly does not (a matt ball and a polished one; a puff that stays and
one that fades to nothing). Put their readings in the note's `anchors`, with a few words saying what each shape is.
The command then places the flagged thing between them: the field sees the note when every flagged reading lies
nearer the bad end and everything called right lies nearer the good end. _(why: the built shapes are right by
construction, so this proof does not depend on the rest of the film happening to be good)_ Anchors come from built
shapes only, never from this film's own readings.

- **The good shape is the least that would satisfy the reviewer, not the best imaginable.** A white ball on black
  as "stands out" puts every real object at the bad end and proves nothing. Build what an ordinary good film has.
- The sheet says what share of the rest of the film also lands at the bad end. Most of it there means either the
  whole film has the fault (say so) or the good shape is too far away (move it).
- Anchor readings come from `run.py --shapes` (section 4), from shapes committed with the field.
- **A direct field that lands between the two shapes is still the answer.** "A quarter of the steam is left" is a
  true reading of "there is still plenty of steam"; whether a quarter is too much is the reviewer's pass mark, and
  the sheet says so ("not settled by this film"). Do not swap it for a cruder field (are any puffs left at all)
  because the cruder one lands on an end. A reading exactly on the bad shape (a count, a zero) is a pass.
- A field that reads tone or pattern inside a surface will read a plain glazed mug as flat too. When that is the
  only thing against it, keep the field for the notes it holds for and say in `misleads` that a surface meant to be
  plain reads the same as one that is wrongly plain.
- When what the reviewer praised is a different quality from what they flagged ("the wood is uniform; the mug's glaze
  is fine"), it does not go in `right`.

A thing and its parts count once: the command leaves a flagged thing's parts and parents, and any object that only
groups others, out of what it is set beside. An object with no shape of its own (an empty that holds the kettle's
parts) has no reading in the picture probes: name its parts.

- **"sees it"**: the flagged thing reads worse than at least four in five of the rest, and worse than everything the
  reviewer called right.
- **"does NOT see it"**: the field reads the flagged thing like the rest. Whatever the field is called, it does not
  measure what the reviewer saw. Move it to `tried` with the reason and name another measurement. An existing field
  that fails here is the most useful finding of all: it looked like the checker covered this.
- **"not shown"**: nothing flagged was measured (wrong shot, moment or name), or there is nothing to compare with.
  Fix the note; if the film has only one such thing, say so in `misleads`.

The sheet lists, under each note, the five things that read nearly as badly as the flagged one and the three that
read best, and `SHEET.html` shows the frame with the flagged thing boxed and enlarged. Read both before keeping a pass.

**A pass has to be for the reason in the sentence.** With a few dozen fields and a small film, some field will rank
the flagged thing last by accident: a spoon is "seen" by any field that follows size, a moving thing by any field
that is zero for still things. Before keeping a pass, look at which things read nearly as badly and which read best.
If they are not the things your sentence predicts, it is an accident: drop it and say so under `tried`. When a field
holds for one note and fails another note about the same quality, it does not measure that quality.

Do not bend the measurement until the film agrees. Changing a field because its reading was wrong for a reason you
can state ("it counted the hidden side") is work; changing it until the flagged thing fails is fitting, and the sheet
then proves nothing. When three measurements have been built and have failed on the film, and you can name no further one, leave the
note open.

## 6. Hand over the sheet

`SHEET.html` is the page the owner reads (one file, pictures inside; `SHEET.md` is the same without pictures): the reviewer's words, the measurement in a sentence, direct or stand-in, the
readings, where it would mislead, what else was tried. Say in your reply, in a few lines: how many notes, how many an
existing field already read, how many needed a new field or probe, how many are open, and which existing fields
turned out not to see what they seemed to.

The command ends with code 3 while any note is open, unmeasured or not seen: that is a statement of what is left, not
a failure of the run. A test case may give a bound in place of an exact reading when only the side is known by
construction (a mirror reads above a matt ball).

Once the measurements have settled, commit the fields that hold, with their docs and test cases, on your branch, and
name each field in the commit message; candidates that did not hold are not committed.

**Nothing is merged before the owner says yes.** They answer each note with yes or no; record it with

```
python3 tools/task-check.py decide <dir> N01=yes N02=no:<their comment> ...
```

which writes `<dir>/decisions.json` (the note, its field, the answer) and lists the new fields that stay and the ones
to take out. Take a refused field's code, docs line and shapes out again in a commit that names it, run the probe
tests, and only then is the branch ready to merge. A note the owner refused goes back to `open` with their comment
under `tried`.
