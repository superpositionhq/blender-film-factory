---
name: blender-film-write-tasks
description: 'How a blender-film-factory session writes the tasks a film ships with: what a task is (a span of the finished film between two scenes it saved, in which everything was directed by a person and whose end the person accepted), picking the spans after the film is finished from its recorded steps and directions, the two scene snapshots, the instruction written as what a viewer sees and checked by a fresh reader before anything else is built, the scoring points composed from the checker''s probes (measured, never a picture judge asked about taste) and set from the person''s verdicts on examples built other ways, pushed past both ends of each quality and aimed at the draft points, in a fixed order (the instruction, then the checks in words, then what each check measures, then the pass marks from the person''s verdicts on whole solutions built another way and on each quality pushed past both ends, then examples aimed at the points, one accepted solution kept out as a check, and last of all solver agents run on the finished task to refine it), the instruction read against the reference, what to change when a step fails (the points, the wording, the span or the ask) and when to stop, proving every task with tools/task-check.py and in the delivery environment, the list of spans that could not be written and why, and what must never reach the solver. Use when the person asks for tasks, at the end of a film session after the release, and when a task comes back from review.'
---

# Writing a film's tasks

A task gives another agent one stretch of this film's real work to do again: a saved scene to start from, an instruction,
and nothing else. A checker then scores what that agent hands back. Tasks are written from how the film was really
made, never invented at the end.

Tasks live outside the film: `<BFF_ROOT>/tasks/<slug>/<task name>/`. _(why: a film's repo is its record; task work
is not part of how the film was made)_ Nothing in the film repo names them. Use this skill and the blender-film-factory
tools only.

## 1. What a task is

**A task is a span of the finished film.** A span is the stretch between two scenes the film saved while it was
made: the scene saved after one step is the task's start, the scene saved after a later step is its reference.
Everything a person directed inside the span is what the task asks for. Spans are picked after the film is
finished, with all of its record in hand, never while it is being made.

A span is a task when:

1. **a person asked for what happened in it**: every step in it carries a `user.direction` row. Work the session
   did unasked (a stage of its own build) is not part of a task: a span that would take it in starts later or ends
   earlier;
2. **the person accepted where it ends**: a verdict of theirs, given after the reference step and before the same
   subject was changed again, says the result is right. A result they called "not yet" is not a reference;
3. **it took real work**: it asks for at least two separate things a viewer would notice, or took several steps. One
   setting, one object moved: a strong agent does that in a minute, and it is not a task alone;
4. **it can be checked**: at least three checks can be written for it, counting the checks on what must stay
   (section 5). A span nothing can measure goes on the skipped list (section 8).

**Both ends are scenes the film made.** The reference is always a scene the film saved. The start is a scene the
film saved, or one built forwards from the film's own step scripts (below). Never a start made by taking the
finished scene and putting things back.

**Too small, or tangled with a neighbour: widen the span.** When a run of steps is too small alone, or two runs
cannot be judged apart (one changes how the other looks), move the start earlier or the reference later until the
span takes in the neighbouring runs. Everything the person directed inside the wider span is then part of the ask,
and the instruction and the checks cover all of it. Widen only as far as needed: a span that takes in ten unrelated
directions is hard to check and hard to judge.

**The same subject, raised again later: join its runs.** A subject fixed at one review and criticised again at
the next has several runs with other work between them. Each run alone is a candidate, but a late run starts from a
scene where most of the subject's work is already done, and a task whose reference is close to its start is too
easy to be worth writing. Prefer the joined task: everything the person directed on that subject, across all its
runs, from before the first to the accepted last. Its start cannot be a saved scene, so it is built forwards
(section 3): the film's own step scripts run in order up to the reference step, with every step of the subject's
runs left out. That gives the scene as it would stand had nothing been done on the subject, and it can hold
nothing of the answer, because the steps that made the answer never ran. If the film does not build without those
steps (a later step needs one of them), fall back to the single runs or to a wider span.

**A task whose reference is close to its start is too easy.** Before writing a task, look at the start and the
reference side by side. If most of what makes the reference right is already in the start, join more of the
subject's runs or drop the span.

**Spans may overlap; outcomes may not.** Two tasks may share steps. No two tasks check the same outcome.

Fewer tasks is an acceptable result. Do not make spans up.

| kind | the span | start | reference |
|---|---|---|---|
| `correction` | a direction that took several steps or rounds to satisfy | the scene saved before its first step | the scene the person accepted |
| `bug_fix` | something broken that the person reported (floating, passing through, popping, lost from frame) | the scene saved before the first attempt | the fix that held |
| `feature` | something the person asked to be added | the scene saved before it | its last step, once accepted |
| `change` | a look or timing pass the person asked for (light, colour, materials, camera, pace) | the scene saved before the pass | its last step, once accepted |

`phase` says which stage of the film the span belongs to: `layout` (blocks, cameras, cuts), `look` (models and
materials), `motion_light` (animation and lighting), `final` (render, colour, the finished picture).

## 2. Picking the spans, after the film is finished

```
python3 <BFF_ROOT>/blender-film-factory/tools/task-check.py spans <BFF_ROOT>/films/<slug>
```

writes `<BFF_ROOT>/tasks/<slug>/SPANS.md`: every step of the film in order with the direction it served, the
person's directions and verdicts in their own words, and the runs (neighbouring steps that served one direction,
with the scene saved before the run and after it). It picks nothing. From it:

1. **Group the directions by subject.** Two directions are one subject when one cannot be fixed and judged without
   the other.
2. **List each subject's runs** and, for each run, the verdict that follows it. Mark the runs the person accepted.
3. **Choose spans** under section 1: an accepted run that is big enough alone is a span as it stands; a small one is
   widened over its neighbours or dropped; runs of one subject that other work separates are separate candidates.
4. **Write the choice down** in `<BFF_ROOT>/tasks/<slug>/spans_chosen.md`: for each span, its two steps, the
   directions inside it, the verdict that accepts it, and one line on why it ends where it does; and for each run
   left out, why (too small, not accepted, taken into a wider span).
5. **Show the person the list** and let them strike or widen spans before any task is written.

_(why after the film and not during it: only afterwards is it known which directions took real work, which fixes
the person accepted and which subjects ran into each other. Asking a session to declare tasks while it works makes
it guess all three, and puts task-writing in the middle of film-making. What the film session owes this step is only
that it did one direction at a time, in order (blender-film-session), so that the scenes it saved are clean ends)_

Films made under an earlier version of these rules have `task.open` and `task.close` rows
(`task-check.py threads` prints them). Treat them as notes on what the person asked for; pick the spans as above.

## 3. The two snapshots

```
python3 <BFF_ROOT>/blender-film-factory/tools/task-check.py snapshot <BFF_ROOT>/films/<slug> <task name> --start <step> --reference <step>
```

copies the saved scene of each step into the task folder as `start.blend` and `reference.blend`, each with its
textures packed inside. `<task name>` is `<slug>-<kind>-<what>` in lower case and hyphens (`k7-change-key-light`).
If a step's saved scene is gone, `tools/replay.py <film> --keep` rebuilds them.

- **Open the start and confirm the issue is there**: render the start step's picture and look. If the start already
  shows what the instruction asks for, the start is too late.
- **The start comes before the first attempt**, so the solver faces everything the span settled.
- **The reference does everything the instruction asks.** An ask the reference does not meet is taken out of the instruction, or
  the reference moves to a later step that meets it.
- **The start and the reference differ only in what the instruction asks.** Compare the two scenes object by
  object. With real saved scenes at both ends, every difference comes from a step inside the span, and every step
  inside the span was directed by the person.
- **The start is the film's own saved scene, and it is proved to hold nothing of the answer.** A `.blend` file
  keeps data that nothing in the scene uses, so a start made by taking the finished scene and removing things can
  keep the finished material, shape or animation inside the file, where a solver who lists the file's contents
  finds it. So the start is the scene the film saved at the start step, unchanged, or, for a task that joins
  several runs of one subject (section 1), a scene built forwards:

  ```
  python3 <BFF_ROOT>/blender-film-factory/tools/task-check.py snapshot <BFF_ROOT>/films/<slug> <task name> --reference <step> --leave-out <the subject's steps, e.g. 85-88,109-110>
  ```

  It runs the film's step scripts in order up to the reference step without the steps named, and keeps the two
  lists in `start_build/`. It stops if the film does not build without them. Then compare the built start with the
  reference. An object that none of the left-out steps touched must read the same in both. One that does not was
  made differently by the rebuild (a step that does not give the same result on every run): give it the film's own
  shape with `blender -b start.blend --python <BFF_ROOT>/blender-film-factory/tools/blender/take_from_reference.py -- reference.blend <object name>`,
  note it in `start_build/differences.md`, and run `leftovers` again. Never do this for anything a left-out step
  changed. _(why: on one film a hedge was shaped with a noise function that differs between runs of Blender, so
  the rebuilt start had a hedge the film never had, in a task about a flame)_

  Whichever way, run `python3 <BFF_ROOT>/blender-film-factory/tools/task-check.py leftovers <task>` straight after
  making it. It must say START CLEAN (a film's own saved scene can hold unused data too). For a built start, also
  check what the build script claims: each object it says it left alone reads the same as in the film's saved scene
  at the start step, and everything else reads the same as in the reference. Do this before the instruction is
  drafted. _(why: one start was built the third way and never checked.
  The finished material and its animation were still in the file, two objects the script said it had put back had not
  been, and eight solver runs were made from that file before anyone looked)_
- **A difference the instruction does not ask for goes to the person.** After the compare, list every object that
  differs between `start.blend` and `reference.blend` and mark each as asked for or not. Do this before the person
  approves the instruction, so the question comes with it. For each difference the instruction does not ask for, there
  are two ways to make the scenes and the instruction agree, and the person picks one:
  1. the instruction asks for it too (the person's direction covered it, or the result would look wrong without it);
  2. the start is rebuilt with that object already as the reference has it, so the solver is not asked to do it.

  Ask one question per difference: what differs, what the person's own words said, the two ways, which one the
  session would pick and why in terms of what a viewer sees. Never pick silently, and never leave the difference in
  place. Keep the list and the answers in `<task>/start_build/differences.md`. _(why: a person named one of two matching
  fittings, the film's session changed both, and the built start put both back while the instruction asked for one. The
  session asked whether to ask for both or to keep the second as accepted, and the person could answer at once)_

## 4. The instruction

`instruction` in `task.json`. The reader is a capable 3D artist who has never seen the film and gets only
`start.blend` and these words.

**The instruction is drafted from the person's recorded directions inside the span** and from the start scene. Once the
person has approved it, change it only in the order of section 6 ("When a test and a verdict disagree"). _(why: whoever writes an instruction after
the fix has seen the answer, and fills in details from it that the person never asked for: a rewrite of an
instruction by an agent that had seen the reference added a distance and a kind of movement, both read off the
reference)_ The instruction is written by a session that can see the answer, so every sentence of it names
its source in the person's own words (below), and it is settled with the person before any example is built.

- **Only what a viewer sees.** What is wrong or missing in the picture or the motion, item by item, then what is
  wanted. No cause, no place to look, no setting, modifier, node or value, unless the person's direction itself
  named a number ("the shot should last four seconds").
- **Written from the context, never quoted.** No chat wording, no tone, no names of people.
- **Name what the start already has** by the name it has there (an object, a camera, a shot), so the solver and the
  checks mean the same thing. Never name something the solver must add for a check's sake: checks find new things by
  what they are (section 5).
- **Say what must stay as it is** when the span kept it on purpose (the camera, the set, the timing).
- **Never describe the fix or any step of the span.** Never say how many changes are needed.
- **Never shape the instruction to the checks (rule).** The instruction never says how to build something, never mentions what
  can or cannot be checked, and never forbids a method because a check cannot read it. When a sound way of doing what
  the instruction asks cannot be measured, change the measurement (read the rendered picture instead of the geometry) or
  put the outcome on the skipped list as `cannot_measure`. _(why: one task's instruction said to build an effect from
  surfaces because one made as a volume "cannot be checked": a limit of the checks passed off as part of the
  task. It forbade a sound method, told the solver about the checks, and kept the examples step from ever trying a
  volume)_
- Close with the bar the film was held to: everything is made in the scene, no placeholder shapes left visible, the
  file still opens and renders.
- **Do not say how the answer is handed in.** Nothing about where to save, which file to write or whether to hand in
  a scene or a script. The same task is delivered both ways (section 7), and the delivery step adds those lines.

### What the person supplies and what the session does

Instructions written by the session alone have come out wrong in one way above all: the session fills a gap with a
detail of its own (a quality word, a quantity, a scope) and the detail reads as if the person had asked for it.
_(why: on one task the session wrote a quality word and a scope the person had never said; the reference showed the
opposite of both, and eight solver runs that followed the instruction were rejected for it)_ So the two jobs are kept apart.

**Only the person can supply these. Settle each one that the recorded directions do not already answer, before
the instruction is drafted:**

1. what is wrong and what is wanted, in their words (the `user.direction` rows);
2. which objects and which shots their words cover ("the lamp": one or both? the close shot only, or every shot it
   is seen in?);
3. what must stay as it is;
4. where they said two different things about the same point at different times, which one counts;
5. more of their own words on a loose word ("sways", "soft", "close"), only when two readings of it would look
   different to a viewer. Never offer sentences for them to confirm, and never offer a description of the
   reference: the words must be theirs.

What would make them reject a result is not asked here. It is found when they judge clips (section 6).

### How to ask the person

The person directed the film. They know the film and nothing about tasks, checks or solvers, and they should not
have to learn any of it to answer. Every question put to them, here and anywhere else in this skill, follows these:

- **Say once, in two sentences, why you are asking.** "I am turning your notes on the flame into an exercise for
  another AI: it gets the scene as it was before those notes and has to fix it from a written description. A few
  things in your notes could be read two ways, and I want the description to say what you meant."
- **Use the film's words, never this skill's.** Say "the close-up of the flame", "the finished version", "the other
  AI". Never "scope", "span", "instruction", "reference", "check", "verdict", "outcome" or a direction's row number.
- **One question, one decision, about something they can see.** Put the picture or clip the question is about
  beside it. Quote their own words back to them when the question is about something they said.
- **Say what you will do if they just say yes.** Every question carries the answer you would assume and why, so
  "yes", "fine" or a number is a complete reply. "The flame is also in these three wider shots. I will ask for it to
  look right in all of them, not only the close-up. OK?"
- **Never ask them to do the analysis.** Not "what would make you reject a result", not "define good and bad for
  each phrase". Ask for a reaction to something shown, or for a few more words on one thing they said: "You said
  the flames were 'too uniform'. Is there more you would say about what you wanted instead? If 'not all the same'
  covers it, say so."
- **Ask only what changes what you will write.** If both answers lead to the same instruction, do not ask. Where the
  record already answers it, do not ask.
- **Number the questions** so they can answer "1 yes, 2 only the right one, 3 nothing to add".
- **Never ask them to approve a document.** Not the instruction, not the list of checks, not a table of sources.
  Nobody can read a page of careful sentences and say whether it is right; they can answer a question. So the
  person's approval is their answers. Find every place in the document where they have a real decision (something
  they did not say in so many words, something you changed from their words, something a reader flagged) and ask
  those as direct questions. When every question is answered and the readers find nothing more, the document is
  settled: tell them so in one or two lines, say where the file is if they want to read it, and go on. If there is
  nothing to ask, ask nothing.

**Questions with clips go on a page, made the same way in every agent.** Whenever the person has to look at clips
or pictures to answer (which solutions they accept, where a ladder stops looking right), write the questions to a
file and serve them with

```
python3 <BFF_ROOT>/blender-film-factory/tools/ask-page.py <task>/ask/<name>/questions.json
```

It prints an address on this machine. Open it in the agent's own browser pane if it has one, and give the person the
address in any case. Each answer is saved to `answers.json` beside the questions the moment it is given; read that
file. The page has the rules above built in, and these besides:

- **Nothing on the page that the person does not need.** No "copy your answers", no "submit", no export, no
  settings, no progress they have to manage. They click an answer and it is saved.
- **Never ask them to carry anything back to the chat.** Not a code, not a pasted block, not a file. Tell them in
  the chat only that the page is ready and, once the file shows it, that you have their answers and what you took
  them to mean.
- **One kind of control per question**: yes or no, a ladder, or a choice between named options. The tool has those
  three and no others; if a question does not fit one of them, it is not yet one decision.
- **Do not write your own page.** A page made fresh by each session differs every time, picks up buttons nobody
  needs, and works in one agent and not the other. If the tool lacks something, say so.

_(why: a person was sent five questions headed "Scope", "What must stay", "Grounds for rejection", "Five phrases"
and "Meeting the kettle". Each was a fair thing to settle, and none could be answered without knowing what the
session was building or what it would do with the answer)_

**The session does these itself:** puts the person's words into a viewer's terms, names the start's objects, cameras
and shots, drafts the keep list from the scene, adds the closing delivery lines, runs the readers and rewords leaks.

**The session never adds** an outcome, a quality word, a quantity or a scope. Every sentence under "what is wanted"
and every line of the keep list names its source in `<task>/instruction_check/sources.md`: the direction row it
comes from and the person's words there, or the answer to one of the questions above. A sentence with no source is
taken out, or put to the person as a question. The list is kept for whoever reviews the task later; it is not
shown to the person for approval ("How to ask the person").

### Check the instruction before anything else is built

Rules alone have not kept instructions clean: whoever writes an instruction cannot see their own leaks and loose words. So when
the instruction is drafted, and again after every change to it, a fresh reader checks it:
a subagent that has never seen the span, the reference or any check, given only the instruction, the person's
directions inside the span in their own words, and the start as rendered: a still, plus the shot's clip whenever the instruction
says anything about movement. _(why: readers of an instruction about movement were given three stills of the start and could not
check a sentence saying the start does not move)_ It lists:

1. every method, setting, tool, object type or value the instruction names that the person did not;
2. anything about checks, tests, measuring or scoring, or any limit on how the work may be done;
3. every outcome the person asked for that the instruction leaves out, and everything in the instruction the person never asked
   for;
4. every word two capable artists would read differently ("close", "a few", "briskly"), with the range each might
   take;
5. every statement about the start that the picture contradicts.

Tell the reader that the list of what must stay as it is, and the closing delivery lines (the file opens and renders,
where it is saved), are part of the ask and not findings. _(why: a reader not told so flagged them every time, and
three readers returned 43, 36 and 63 findings)_

Rewrite the instruction in a viewer's terms and give the new text to a new reader, until a reader finds nothing of kinds
1, 2 and 5. There is no fixed number of readers: go on for as long as each reader's findings of those kinds are new
and the list is getting shorter. Stop and take it to the person only when rewording has stopped working: a reader
flags a sentence that was already reworded for the same reason, or a fix for one finding causes another. Show the
person the sentence, each wording tried and what each reader said about it. _(why: a count of readers is arbitrary;
a finding that survives its own rewording means the trouble is in what is being asked, which only the person can
change)_ Kind 3: take out what the person never asked for and put back what they did. Kind 4, a loose word: **the
instruction is never made more exact by describing the reference.** The reference is one result the person accepted,
not the only one they would accept. Ask the person, as an open question, what good and bad look like to them (question 5
above), and add only what they say, in their words. Where they add nothing, leave the word as it is, tied where it
helps to the real thing a viewer knows ("sways as a curtain in a light draught does"). What the word means is
settled here, in the instruction, and nowhere later: the examples of section 6 never decide what is wanted. The fairness read (section 7) makes
sure an artist acting in good faith on the plain word still passes. _(why: asked about one loose word for a movement, a
session offered the person four sentences to confirm, each a description of how the reference moves. Confirmed,
they would have turned the instruction into a description of one solution)_ A reader always finds some loose word, so do not
wait for a reader that finds nothing at all. _(why: the first reader of one instruction returned 43 findings, most of
them words every reading of which would look right)_ Keep each reader's report in `<task>/instruction_check/`. The instruction is settled
when the person has answered every question about it and a fresh reader finds nothing of kinds 1, 2 and 5 ("How to
ask the person": they are never asked to approve the page). A change made later under section 6's order is put to
them as a question about that change.

### Read the instruction against the reference

The instruction is drafted from the person's words, so it can describe a result the accepted reference does not show.
Before any example is built, a second fresh reader gets only the instruction and the reference:
the shot's clip for anything that moves, and stills from two other angles. It has not seen the span or the start.
It lists every sentence of the instruction the reference does not satisfy, and every word of the instruction that describes the
reference badly ("thin" for shapes that are full and touch their neighbours).

**The reference is what is good.** The person accepted it, and nothing later reopens that. So the instruction may
not ask for more than the reference shows, or for something different from it. Every finding is settled with the
person now, before anything is built: either the words change to what the reference shows, said in the person's
terms ("orange or yellow" where they said "orange and yellow" and the reference has no yellow), or that part of the
ask is taken out. Never leave a finding standing with a note that the examples will settle it. A finding that
turns out not to be a mismatch (the person's words fit what the reference shows) is closed, and their words stay.
Never copy a detail of the reference the person did not ask for. The changed instruction goes back through
the instruction check and to the person. If the reference fails something the person did ask for, the reference is wrong,
not the instruction: section 3. Keep the report in `<task>/instruction_check/`. _(why: one instruction described a shape with a word the accepted
reference contradicts. The instruction check compares the instruction with the start only, so it passed. Eight solver runs then
built what the word said, and the person rejected all eight, six of them for exactly that)_

## 5. Scoring points

`items` in `task.json`: the format of an item, the scoring and the checker's commands are in
[docs/task-check.md](../../docs/task-check.md). Read it before writing an item. What a task measures is written by
the session for that task ("The mechanics" below).

**Order of work (rule).** Every task is written in this order, and no stage starts before the one above it is
settled:

1. **The instruction** (section 4), settled with the person.
2. **The checks in words**: what is scored, one plain sentence each, written from the instruction and settled
   with the person. No measurement and no number.
3. **The mechanics**: for each check, what is measured. No pass mark yet.
4. **The pass marks**: from the person's verdicts on examples (section 6, phases A to E).
5. **Solver runs**: only now are other agents run on the finished task, and what they hand back, with the person's
   verdicts on it, is used to refine the task (section 6, phase F).

_(why this order: a person can check a sentence and cannot check a field name and a threshold, so the sentences
come first and everything after is tied to them; a measurement chosen from a check's words reads what was asked,
where one chosen from what differs between the start and the reference reads how the reference was built; and a pass
mark set before anyone has seen another way of building it fits the reference alone)_

### The checks in words, before any measurement

Once the instruction is settled, write `<task>/checks.md`: the list of what will be checked, in a
viewer's words. One line per check:

- what a reviewer would look at, and in which shot;
- what counts as passing and what counts as failing, in words, with no number, no measurement and no object the
  solver would have to name;
- the sentence of the instruction it comes from;
- its weight, from the table of weights below, and which row it falls under.

Write it from the instruction alone. Do not open the reference to write it. Then check the list three ways before
anything is built:

1. **Complete.** Every sentence of the instruction under "what is wanted" and every line of its keep list has at
   least one check.
2. **Nothing extra.** Every check comes from a sentence of the instruction. A check with no sentence is taken out.
3. **Fair and tight.** A fresh reader gets only the instruction and the list, and answers two questions per check:
   could a result that plainly does what the instruction says fail this? could a result that plainly does not do it
   pass this? Either answer "yes" is a rewrite of the check.

Settle the list with the person by direct questions ("How to ask the person"), never by handing them the list to
approve. Ask only where there is something to decide: a check that follows from their words without being said in
them, and anything the reader flagged. Never ask them about weights or about how the score is made up. A check
that is one of their own sentences turned round needs no question. _(why: a person can read "the lamp is seen to swing, and comes to rest by the end of
the shot" and say whether that is what they asked for; they cannot read a field name and a threshold. A missing or
wrong check costs a sentence to fix here and a round of examples to fix later)_

### The mechanics: the measuring code for each check

**Each task carries its own measuring code, written in this session for that task.** There is no fixed list of
things that can be measured. Once `checks.md` is settled, write, for each check, the code that reads
what its sentence says, in `<task>/measures/<name>.py`:

```python
def measure(q, tools):
    """One sentence: what this reads, on what, in which shot, and in what unit."""
    ...
    return [{"at": "mid", "gap_cm": 1.4, "touching": False}]     # rows of plain numbers, yes/no values and words
```

`tools` gives the scene and helpers so that no measurement has to solve rendering again: `bpy`, `scene`, `np`,
`pick` (objects by name, type, place or "new since the start"), `shot_list`, `camera_of`, `frames_of`,
`render_still` (one frame to a file), `render_mask` (which pixels are a given object), `read_picture`, `hsv_of`,
`pictures` (a folder to render into) and `exclude` (the start's object names). Use them or not. The checker's
ready-made readings ([docs/task-check.md](../../docs/task-check.md)) may be used where one already reads exactly
what a check says (an object's position, a shot's length); they are a convenience, never the limit of what a task
may check.

An item uses the code with `"measure": {"probe": "script", "file": "measures/<name>.py", "field": "gap_cm", ...}`.

**One check in words is one item, however many readings it needs.** A check that can fail in more than one way
("it moves, parts of it change size, and not on one steady beat") has one reading per way, under `parts` in the
item ([docs/task-check.md](../../docs/task-check.md)), each with its own pass mark. The check passes when every
part passes and earns part credit for the parts that do. Never split one of the person's checks into several
items to fit a reading each, and never fold several readings into a single yes or no inside the code: the first
counts one sentence of theirs several times, and the second throws away the part credit.

**What good measuring code does:**

1. **It reads one check.** Name the file for the check and quote the check's sentence at the top. Code that serves
   no approved sentence is not written.
2. **It reads what a viewer sees or what is really in the scene**: the rendered frames of the shot, or the finished
   geometry in the world (where things are, what touches what). Never how the result was built: no object counts,
   modifier names, node names, material names or keyframe counts that one way of building it has and another does
   not.
3. **It finds its subject without the solver's names.** By a name the start already has, by place (near the
   burner, inside this part of the frame), by being new since the start, or by what the pixels show. A solver may
   build the thing as one object or fifty, as a mesh or a volume.
4. **It returns numbers in units a person can picture** (centimetres, share of the frame, changes per second), and
   never a verdict. It contains no pass mark: the pass mark is set later, in `task.json`, from the person's verdicts.
5. **It gives the same number every time, on any machine**: fixed frames, fixed render size and sample count, no
   randomness, and nothing that needs a GPU or a display. It will run in a Linux container (section 7).
6. **It says so when it cannot read**: a row such as `{"found": false}`, never a guessed zero.
7. **It is tried before it is trusted.** Run it on `start.blend` and `reference.blend`: the readings must differ in
   the direction the sentence says. Then change the thing it is meant to read, by hand, in a copy of the reference
   (move it, widen it, slow it) and confirm the number moves the way a viewer would say it did; change something it
   is not meant to read and confirm it does not move.

Write beside each line of `checks.md` which file and field read it, and one line on why a result built another way
would still be read fairly. Show the person the list with the start's and the reference's readings.

When a check truly cannot be read by any code you can write and test (rule 7 fails whatever you try), say what
was tried in a `cannot_measure` line (section 8). That is the exception, not the usual answer to a hard check.

No pass mark is written at this stage. _(why: the pass mark is the one part that needs the person's verdicts on
other solutions; what to measure follows from the sentence and can be settled, and looked over by the person, before
any example is built. Why each task has its own code: a fixed list of measurements can only score what was foreseen,
and the outcomes a person cares about in a shot are mostly ones nobody foresaw)_

Phases A and B (section 6) then show how far each check stretches. In phase C each check gets its pass mark, and
its line in `checks.md` becomes the item's `description`. Three things can happen to the list after the verdicts:

- the person rejects an example for a reason one of the checks covers: that verdict places the check's pass mark;
- the person rejects an example for a reason no check covers: on the first clips (phase A) it is added to the
  instruction and gets a check; on any later clip it is written down and nothing scores it (section 6, "New reasons
  from the first clips");
- no measurement can tell the accepted examples from the rejected ones for a check: a new measurement, or a
  `cannot_measure` line (section 8).

**One required measured point per outcome the span settled, at least 3.** Go through the instruction ask by ask and give
each its own item. Negative items name an error that would spoil the result, above all changing
what the instruction said to keep.

**How a task is scored is the same for every task, and is not decided in the session.** The score is the weight
earned by the checks that pass, plus part credit for the +7 and +3 checks that nearly pass, less the weight of any
error, over all the positive weight. A main check (+10) earns all of its weight or none. **The score can never be
higher than the share of the main checks that pass**: with four main checks, missing one caps the score at 0.75
and missing two at 0.5. _(why: each main check is the thing one of the person's directions asked for, so a result
that did three of four has done at most three quarters of the task, however many small checks it also passes. On
the weighted sum alone a flame that missed a main thing still scored 0.89)_ A task is solved when its
score is 0.9 or more, every main check passes, and nothing that had to stay was changed (no error of -7).
_(why the last two: a flame that failed three checks, two of them main ones, scored 0.93 on the weighted sum alone,
and the person had turned it down)_ The weights follow the table below. A session
writes the checks, their measuring code and their pass marks, and nothing else about scoring; the person is never
asked about any of it.

**Weights are set by rule, never by asking the person.** They follow from the shape of what the person said, so
that every task is weighted the same way and a score means the same thing from one task to the next:

| weight | the check is |
|---|---|
| +10 | the main thing one of the person's directions asked for: for each direction, the one change without which nobody would say it had been done. One per direction, at least two in a task |
| +7 | anything else the person said in so many words about the main subject |
| +3 | a qualifier on something already checked (how tight, at what angle, how even), and anything on a secondary object |
| -7 | something the instruction said to keep was changed |
| -3 | a lesser fault the fix tends to bring with it |

**One sentence of the instruction is one check.** Do not split a sentence so that one half becomes its own check.
"Mostly blue, with some parts reddish" is one check with two parts (how much is blue, how much is reddish), and it
takes that sentence's weight. This matters most when the start already meets half of a sentence: split, that half
could only be scored as a small penalty, and a result that got the other half badly wrong would lose almost
nothing. _(why: "mostly blue" was split off, the start's pale flame already passed it, so it became a 3-point
penalty, and an all-orange flame scored 0.93)_ A check that still cannot be a positive one, because the start
passes the whole of its sentence, becomes a penalty of the same size as its row in the table (a +7 becomes -7).

When two checks could both be the main thing of one direction, the one a viewer would notice first at a glance
takes +10 and the other +7. Write beside each check in `checks.md` which row of this table it falls under. _(why:
a person asked "which four matter most?" has no way to know what the answer will do to a score; and weights chosen
task by task make one task's 0.7 mean something different from another's)_

**Measure; never ask a picture judge about taste (rule).** A point about how something looks is scored by a
measurement of the scene or of the rendered frame, with its threshold taken from this film's own start and reference.
A judge item may ask one plain fact a picture shows, a fact two people would answer the same way ("is the cup on the
table", "is the face visible"). It never asks whether something is good, balanced, appealing, intentional or well
made. **Judge items carry at most 20% of a task's score** (owner's rule): their weights, positive and negative
together, add up to no more than a fifth of the positive weight; the checker rejects a task over that. An outcome
that only such a question could score is not scored: if it was one of the span's three, the
span goes on the skipped list.

Rules every item meets:

- **It fails on the start for the reason the instruction gives, and passes on the reference.** The checker proves this.
- **Every check is pass or fail, and the +7 and +3 checks also give part credit.** The pass mark is a number in `expect`
  (`{"op": ">=", "value": 0.4}`, or `between` two numbers), placed with the help of the person's verdicts on
  examples (section 6) or stated by the instruction. Never a number that only happens to fit the reference. A check
  that does not pass still earns part credit by how close its reading is to the pass mark: nothing at the zero
  reading, three quarters just short of the pass mark, in steps of a quarter. **The zero reading is the reading of
  the nearest result the person turned down for that check** (`"zero"` in `expect`), so a result as poor as one they
  rejected earns nothing for it; where they turned nothing down for that check, it is the start's reading. The checker works this out; no bands
  are written by hand and none come from the person. A yes-or-no check earns all or nothing. Each graded scene
  therefore reports, per check, the reading, pass or fail and the credit, and for the task its score from 0 to 1 and whether it is solved
  (a score of 0.9 or more). _(why: the person's verdicts say where right begins;
  how far a wrong answer is from right is a matter of distance, and does not need their opinion)_ Do not use
  `calibrate` or a `gradient` to the reference: both tie the scale to one solution.
- **A different good solution passes too** (the second-solution rule). An item picks objects by a name the start
  already has or the instruction gives, or by what they are (`"new": true`, a type, a place). Never by a name, a material
  name, a modifier or a keyframe count that only the reference has. Measure what the viewer gets (the cup stands on
  the table), not how the film got it (a constraint named `Stick`).
- **One point per outcome.** Never score the same thing twice.
- **Nothing the instruction does not ask.** A point the instruction never mentions is a hidden preference.
- **What must stay** is a negative item with `"op": "changed"` on what the instruction said to keep.
- **A rendered picture alone never passes a task.** Every outcome scored from the shot's picture also has a point
  that reads the scene: the thing exists as real geometry or a real volume in the scene, where the picture shows
  it, seen from at least one other angle than the shot's camera, and it is not a picture on a flat board, an object
  that only carries the right name, or something hidden from the render. An outcome that cannot be read from the
  scene at all is a `cannot_measure` line (section 8), not a picture-only point. _(why: a buyer's acceptance rules reject a result that
  passes "on rendered images, caches or local probes alone", and a flat board facing the camera passes every
  picture measurement)_
- **Any way of doing the work may pass.** The solver may work through the interface, by script or from the command
  line. No point reads which was used.

**Never make a task easier.** If the reference fails an item, the item or the task is wrong: fix the item so it asks
exactly what the instruction asks, move the reference, or drop the task. Never widen a threshold, make a required point
optional or remove an ask so that the check passes.

## 6. Examples the person judges, before the points are fixed

Points written from the start and the reference alone learn how that one reference was built. They then fail good
solutions built another way and pass poor ones whose faults no example showed. _(why: on one task the only
solver result the person approved scored 0, because a point looked for a part as separate pieces and that
solver had built it as one piece; and the faults the person rejected in other solvers' results were faults no
example had shown, so no point caught them)_ So the person judges a spread of examples first, and the points are written from
their verdicts: phases A and B before any point exists, phase D against the first draft, phase E as the last check.

**What the examples are for.** They do not ask the person again what they want. The reference is what is good, and
the instruction, already approved, says what was asked. The examples exist to get the checks right: to find the
other results that are as good as the reference, so that the checks pass them too, and the results that are not,
so that the checks fail them. When you show the person an example, the question is "is this as good as the
finished version, for what you asked?", and their answer changes the checks. It changes the instruction in two
cases: when it shows the instruction says something the reference does not show (the reference read,
section 4), and when it names something the instruction never said, most readily after the first clips (below).

**How an example is made and shown.** Build it by script from the reference (or the start), save it as
`<task>/examples/<name>.blend`, and add one line to `<task>/examples/examples.jsonl`:
`{"name", "outcome", "quality", "base": "<reference or a base's name>", "end": "base | low | high | method_fault | aimed", "how": "<one sentence>", "verdict": "yes | no", "words": "<what the person said>"}`
(`verdict` and `words` are added when the person has judged it). Show the person
the shot's clip for anything that moves (a still never shows motion), in shuffled order, with no scores and no name
that hints at the answer. Record their yes or no and their words in the line (`verdict`, `words`). The person judges; the session
never answers for them.

Work in this order (rule). Each phase needs the one before it.

**Phase A. Whole solutions built another way.** Before any change is made to the reference, find out which other
solutions the person accepts.

- **Build at least three whole solutions from `start.blend`**, each doing everything the instruction asks, each by a
  different method from the reference and from each other (for a soft effect: separate meshes, a volume, curves with a
  profile), and each differing from the reference in what the instruction leaves open (how many, how full, how far).
  List the ways a capable artist could build each outcome first, and spread the solutions across them. Include the
  parts the instruction lets the solver change, built differently (a fitting made as one piece, not several).
  Build them from the instruction and the start, not by editing the reference, and with different code from the
  reference's: its own helpers, its own materials. Render them with the scene's own render settings.
- **The person judges each**, with the reference's clip shown among them unmarked. Each solution they accept is a
  **base**. **One accepted base besides the reference is enough to go on.** It is the one the pass marks need: a
  mark set between the reference and a result built another way does not fit the reference alone. Do not build
  further rounds only to collect more.
- **A second accepted base, when the first round happens to give one, is kept out.** Name it in
  `<task>/examples/kept_out.json`. Neither it nor any example made from it is used to write a point or set a pass
  mark, and it comes back in phase E. With only one accepted base there is nothing to keep out: that base is used
  for the pass marks, phase E is skipped, and the unseen test of the checks is the solver runs of phase F.

_(why first: three clips cost the person a few minutes, and they decide whether the rest is worth building. A
task with one acceptable solution is found here, before thirty examples are made round it)_

**New reasons from the first clips: the cheapest moment to add to the instruction.** The first time a person sees
other attempts at what they asked for, they name things they never said, because until then they had only seen
their own result. This is the one moment the instruction may gain something from a verdict, and it comes before any
pass mark exists, so it costs a sentence, a check in words and its measuring code, and nothing is redone.

- Go through each reason the person gave for turning a clip down. One that a check already covers needs nothing.
- One that no check covers is a requirement that was missing: they turned a result down for it. Add it to the
  instruction in their own words, as one sentence, when the finished version shows what they asked for (they found
  the gaps too big, and the finished version has none). Then run the instruction check on that sentence, add its
  check to `checks.md` with its weight from the table, and write its measuring code. Tell the person in a line or
  two what was added. Do not ask them whether each reason is a requirement or a preference, how much it matters, or
  whether they are sure: their reaction to what they saw is the answer.
- One that the finished version does not satisfy either (they said "too bright" of a clip, and the finished version
  is as bright) cannot be asked for. Write it down in `<task>/changes.md` and score nothing for it.
- If a remark cannot be read (a sentence that stops, a word that could mean two things), ask them to finish it:
  one plain question about that clip.

**After this window, changing the instruction is the fourth thing to try, not the first.**

**What to change, from most readily to least.** When a verdict of the person and the task disagree, there is no
change that is forbidden outright. There is an order. Try the first that would settle it, and go further down only
when the ones above cannot:

1. **a check's pass mark**;
2. **what the check measures** (its measuring code);
3. **the check itself** (a part added, a check added for a sentence nothing reads, or a check taken out);
4. **the instruction** (a sentence reworded to what the person meant, or a sentence added in their words);
5. **the span** (where the task starts and ends);
6. **the task itself**: something that was not in the film's record at all, written new and only inspired by it.

Each step down costs more and is needed less often. A change at 1 to 3 means regrading the clips already judged. A
change at 4 also needs a fresh reader, and every solver run made so far no longer counts. A change at 5 starts the
task again from the two scenes. A change at 6 is no longer a record of how the film was made: do it only with the
person, and say so in `changes.md`.

Three things still apply at every level:
- **the reference is what is good**: nothing is added to the instruction that the reference does not show;
- **a check scores only what the instruction says**: to score something new, the sentence goes in first (level 4),
  then its check;
- **never to lower a score**: a change is made because the person and the task disagree, never because a solver
  did well.

Prefer the higher levels strongly once pass marks exist, and say to the person in a line what was changed and what
it cost. _(why an order and not a ban: a rule that the instruction could never change after the first clips left a
solver's result scoring 1.0 that the person had turned down for a fault no sentence named)_

**A rejection counts only against the checks its reasons name.** When the person turns a clip down, record which
checks their reasons point at (`"fails": [<check numbers>]` in its line of `examples.jsonl`). For every other
check that clip counts as acceptable, and its readings sit on the accepted side when pass marks are set. A clip
turned down only for reasons that score nothing is, for the checks, an accepted clip. _(why: a clip rejected for
its colour was otherwise a good flame. Treating its "no" as a no on every check would pull the pass marks for
movement and shape toward the one flame that was accepted)_

**Phase B. Each quality pushed past both ends, round every base.** This is not replaced by phase A: phase A says
which solutions are right, phase B says where each quality stops being right. Split each outcome into its separate
qualities. Shape: count, length, width, bend, spacing, gap to what it touches. Motion: speed, amount, whether the
parts move together or each on its own, where on the object the movement is, and its kind (flicker, sway, shimmer,
slide). Colour and finish: hue, share of a second colour, grain, edge softness. For each quality build examples
too little and too much, in a few steps each way, out to absurd.

**Build and show as little as will do.** This phase must never be the place a task stalls because the person has
had enough of clips. So it is built so that nothing waits on them, and so that what they are shown is short.

- **Every pass mark has a value without the person.** The two accepted flames are already on the good side of
  every check and the start is on the bad side. The pass mark for "enough" of a quality is the reading of the less
  good of the accepted bases, less the noise between two renders of the same scene. No clip and no question is
  needed for it. It is a strict mark; a result just short of it still earns three quarters, and the solver runs of
  phase F loosen it if the person accepts a result that falls short.
- **Do not build examples for the "too little" side.** The start is that side.
- **An example that only puts back a fault the person already named is not built.** Still, one colour, stopped
  short: those are a "no" by their own direction, and the start already shows them.
- **Build only for "too much", and only where too much could look wrong**: faster until frantic, more of the second
  colour until it is all that colour, taller until it swallows the kettle. Two or three steps, from one base. For a
  quality that cannot be overdone (the flame is really in the scene, the burner has its holes) build nothing.
- **Add the faults a different method brings** from the base built that way: a handful at most.
- **Show them as ladders, one per quality, one question each.** The steps of one quality side by side in order,
  starting with the accepted base, playing together. Ask: "Where does this stop looking right?" A reply such as
  "from the third on" settles the ladder: it gives the check its upper mark, between the last step they accept and
  the first they do not. No reason is asked for.
- **An unanswered ladder blocks nothing.** That check simply has no upper mark until a later verdict gives it one.

Expect a handful of ladders for a task, not dozens of clips. _(why: one session built 51 pushed clips from two bases
for 24 checks and meant to ask for a verdict and a reason on each. Most of them marked out the "too little" side,
which the start and the person's own directions had already settled)_

Start the list from
`checks.md`: every check there has one or more qualities, and each is pushed. Add every quality a viewer would name that no measuring code of the task reads yet; a rejected
example that the task's code cannot tell from an accepted one means the code for that check is rewritten (phase C),
and only if that fails is it a `cannot_measure` line (section 8). _(why: on one task a movement was sped up to four times, the person accepted that, and nothing
went further, so no point knew where too fast begins)_

- **Push from every base that is not kept out, not from the reference alone.** Each quality needs accepted and
  rejected examples made from at least two bases. Where the bases already differ on a quality (one has 12 parts,
  one has 30), that difference is part of the spread.
- **Add the faults each method brings.** A volume goes grainy or blocky, separate meshes show hard edges, a shader
  clock makes every part move together. Build each method's own typical faults from the base that uses it.
  _(why: one-setting edits of the reference are all built the reference's way, so they never show a fault native to
  another method)_

**Phase C. Give each check its pass mark**, from the verdicts of phases A and B (section 5, and
"Setting points" below), and test the mechanics chosen earlier against those verdicts. First run

```
python3 <BFF_ROOT>/blender-film-factory/tools/task-check.py separate <BFF_ROOT>/tasks/<slug>/<task name>
```

It runs every file in `<task>/measures/` on every example the person judged, on the start and on the reference
(add `--shared` to include the checker's ready-made readings), and writes
`examples/SEPARATE.md`: the measurements under which the accepted examples, from at least two bases, read one way and
rejected examples read another (the candidates), and for each rejected example the candidates that catch it. It
never reads the kept-out base. For each line of `checks.md`, look for its chosen measurement among the candidates. When it is
there, its pass mark goes between the accepted and the rejected examples. When it is not there, the mechanics were
wrong for that check: rewrite its measuring code so that it reads what the check's words say (a candidate is where to
look, not proof), and run the table again; a `cannot_measure` line only when that has been tried and failed. A rejected example no candidate catches needs the
same. Never rewrite measuring code until it merely fits these examples: every change must still pass rule 7 of the
mechanics (the number moves when a viewer would say the thing changed), and never read an object only one base has. _(why: writers left to choose wrote their own measurements, with pass marks that
sat just above their own examples)_ Then prove the points with `check` (section 7). **A pass mark needs accepted examples from at least two bases on its accepted
side.** A mark whose accepted side is one base is not set: build the examples that are missing, or leave the point
out.

**Phase D. Examples aimed at the draft points.** Build examples meant to pass every point while looking wrong, and
examples meant to look right while failing a point. Score each with `task-check.py grade`, then show it to the
person like the rest, without its score. A wrong-looking example that passes means a point is missing. A
right-looking example that fails means a point reads how something was built instead of what the viewer sees:
rewrite it to read the picture or the result (the spacing a viewer sees, not the pieces it was built from). Repeat until a
round turns up nothing new, three rounds at most (section 11). _(why: phases A and B come before the points
exist; this phase looks for the points' own blind spots)_

**Phase E. Grade the kept-out base, once, unchanged**, when there is one. It must pass every point. If it fails,
the points have learned the other bases: section 11 says what to change. When no base was kept out, this phase is
skipped and phase F does its job: the run of F1, by the model this session runs on, is the result made by an agent
that has seen nothing.

_(why phases A and E: on one task ten of the person's 36 judged examples were accepted, and all ten were the
reference with one thing changed. Six sets of points were written from them by three different writers. Each
agreed with the person on every example it was written from, and each failed the one solver-built result the person
had approved. Two of them had a grain point whose pass mark sat just above the writer's own examples: every real
solver's result was grainier than every example the writer had let pass, because the writer's examples all came
from its own kit. An agreement count over held-out rejects said nothing: nine of ten were rejects, and
rejecting everything scores nine of ten)_

**Agreement is counted on accepted examples.** When reporting how well the points match the person, give the
accepted and the rejected counts separately. A set of points that passes no accepted example it was not written
from has not been shown to work, whatever its total.

**Setting points from the verdicts.** Every point must pass every example the person accepted, and every rejected
example whose reasons do not name it, and fail every example they rejected for the outcome it scores. Its threshold sits between the closest accepted and the closest rejected
example on that quality; setting it there is not easing the task (section 5), widening it past a rejected example
is. A rejection in the first clips that no point explains is a missing sentence and a missing point (above); a later one is written down and scores nothing.

### When a test and a verdict disagree: what to change, in order

When a point and a verdict disagree, or the fairness read (section 7) marks a point unfair, change things in this
order, and move down only when the step above cannot settle it:

Follow the order of changes above ("What to change, from most readily to least").

At every step: never make a task easier to get agreement (section 5), and record each change with the examples that
forced it in `<task>/changes.md`, so a later rerun can see why the instruction and the points are as they are. Which failure leads to which
change, how many tries each gets and when to stop are in section 11.

The examples of phases A to E, the whole solutions included, are built in this session, by script, by a session
that knows the answer. No other agent or model is started on the task to make them. Phase F is the only place
another agent works on the task.

**Phase F. Solver runs, to test the task.** Their results are read at the end, after phase E, or after phase D when
no base was kept out; F1 itself may be started earlier ("What may run at the same time", below). Two stages, in this order. A solver sees no check, no example, no reference and nothing of this session.
The session that wrote the task does not solve it and does not help the solver: it starts the run, then reads what
came back.

**F1. One isolated run by the model this session runs on, to see whether the task is fair.** This is done in the
session, before any other model is tried, and it needs no key the session does not have.

- **Do not start the solver yourself, and do not write its prompt.** You know the answer, and a prompt written by
  someone who knows the answer leaks it in ways nobody sees. Run

  ```
  python3 <BFF_ROOT>/blender-film-factory/tools/task-check.py solve <BFF_ROOT>/tasks/<slug>/<task name>
  ```

  It starts the agent's own command line, headless, in a new empty folder outside the film root that holds only the
  start scene, and gives it the instruction word for word with the lines on how to hand the answer in. It needs no
  Docker and no key beyond the agent's sign-in. It takes the agent you are (`--agent claude` or `codex` to name
  one) and `--answer script` for the script form. It keeps, in `<task>/solver_runs/<time>-<agent>/`: the prompt as
  given, the agent's whole record, its answer, the answer's score, and `outside.json`.
- **On this machine the solver could reach the reference, the checks and the film, because it runs as the same
  user.** The folder it is given does not hold them, and where the agent supports it reading them is denied, but
  nothing makes it impossible. `outside.json` lists every place where the record names a path under the film
  root, the task or the film, and every search of the whole disk. **A run with anything in it does not count**:
  say so to the person and run again. The run that decides is repeated later in the task's container, where the
  solver can reach nothing but the instruction and the start scene.
- When it has finished, **read its whole record**, step by step, before looking at its score, and write what you
  find to `<task>/solver_runs/<run>/fairness.md`:
  1. **What it took the task to be.** In a few lines, what the solver believed it had been asked for, from what it
     wrote and did. Set that beside the instruction: anything it left out, anything it added, any sentence it read
     differently from how the person meant it.
  2. **Where it struggled.** Each place it hesitated, guessed, went back or gave up, with the step it happened at
     and the sentence of the instruction it was working on.
  3. **What stopped it that was not the task.** Blender failing, a render that would not finish, a tool it did
     not have. These are the environment's faults, not the solver's.
- Then grade the result, and for **every check it failed** add one entry to `fairness.md`: the check, the reading
  and the pass mark, what the solver actually made there (look at the picture), and which of these it is:
  - **hard**: the solver understood what was wanted and did not manage it;
  - **unclear**: the solver did something the words of the instruction allow, and the check wanted something else;
  - **wrong check**: the result does what the sentence says, and the measuring code or the pass mark says it does
    not (it read how the thing was built, or the mark is stricter than the sentence);
  - **broken**: the environment or the grader failed.
- Show the person the result's clip with the film's own among it, unmarked, on the question page. Their yes or no
  settles any entry you could not class.
- **What may change, and what may not:**

  | Finding | Change |
  |---|---|
  | hard | nothing. A hard task is what is wanted |
  | wrong check | that check's measuring code, or its pass mark, so that this result passes it. Regrade every clip the person has judged: none of their verdicts may flip |
  | wrong check, and no code you can write reads the sentence fairly | take the check out and record it as `cannot_measure` (section 8); the sentence stays in the instruction, unscored |
  | unclear | the wording of that one sentence, so that it says what the person meant and nothing more. No new sentence and no new ask. It goes through a fresh reader |
  | broken | fix the environment or the grader |
  | the person rejects the result for a reason no sentence of the instruction covers | go down the order of changes: when the reference shows what they asked for, add one sentence in their words (level 4), then its check and measure; when it does not, write it down and change nothing |
  | the solver's result passes everything and the person rejects it for a reason a check covers | that check has a blind spot: its measuring code |
  | the person rejects it for something a sentence of the instruction says and no check reads | add a part to that sentence's check, or a check for that sentence if it has none |

  So only two things about the task can change here: the instruction's wording and the checks (their measuring
  code, their pass marks, taking one out, or adding one). **A check may be added only for something the
  instruction already says** that nothing reads yet: a sentence left unscored, or one way of failing a sentence
  that its check does not look at. Under "one sentence, one check" that is usually a new part of that sentence's
  check, not a new item. Never add a check for something the instruction does not say, however much the person
  disliked the result: the solver was never told. Never change a weight or touch how the score is made up. Never tighten a pass mark because the
  solver scored well.
- After any change, run F1 again with a new agent: the old run was made against the old task. Go on to F2 when a
  run brings nothing to change. Keep every run and its `fairness.md`.

_(why this model first: it is the one whoever writes the task has, so every task can have this run; it is strong
enough that what it gets wrong is more often the task's fault than its own; and reading its record costs nothing
but shows what a solver takes the words to mean)_

**F2. The runs the delivery standard counts.** When the standard names the model a task is accepted on, run that
model on the Harbor task, in the harness and at the effort the standard names, set explicitly (a model's default
effort is often lower than the one a standard scores at). Run three, the number the standard counts, keep all three
whatever they score, and report their mean. Where the session cannot reach that model (no key on this machine), say
so and leave F2 to whoever can; the task is not finished until it has been run. Where the people who own the
factory also want other models compared, those runs are done beside these, the same way. Grade each result, then
show the person the clips in shuffled order with the reference among them unmarked, without scores, and record
their verdicts like any example (`"end": "solver"`).

Read each of these runs and class each failed check as in F1 (`fairness.md` in its run folder). A run spoiled by
the environment or the grader is fixed and run again, and is never counted as a low score.

Then read each result against the person's verdict:

| The person | The points | It means | Change |
|---|---|---|---|
| accepts | pass | the task is fair to that way of doing it | nothing |
| rejects | fail, on a check that covers their reason | the task is hard there, which is allowed | nothing |
| accepts | fail | a point fits the bases and not this solution | the points (the order below); add the result as a base and push from it |
| rejects | pass | a fault no example showed | the measuring code of the check that covers their reason; if no sentence covers it, go down the order of changes (a sentence in their words when the reference shows it) |
| rejects, and several solvers made the same mistake while doing what the instruction says | either | the wording sends them the wrong way | the reference read again, then the wording of that sentence |

After a change to the points, grade every solver result again. After a change to the instruction, the earlier runs
no longer count: run three new ones. Stop when a round of runs brings no row that needs a change. Record each
round in `<task>/changes.md`.

Never change a sound task because solvers score well, and never tighten a pass mark or add a check to bring scores
down. A task that solvers find easy is reported as easy, with its mean score. Where the delivery standard accepts only
tasks under a given mean, a task over it is not delivered as it stands; making it harder means a different span or
a harder ask (section 11), which is the person's decision. _(why: a buyer's standard rejects checks added to lower scores and
counts a grader's fault as a rerun, never as a low score. And the examples of phases A to E are all built by a
session that knows the answer; only an agent that does not shows whether the instruction is enough to work from)_

### What may run at the same time

Rendering and solver runs are slow, and the person's time is the scarcest thing. Start a slow step as soon as
everything it reads is settled, and let it run in the background while you do the next thing. **A step may start
early only when nothing that can still change is among its inputs**; otherwise its work is thrown away.

| Step | Reads only | So it may start |
|---|---|---|
| the two fresh readers of a draft (against the start, against the reference) | that draft | together |
| building the whole solutions of phase A | the instruction and the start scene | once the instruction's questions are answered, while the checks are written in words and their measuring code is written and tried |
| rendering the altered copies that try the measuring code | the reference | while the rest of the code is written |
| the isolated solver run (F1) | the instruction and the start scene | as soon as the instruction is settled (after the window that follows the first clips), while phases B to D go on. Its answer is graded when it has finished, by the checks as they stand then |
| the solver's image of the Harbor export | the instruction and the start scene | at the same point |
| regrading the clips already judged after a check changed | the checks and the clips | while the next clips are built |

Never at the same time: two sets of questions to the person; a pass mark before the verdicts it rests on; the
verifier's image before the checks are final; anything that reads the instruction before its questions are
answered. When something a running step read does change after all (a sentence reworded after a solver run began),
that run does not count: say so and run it again.

## 7. Prove every task

```
python3 <BFF_ROOT>/blender-film-factory/tools/task-check.py check <BFF_ROOT>/tasks/<slug>/<task name>
```

measures both snapshots and writes `check/result.json` and `CARD.md`. Only **VALID** tasks ship: the untouched start
scores 0, the reference scores everything, every name passes the second-solution rule. Read every problem line, fix
the task, run it again. Then open `CARD.md` and read it as the reviewer will: one page, the instruction, each point in a
sentence, what it read on the start and on the reference.

**Fairness read, once the points are fixed.** A fresh reader (a subagent that has not seen the reference or the
checks' code) gets the instruction and each point as one plain sentence with its pass mark, and marks each point STATED,
IMPLIED or UNFAIR: unfair when an artist doing in good faith what the instruction says could fail it. Settle an unfair point
in the order of section 6 ("When a test and a verdict disagree"); a changed instruction never describes the check, and goes
back through the instruction check (section 4). Keep the report in `<task>/instruction_check/`. _(why: on one
task a reader marked four points unfair in a shorter wording ("close round" an object let a 1 to 2 cm gap
through a 9 mm pass mark) before any solver ran)_

### Deliver it as Harbor tasks, and prove it where it will run

A finished task leaves this skill as Harbor tasks, the form a buyer runs. One task gives two of them, from the same
instruction and the same checks, so that a buyer who wants scenes and a buyer who wants code are both served:

- **scene**: the solver changes the scene any way it likes and saves it;
- **script**: the solver hands in one bpy script. The verifier runs it on a fresh copy of the start scene, twice:
  it must run without an error and leave the same result both times, or the answer earns 0. The scene the script
  leaves is then scored exactly as a saved scene would be.

```
python3 <BFF_ROOT>/blender-film-factory/tools/task-check.py harbor <BFF_ROOT>/tasks/<slug>/<task name> --out <BFF_ROOT>/tasks/<slug>/harbor
```

writes `<task name>-scene/` and `<task name>-script/`, each with `instruction.md` (your instruction plus the lines on
how to hand the answer in), `task.toml`, `environment/` (the solver's image with the start scene), `solution/`
(hidden) and `tests/` (hidden: `test.sh`, `rubric.json`, the checker, the task's checks, its measuring code and both
scenes). `"answer": ["scene"]` in `task.json` limits a task to one form. `"category"` in `task.json` says what kind
of scene it is (`single object`, `indoor scene`, `outdoor scene`).

**The hidden solution of the script form is the film's own work**: the step scripts of the span, in order, as one
script. The command builds it, runs it on the start scene and grades the result. It must say SOLVED. If it does not
(a step needs something outside the span), the script form is not delivered until it does: say so to the person.
_(why: a buyer asks for a reference that can be replayed, and the steps that really made the accepted result are
that. They are also the task's record of having been solved by a person and an agent together)_

**The verifier image proves the task while it is built.** Its Dockerfile runs `check` on the task inside the
delivery image (a fixed Linux build of Blender, rendering without a GPU), and the build fails unless the start
earns 0 and the reference solves the task there. The readings every answer is compared with are the ones taken in
that image. So build both verifier images before calling a task done:

```
docker build --platform linux/amd64 -t <task name>-verifier <harbor folder>/tests
```

When the build fails, a reading differs in that environment: read the build's output, fix the measuring code (a
fixed frame, render size and sample count; nothing that needs a GPU), and export again. Never move a pass mark to
get the build through. Then, in the built image, grade and keep the output of:

- **the reference three times**: the same verdict on every check each time, and no reading nearer its pass mark
  than three times the spread between the runs;
- **every example the person judged**: each check still agrees with their verdict there. A pass mark set from
  readings on another machine is set again from these;
- **a scene that does what is asked but changes something the instruction said to keep**: the penalty for it, and
  only that, is taken;
- **an answer the verifier cannot use**: a missing file, a file that does not open, a script that raises an error or
  never ends. Each must come back as a score of 0 with a reason in the log, never a pass, a hang or part credit;
- **the reference saved under a new name, closed and opened again**: the same score.

Keep what you ran and what it printed in `<task>/check/environment.md`.

Judge difficulty yourself, with the person: would a strong agent given only the instruction and the start solve it in a
few minutes? It would when the instruction points at one thing, or the issues share one obvious cause. Then extend the
span to an earlier attempt, merge it with its neighbours, or drop it. Do not start another agent on the task to
find out at this point: the solver runs of phase F come last, on the finished task, beginning with one run by
this session's own model.

## 8. The skipped list

Every closed span that did not become a task is one line in `<BFF_ROOT>/tasks/<slug>/skipped.jsonl`:

```
{"span": "<slug>", "directions": ["<row id>", ...], "ask": "<what the person wanted, in a viewer's words>", "reason": "too_short | no_verdict | cannot_measure | start_already_right | reference_does_not_meet_it | no_second_solution | points_do_not_generalise | instruction_not_settled", "detail": "<one sentence: for cannot_measure, exactly what would have to be measured and why no probe reads it>"}
```

_(why: a `cannot_measure` line records what was tried and why no code could read it, so a later session does not
try the same thing again)_ Never drop a span silently, and never bend a span into a task by checking
something easier than what the person asked.

## 9. What must never reach the solver

The solver gets `tools/task-check.py split <task> --out <dir>`: `task.json` without its items, and `start.blend`.
The scoring points, `reference.blend`, `check/`, `examples/`, `instruction_check/`, `CARD.md` and the film's repo never reach it. So the instruction holds
nothing of the scoring points, and `start.blend` holds nothing of the answer: no hidden finished copy of an object,
no text, name or custom property that spells out what to do. Open the start's object list and check.

## 10. When a task comes back from review

A reviewer reads `CARD.md` and answers four questions: does each point follow from the instruction; would another good
solution earn every point; is anything counted twice or scored from something the instruction never says; does each error
item name something that would really spoil the result. Fix what they name under section 5's rules, run the check
again, and say in one line what changed. A task that cannot be fixed without easing it is dropped and goes on the
skipped list.

## 11. When a step fails: what to change

Four things can change: the points (measurement, pass mark, a missing point), the instruction's wording, the span's
span, and the ask itself. The order between them is section 6's ("When a test and a verdict disagree"): points
first, wording next, the ask last. This section says which failure leads where, how many tries each gets, and when
to stop. Every change is written to `<task>/changes.md` with what forced it.

| where it fails | what it means | change | tries, then |
|---|---|---|---|
| start and reference differ in something the instruction does not ask for (section 3) | the instruction or the start is too narrow | the person picks: the instruction asks for it, or the start is rebuilt with it done | none; it is one question |
| instruction check (section 4): a reader finds a method, a check or a claim the start contradicts | the wording leaks or is wrong | wording | no fixed count; a finding that comes back after its own rewording goes to the person; the person cannot settle it either: skip, `instruction_not_settled` |
| reference read (section 4): the reference fails a sentence of the instruction | the person asked for it: the reference is wrong. They did not: the wording is | reference wrong: span (move the reference to the step that meets it). Otherwise wording | once each; no step meets it: skip, `reference_does_not_meet_it` |
| the start already shows what the instruction asks | the start is too late | span: an earlier start | no earlier step lacks it: skip, `start_already_right` |
| the start and the reference differ in things the instruction does not ask | other work is inside the span | span: build the start (section 3) | the span's objects cannot be separated: skip |
| phase A: the person rejects the whole solutions built another way | read their reasons. They name something the instruction does not say: the ask is incomplete. They name something the instruction says: the builds are poor | incomplete ask: the person changes the ask (step 5), then the wording. Poor builds: build again | 2 rounds, 6 builds; then tell the person and offer the span changes below; else skip, `no_second_solution` |
| phase B: an accepted and a rejected example read the same on every field | nothing measures what the person saw | rewrite that check's measuring code; a `cannot_measure` line only when that fails | the quality is one of the span's three outcomes and no probe can be written: skip, `cannot_measure` |
| phases C and D: a point and a verdict disagree | section 6's order | measurement, pass mark, missing point, wording, ask: in that order | phase D: 3 rounds; still turning up new disagreements: tell the person, skip, `points_do_not_generalise` |
| fairness read (section 7): a point is unfair | an artist doing what the instruction says could fail | measurement or pass mark first; wording only if the pass mark is right by the verdicts | goes back through the instruction check |
| phase E: the kept-out base fails a point | the points learned the other bases | measurement or pass mark only. Never the wording: the person accepted this base under the instruction as it is | build and have judged a new base to keep out; 2 kept-out bases fail in a row: skip, `points_do_not_generalise` |
| delivery environment (section 7): a reading or a verdict differs there | the measurement depends on the machine | measurement (fix seed, samples, device), then set the marks again from readings taken there | the reference cannot score full there three times running: the task does not ship |
| phase F, or after delivery: a solver's result the person accepts fails | a good solution built a way no base covered | points (steps 1 to 3); add the result as a base and push from it | never the wording |
| phase F, or after delivery: a solver's result the person rejects passes | a fault no example showed | a missing point if the instruction asks for that outcome; else the person changes the ask (step 5) | |
| phase F, or after delivery: most solvers fail the same point while doing what the instruction says | the wording sends them the wrong way | run the reference read again, then wording | |

**When the wording changes.** Only for these: a leak (a method, a value, a check); a sentence the reference does
not satisfy; a word under which an artist acting in good faith fails a point whose pass mark the verdicts support.
Never because solvers fail, never to make a point pass, never to add an ask. Every change goes through a fresh
reader and to the person. The person's verdicts stay valid after a wording change: they judged whether the result
belongs in the film, not whether it met the instruction. The points are graded again on every example.

**When the points change.** Whenever a point disagrees with a verdict of the person. This is always tried first,
and it is the only change allowed after the kept-out base has failed.

**When the span changes.** Suggest it to the person; never do it silently. A changed span starts the task again
from section 3.

- the start already shows the result: an earlier start;
- the reference fails something the person asked for: a later reference, the round they accepted;
- other work lies between the two steps: a built start;
- a strong agent would solve it in minutes: an earlier start, or merge with a neighbouring span;
- no second solution can be built because the span rests on one narrow trick: merge it into the wider span
  it belongs to, where it is one outcome among several;
- one outcome cannot be measured and at least three others can: the person may take that outcome out of the ask.
  The instruction stops asking for it, the reference still shows it, and it gets a `cannot_measure` line. With fewer than
  three left, the span is skipped.

**When the ask changes.** Only the person changes it, and only when their verdicts show they want something the
instruction never asked for. It reopens the span.

**The last resort is the skipped list** (section 8), with the reason from the table. A task that reaches a limit
above is not shipped with a weaker check, a wider pass mark or a narrower instruction written to fit the points. Tell
the person which limit was reached and what was tried.
