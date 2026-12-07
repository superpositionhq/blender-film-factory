---
name: blender-film-write-tasks
description: 'How a blender-film-factory session writes the tasks a film ships with, after the film is finished: picking spans of the film''s record, the two scenes, the instruction in the person''s own words, the checks in words, the measuring code written for each task, the person''s verdicts on clips, pass marks, one isolated solver run by the session''s own model read for fairness and repeated until nothing changes, and the bundle sent to the factory''s owners. Contractor mode by default (no Docker, no extra keys); admin mode adds the container, the Harbor export and the runs by the buyer''s model. Use when the person asks for tasks, at the end of a film session after the release, and when a task comes back from review.'
---

# Writing a film's tasks

A task gives another agent one stretch of this film's real work to do again: a scene to start from and a written
description, and nothing else. Checks then score what that agent hands back. Tasks are written after the film is
finished, from how it was really made.

Tasks live outside the film, in `<BFF_ROOT>/tasks/<slug>/<task name>/`. Use this skill and the blender-film-factory
tools only. `T` below is `python3 <BFF_ROOT>/blender-film-factory/tools/task-check.py`.

**Two modes.**

- **Contractor mode (the default).** Everything in parts 1 to 5. It runs on the person's own machine with the
  agent they already use. It needs no Docker, no container and no key beyond the agent's own sign-in. It ends with
  a bundle sent to the factory's owners.
- **Admin mode.** Part 6, done by the factory's owners on their own machine after a bundle arrives, or straight
  after part 5 when the person writing the task is an admin. It adds the container, the Harbor export and the runs
  by the buyer's model. Do part 6 only when the person says they are working in admin mode or the machine config
  has `"role": "admin"`. In contractor mode, never start it and never tell the person it is missing.

Words used here: the **person** directed the film. The **instruction** is the text the solver is given. The
**start** and the **reference** are the two scenes. A **check** is one thing that is scored; its **measure** is the
code that reads it; a **reading** is the number that code gives for one scene; its **pass mark** is the line the
reading has to reach. A **solver** is an agent attempting the task.

## 1. Rules that apply at every step

1. **The reference is what is good.** The person accepted it. Nothing later reopens that, and the instruction
   never asks for more than the reference shows.
2. **The instruction says what the person said, in their words, and nothing else.** The session adds no outcome,
   no quality word, no quantity and no scope. It never describes the reference to make a loose word exact.
3. **Every thing the instruction describes is read by a check, and no check reads anything the instruction does
   not describe, at all times.** That is the whole rule. The unit is the thing described, not the sentence and
   not the word. "Each flame fans outward and upward smoothly, as one soft shape" describes one thing, how the
   flames run from the burner to the kettle, and it needs one check that reads that. It does not need a check
   for "smoothly" and another for "soft": those words say how the thing looks when it is right, and they are
   covered when a result that plainly does not do the thing fails. A reader who reports "nothing reads the word
   X" has found nothing, unless X is a thing of its own. It becomes a thing of its own when the person turns a
   result down for it; then it gets its reading (step 5).
   One sentence can describe three things, each read by its own check or by a part of one, and one check can
   read two short sentences that describe one thing. Do not split or join sentences to make the lists line up.
   "Does the instruction already say this?" is asked of the things it describes, never of whole sentences.
   The one limit: a single thing asked for is not spread over several checks so that it counts for more, and the
   main thing a direction asked for is one +10 check (part 3).
   **What a check has to catch is the plainly bad.** So a thing is
   covered when a result that plainly does not do it fails. Words about how natural it looks ("smoothly", "soft",
   "like a real flame") stay in the instruction as the person said them: they are true of the reference, they
   help a solver, and a word nothing reads can never fail anyone. Where the person has turned a result down for
   such a word and no reading for it survives its trial, that is a line in `known_gaps.md` with the record step
   5 asks for. Anything concrete (where, how many, what colour, reaches or does not reach) is a thing of its
   own and always has a check. **Whenever the instruction changes, at any step,
   the instruction and the checks are matched again before anything else runs**: each new or changed clause has a
   part of a check that reads it, with a measure tried as in step 5, and that measure fails the clip that prompted
   the change and passes the clips the person accepted. No solver run starts, and no result is graded, while a
   clause of the instruction has nothing reading it. When a clause has no measure yet, run the loop of step 5
   ("Building a measure is a loop") until it has one. A clause is given up as unmeasurable only with the person,
   after they have seen what was tried.

   **The same the other way round: whenever a check changes in what it asks, the instruction must already say
   it.** Moving a pass mark, or fixing how a measure reads, within what the sentence says needs no change to the
   instruction. But a new part, a new limit (an upper mark where the sentence only says "some"), or a new condition
   is something the solver must be told: if the instruction does not say it, either the sentence goes in first
   (the order of changes, part 7) or the check does not get it. After every change to a check, read its line in
   `checks.md` beside its sentence and ask: could a result that does what the sentence says now fail this check?
   If yes, one of the two is wrong. The two are kept matched in both directions at every step, not once.
   _(why: a sentence was reworded to rule out a kind of movement the person had rejected, the
   one reading tried for it did not work and was dropped, and a new solver run was started anyway. The description
   then asked for something no check could see)_
4. **A check reads the result, never how it was built.** Another good solution, built another way, passes.
5. **The person reacts; the session analyses.** The person is asked direct questions about things they can see.
   They are never asked to approve a document, weigh checks, or say whether a reason of theirs is a requirement.
6. **Nothing waits on the person's patience.** Every step has a result without them where that is possible, and
   what they are shown is short.
7. **The session does not solve the task and does not brief the solver.** It knows the answer.
8. **How a task is scored is fixed (part 3).** The session writes checks, measures and pass marks, and nothing
   else about scoring.
9. **Stop when a step brings nothing new, not after a count.** No step here has a fixed number of rounds.
10. **Say so when a tool or a rule does not work as written.** Do not work round it silently.
11. **Write every change down** in `<task>/changes.md` with what forced it.
12. **An earlier task of the same film may be read, and what is taken from it is written down.** A second task
    is written on the machine that holds the first, so its folder is there to read. Take from it only what is
    about the film and not about that task's subject: the checks on what must stay (the objects kept, the cameras,
    when each shot begins and ends, no helper shape left visible), the code that finds a named object or renders a
    shot, and the list of spans already used. Copy those files into the new task and try each one again on the new
    task's start and reference before relying on it. Take nothing about the subject: not its instruction or its
    drafts, not its measures of the subject, not a pass mark, not the person's verdicts or clips. Those are settled
    again from the person for this task. List every file taken, and from where, in `<task>/reused.md`; write
    "nothing" there when nothing was. _(why: nobody can stop a session reading a folder beside its own, and
    rewriting the same keep checks for every task is waste; but a pass mark or a sentence carried over was
    settled for another subject by another set of verdicts, and a silent copy cannot be told from work)_
13. **The session uses its eyes to make the checks, and the person makes the final call.** The session can look at
    frames, and so can a fresh viewer it starts. Vision never scores a result: the checks are measurements. But
    everything the session builds while writing the task is looked at before it goes any further: a test clip, a
    blind build, a ladder step, a solution built another way, the drawing of what a measure found, a solver's
    result. For each, three fresh viewers, each alone, say whether it plainly has the thing in question, plainly
    does not, or is unclear.
    - *Plain either way:* settled without the person. A test clip that does not show its fault is rebuilt. A build
      that plainly fails something the instruction says is knocked out. A measure that calls a plainly bad clip
      fine, or a plainly good one bad, is changed and tried again. A try that plainly does not work is dropped
      and the next one made.
    - *Unclear, or the viewers split:* this is what the person is for.
    The person is shown what has come through that, for the final call: the candidates that look right to the
    viewers, and the unclear ones. They are never shown every attempt. "Plainly" means all three viewers gave the
    same answer; two against one is unclear. A viewer saying a clip looks right never makes it accepted: only the
    person accepts a result, and pass marks are set only from what they accepted. Every clip knocked out is one
    line in `examples/knocked_out.jsonl` (the clip, what the viewers said, the sheet they saw), and the status
    line says how many were knocked out, so the person can ask to see any of them. A knocked-out clip is still a
    test of the checks: its prediction is compared with what the viewers said, marked as the viewers' answer and
    not the person's.
    _(why: a person was shown page after page of attempts, most of which anyone could see were wrong, and asked
    for a verdict on each)_

## 2. How to ask the person

The person knows the film and nothing about tasks, checks or solvers.

- **Say once, in two sentences, why you are asking.** "I am turning your notes on the flame into an exercise for
  another AI: it gets the scene as it was before those notes and has to fix it from a written description. A few
  things in your notes could be read two ways, and I want the description to say what you meant."
- **Use the film's words.** "The close-up of the flame", "the finished version", "the other AI". Never "scope",
  "span", "instruction", "reference", "check", "verdict", "outcome" or a direction's row number.
- **One question, one decision, about something they can see**, with the picture or clip beside it. Quote their
  own words back when the question is about something they said.
- **Say what you will do if they just say yes.** "The flame is also in these three wider shots. I will ask for it
  to look right in all of them. OK?"
- **Ask only what changes what you will write.** Where the record answers it, do not ask.
- **Number the questions.**
- **Every time you hand the person something to look at, say first where things stand, in one or two lines and in
  their terms.** How many of the four things are done before the other AI gets its real try, which are left, and
  what this page settles. "Three of four done. Left: one fault you named that my measuring still misses. This
  page tests the fix." After the real try has started: "The other AI is working (about 40 minutes). Meanwhile
  this page ...". After it: what its result showed and whether that was the last step. Never leave them
  answering pages with no idea how many are left. _(why: a person answered nine pages over seven hours with no
  sign of how near the end was)_
- **Never ask for approval of a page.** Find the real decisions in it and ask those. When they are answered, say in
  a line or two that it is settled and where the file is.
- **When an answer contradicts one they gave before, point it out and let them correct it.** "You accepted this
  one, with every other flame removed, and turned down the 16-tongue one for its gaps. Did you mean that?" Act on
  the answer only after they reply. _(why: one mis-click removed a whole check before it was corrected)_

**Questions with clips or pictures go on the factory's page**, the same in every agent:

```
python3 <BFF_ROOT>/blender-film-factory/tools/ask-page.py <task>/ask/<name>/questions.json
```

It prints an address on this machine; open it in the agent's browser pane if there is one, and give the person the
address. Each answer is saved to `answers.json` the moment it is given. Three kinds of question: yes or no, a
ladder, a choice between named options. Nothing on the page they do not need, nothing to copy back to the chat, and
do not write a page of your own. One page at a time.

**The person says whether it looks right. Whether it does what was asked is not theirs to work out.** The
question on a clip is "Does this look right to you?", never "does this meet the description" or "for what you
asked". Nobody can keep twenty statements in mind over a two-second clip, and what they answer is whether it
looks right whatever the question says. Their yes means "this looks right to me". It does not mean the clip did
everything the instruction says.

**So every judged clip is also read against the instruction, by a fresh reader, in the background.** The reader
gets the instruction and frames of the clip (and the clip, for movement), not the person's verdict, not the
checks and not the reference. For every thing the instruction describes about the result, it writes **done**,
**not done** or **cannot tell**, with what it saw. Save it as `examples/statements/<clip>.md` and in the clip's line of
`examples.jsonl` as `"statements"`. The person never sees it. Then there are three views of each clip, and where
they differ says what to change:

| The person | The reader, statement by statement | The checks | It means | Do |
|---|---|---|---|---|
| looks right | all done | pass | nothing is wrong; built another way, it is the fairness evidence | nothing |
| looks right | all done | one fails | the check is wrong: it reads how the reference was built, or is too strict | its pass mark, then its measure |
| looks right | one not done | either | **that statement asks for more than the person needs** | loosen the words to what the clips they accept have in common, in their words, with one direct question; its check follows the words. Do not build a reading for the stronger wording |
| looks wrong | all done | pass | the instruction is short of something, or it is taste | step 11, case D: the two tests, or a known gap |
| looks wrong | one not done | pass | the check for that statement reads too little | its pass mark, then its measure, then a part added |
| looks wrong | one not done | fails | nothing is wrong | nothing |
| either | cannot tell | either | the statement cannot be seen in the shots given, or is too loosely worded to see | reword it to something a viewer can see, or ask |

When the reader and the person seem to disagree about the same thing, the person's eye decides what looks right
and the reader decides only what the words say. _(why: a person accepted two flames that fanned outward nearly
straight. The instruction said the flames "have some curve". Their yes was taken to mean those flames met the
instruction, so a reading for curve was built over an hour, and it failed the flames they had accepted. A reader
ticking the statements off against those two clips would have written "curve: not done" at once)_

**Whenever the person turns a clip down, ask what the film's version gets right on that point.** Always, not only
when a check is hard to write. Give every clip that is not the film's own a `"compare"` (the film's own clip,
labelled). When they say No and have said what looks wrong, the page shows the film's version beside the one
they turned down, quotes their own words back, and asks about that same point: "You said this is wrong with the
other one: 'two distinct shapes'. On that same point, what does the film's version get right?" The question is
always about the one thing they just named, never the film's version in general: a general question gets a
general answer ("it looks more real") that says nothing about the fault. When you ask it yourself in the chat,
or again later, ask it the same way, with their words quoted and both clips in front of them, and say in one
line why they are being shown a clip they have already judged. Until then the film's clip stays unmarked among
the others.
Their answer is saved as `"right"`, beside what they found wrong (`"note"`), and both go into
`examples/examples.jsonl` and `instruction_check/person_words.md` in their words.
- What they found wrong says one way of failing. What the film's version gets right says what is wanted, and one
  such statement rules out many ways of failing. Use it first.
- It is the person's own words about what is wanted, so it can be the source of a sentence in the instruction
  (step 11, case D, after both tests), or it can show that a sentence already there has a check reading too
  little (case B: the check gets a part). The order of changes decides which.
- Take it as they said it. Do not ask them to be more exact about a shape or an amount: "curves outward and then
  up" is what a viewer sees; an angle or a length is a recipe for the film's own version. This is about what the
  person is asked, not about what you measure: their loose word still gets a reading, built from what the film's
  version does (step 5). And it does not stop the one question step 3 requires when a reading of their words
  gives a picture they have already turned down: ask that with the two pictures, never as a request for a
  number.
_(why: a person turned down a result for looking like "two distinct shapes" and could not say more. Every question
they had been asked was about a fault. Faults are without end; what the film's flame did right was one thing)_

**No answer is worked out from where the person clicked.** Every clip that needs an answer has its own buttons,
and each button's text says what pressing it means for that clip ("Looks right", "Doesn't look right"). Never ask
the person to click "the first one that..." or "the last one that...": a click on clip 1 can mean "this is the
last good one" to them and "this is the first bad one" to the page. After each answer the page says in words what
it recorded ("1 and 2 look right; 3 and 4 don't look right"), so a wrong reading is seen at once. A ladder works
this way: the person answers each step for itself. In the question, say what changes along the row and in which
direction ("A few flames get taller from left to right. Which of these look right?"), and with `"right"` and
`"wrong"` give the buttons the property's own words where they are plainer ("Fine", "Too tall"). When the answers
do not run in order (a "right" after a "doesn't"), the steps do not get steadily worse to their eye: the ladder
or the reading behind it is wrong, and no pass mark is set from it. _(why: a person asked to "click the first
clip that no longer looks right" could not tell whether clicking clip 1 accepted it or rejected it)_

## 3. How a task is scored (fixed; never decided in the session)

- Each check has a weight. It says how much the thing the check reads matters to the person:

  | weight | the thing the check reads |
  |---|---|
  | +10 | the person would turn a result down for this alone |
  | +7 | it counts against a result, but they would not turn one down for this alone |
  | +3 | a small thing: a qualifier on something already checked (how tight, what angle, how even), or anything on a secondary object |
  | -7 | something the instruction said to keep was changed |
  | -3 | a lesser fault the fix tends to bring with it |

- **Weights are provisional until the task is handed over.** When the checks are first written (step 4) give
  +10 to the main thing each of the person's directions asked for, +7 to anything else they said in so many
  words about the main subject, +3 to qualifiers and secondary objects. That is enough to prove the task and
  score the early runs: with a dozen checks, a weight moves a score very little. Do not patch them check by
  check as the task changes.
- The rules about how the weights balance (at least two +10 checks, at least one error, the errors together
  under half of the positive weight) are rules of the delivered rubric. Before hand-over the checker only warns
  about them: they never stop a task being proved or a solver being run. Do not regroup checks, move a check
  to the other side or change a weight to quiet that warning before step 12.
- **They are settled once, in step 12**, from the clips the person judged and one page where they say how much
  each thing matters, and they are frozen with the task. A weight is never changed because of a score.
- Score = (weight earned, less the weight of any error) / all the positive weight, from 0 to 1.
- Every check earns all of its weight or none. There is no part credit: with many checks, a result that is
  nearly right already scores nearly full.
- Solved: score 0.9 or more, every +10 check passes, no error of -7.
- A check with several readings has `parts`: it passes when every part passes, and earns nothing until then.

The checker does the sums. The person is never shown a weight, a score, a pass mark or the word "check", and is
never asked about any of them. They are asked one thing, in step 12 and in their own terms: how much each thing
in the instruction matters.

## 4. The steps

Do them in this order. Part 5 says which may overlap.

**The task that is delivered is the one answered with a bpy script.** A task is saved in two forms from the same
instruction and checks: the solver hands in one bpy script, which is run on a fresh copy of the start scene, or
the solver saves the scene. Both go into the bundle. The script form is the one tested all the way through:
every solver run of step 7 and step 11, the sealed run and the buyer's model's runs (part 6) are script-form
runs, and the task is finished when a script-form run ends it (step 11). The scene form is kept beside it and
run only when someone asks for it. Blind builds (step 6) save the scene, since they are only material to look
at. _(why: the buyer asked for Blender work written as bpy code; a task proved only on saved scenes had not
been tested in the form that is delivered)_

**The first aim is a real solver run on checks you can trust enough.** Steps 1 to 6 exist to get there, and they
are not where the checks are finally judged: a solver working alone from the instruction brings the faults that
matter, and no clip made before it does. So do not polish the checks on round after round of blind builds. Keep
`<task>/ready.md` from step 5 on, with these four lines and "yes" or "not yet, because ..." against each:

1. The untouched start scores 0 and the reference scores 1 (`T check` says VALID, on the provisional marks).
2. Every fault the person has named on a clip has a check that said "not met" on that clip.
3. No check says "not met" on a clip the person accepted.
4. The last page of clips named no fault that was new, and no prediction on it was wrong.

**The moment all four say yes, start the solver run (step 7).** Do not wait for an accepted alternative, a ladder
or a tidier measure: write in `ready.md` what has not been shown (for example "no result built another way has
been accepted") and go. What is still open is worked on while the solver runs. The solver's result is then the
test of the checks (step 11), and it is read the same way as every clip: prediction first, the person's answer,
fault by fault.

### Step 1. Pick the spans

```
T spans <BFF_ROOT>/films/<slug>
```

writes `tasks/<slug>/SPANS.md`: every step in order with the direction it served, the person's directions and
verdicts in their words, and the runs (neighbouring steps on one direction, with the scene saved before and after).

A **span** is the stretch between two scenes. It is a task when: every step in it was directed by the person; the
person accepted where it ends (a verdict after its last step and before the subject changed again); it asks for at
least two things a viewer would notice or took several steps; and at least three checks can be written for it.

1. Group the directions by subject: two are one subject when one cannot be fixed and judged without the other.
2. For each subject list its runs and the verdict after each.
3. **Join the runs of one subject.** Prefer one task for everything the person directed on a subject, from before
   its first run to its accepted last. A late run alone starts from a scene where most of the work is done.
4. **A task whose reference is close to its start is too easy.** Look at both side by side. If most of what makes
   the reference right is already in the start, join more runs or drop it.
5. Too small alone and not joinable: widen over neighbouring runs (everything directed inside is then part of the
   ask), or drop it.
6. For the next task, exclude subjects already used and any candidate that reuses their changed steps. For a
   task made by joining runs, compare the actual edits in each run. A saved scene can end one task and start
   another. Keep previous selections in `tasks/<slug>/spans_chosen.md` and distinguish unused candidates from
   tasks already started.
7. Pick one unused candidate you expect to be hard to recreate. Use the film record and the comparison in
   item 4. For example, the director may have rejected several attempts because a change looked right in one
   shot and wrong in another, or because two moving things needed to work together. Record the steps, directions,
   accepting verdict, why you chose those endpoints, and what makes the work difficult in `spans_chosen.md`.
   Record which runs you left out and why. Solver runs later test the difficulty.
8. Tell the person in one sentence which part of the film you are starting. Go straight to step 2 without asking
   them to choose a subject or approve the selection. If no suitable unused candidate remains, say so and stop.

A span that cannot become a task is one line in `tasks/<slug>/skipped.jsonl` (part 7). Fewer tasks is fine.

### Step 2. Make the two scenes and prove the start is clean

- The reference is always a scene the film saved.
- The start is a scene the film saved (`T snapshot <film> <task name> --start <step> --reference <step>`), or, for
  joined runs, a scene **built forwards**: `T snapshot <film> <task name> --reference <step> --leave-out <the
  subject's steps>` runs the film's own step scripts in order without the subject's steps. Never make a start by
  taking the finished scene and putting things back: a `.blend` file keeps data nothing uses, and the finished
  material stays inside it.
- `T leftovers <task>` must say START CLEAN.
- Compare the two scenes object by object and write `start_build/differences.md`. An object no left-out step
  touched must read the same in both; one that does not was made differently by the rebuild (a step that is not
  repeatable): give it the film's own shape with `tools/blender/take_from_reference.py` and note it.
- Render the start and look: the fault the person named must be there.
- **A difference the person's directions do not cover** is one question to them: ask for it too, or have the start
  already carry it. Say which you would pick.

### Step 3. Settle the instruction

1. **Ask the person** whatever their recorded directions leave open: which objects and which shots their words
   cover; what must stay as it is; which of two things they said at different times counts; and, for a loose word
   where two readings would look different on screen, a few more of their own words (an open question, never
   sentences to confirm).
2. **Draft it**: what is wrong now, then what is wanted, then what to keep, then the closing line (everything is
   made in the scene, no placeholder shapes left visible, the file still opens and renders).
   - Only what a viewer sees. No method, setting, tool or value the person did not say.
   - **Say what is wanted, not what is not.** "The flames curve outward and up", never "the flames do not shoot
     straight up". A "do not" names one way of being wrong, leaves open where it applies and what to do instead,
     and tells the solver about a mistake it has not made. When the person's words hold both a wanted thing and a
     "do not" ("they have some curve to them, they do not shoot vertically upwards"), write the wanted thing so
     that it also covers what the "do not" ruled out; do not drop the meaning of either. When they gave only a
     "do not", do not ask them where it applies; ask what the film's version does there (part 2) and write that. Keep lines ("leave the
     kettle as it is") are the one place a "do not" belongs.
   - Name what the start already has by the name it has there. Never name something the solver must add.
   - Nothing about checks, and nothing about how the answer is handed in.
   - Every "wanted" sentence and keep line names its source in `instruction_check/sources.md`: the direction and
     the person's words. A sentence with no source comes out or becomes a question.
3. **Two fresh readers, at the same time.**
   - *Against the start.* Given the instruction, the person's directions in their words, and the start as rendered
     (the clip too when the instruction says anything about movement). It lists: (1) methods or values the person
     did not say; (2) anything about checks or limits on how to work; (3) asks left out or added; (4) words two
     artists would read differently; (5) statements about the start the picture contradicts. Tell it that the
     keep list and the closing line are part of the ask and not findings. For kind 4 it says what each reading
     would look like on screen.
   - *Against the reference.* Given only the instruction and the reference (clip, and stills from two other
     angles). It lists every sentence the reference does not satisfy.
4. **Every finding is repaired. None is noted and passed over.** Write each one in
   `instruction_check/findings.md` with what was done about it, which is one of three things:
   - *reworded*: kinds 1, 2, 3 and 5, and a conflict between two sentences. For a word or sentence added that the
     person did not say (kind 3), take it out or put their own words in.
   - *asked*: a kind 4 finding where the two readings would look different on screen. Ask the person for a few
     more of their own words, with the clip beside the question, and put those words in. Always ask when one of
     the readings gives something the person has already turned down, or when the reference satisfies the sentence
     on one reading only.
   - *no difference on screen*: a kind 4 finding where both readings give the same picture. Write why in one line.
     This is the only way a finding is closed without a change.
   Where the reference does not show what a sentence asks, settle it with the person now: their words change to
   what the reference shows, or that part comes out. Never leave it for later clips.
5. **Read again after every change.** A new reader gets the instruction as it now stands, the whole of it, after
   each rewording, however small (three words taken out is a change). Go on for as long as the findings are new
   and fewer. A finding that comes back after its own rewording goes to the person.
6. The instruction is settled when every question is answered and the last reader's findings are all closed in
   `findings.md`. It is not yet frozen: step 6 has one window.

**This step is run again in full whenever the instruction changes later**, at any step and for any reason: a
sentence added after a verdict, a word changed after a solver run. Both readers read the whole instruction, never
the new sentence alone, since a new sentence can pull against an old one. Then the check of the list in step 4 is
run again by a fresh reader for every sentence that changed and its check, and the words of each check are matched to the new wording with no number in view (step 10). The pass marks
are tested on the next result built from the new wording, not by a reader and not by a build made for the purpose.
Then step 4a is run again, so the changed wording is cut back to the least it can say. Until all of that is done and every
finding is closed, nothing is re-proved, regraded or sent to a solver on the new wording, and the person is not
told the wording passed. When telling the person, name every finding and what was done about it in a line each.
_(why: a sentence was added after a verdict and one reader was run on it. The reader said the sentence could be
read two ways, that one reading gave a look the person had already turned down, and that the reference satisfied
it on the other reading only. The session fixed a different, smaller finding, did not read again after the fix,
and reported that the sentence had passed)_

### Step 4. Write the checks in words

`<task>/checks.md`, from the instruction alone: a check for each thing asked for under "what is wanted", clause by
clause, and one per keep line. For each: what a reviewer looks at and in which shot; what passes and what fails,
in words, with no number; the words of the instruction it reads; its provisional weight (part 3).

- Things that are one want seen from several sides (it leaves sideways, it curves, it does not go straight up)
  are parts of one check. Things that are different wants are different checks, whether or not they share a
  sentence.
- Something the start already half meets is still one check, with parts.
- A check that could only pass on the start as a whole becomes an error of the same size (+7 becomes -7).
- Every result scored from a picture also has a check that the thing is really in the scene, seen from another
  side, and is not a flat picture facing the camera.
- Checks are measured. A model may be asked one plain fact a picture shows ("is the cup on the table"), never
  whether something looks good, and such questions carry at most a fifth of a task's weight.
- What must stay is an error check on each thing the instruction said to keep. Keep those few: one check for
  the objects and effects that had to stay, one for the cameras and when each shot begins and ends, each with a
  part per thing. A scene with a lot to keep otherwise ends with more error weight than work.
- Something the person asked for is never an error check, even when a result can get it wrong in an ugly way:
  a result that fails it loses that thing's credit. Errors are for what was already right and got broken, and
  for faults the fix tends to bring with it.

Check the list with a fresh reader, given the instruction and the list. It marks in the instruction every thing
described about the result (the thing, not each word that colours it) and names the check that reads each; any
left unmarked has no check.
It names for each check the words it reads; any check with none scores what was not asked. Then it answers for
each check: could a result that does what the instruction says fail this? could one
that does not do it pass? Either "yes" is a rewrite. Ask the person only where a check follows from their words
without being said in them.

### Step 4a. Say no more than is needed

The instruction as settled in step 3 says everything the person said. A solver handed all of it has little to
work out. So before anything is built or run from the instruction, and again every time the instruction or a
check changes, cut it down to the least it can say while every check still reads something it says.

1. **Keep the full wording.** Save the settled instruction as `instruction_check/instruction_full.txt`. It and
   `sources.md` stay the record of what the person said. The shorter wording is what the solver gets.
2. **Draft the shortest version.** One sentence for everything the real thing settles by being real ("the
   flame looks and moves as a real one does"), naming the properties it covers and no more. One plain sentence
   for each thing that is a choice of this film and not a fact about the real thing: those are the things a
   knowledgeable solver could do otherwise and still be right. Shorten "what is wrong" to a line. Leave the keep
   list and the closing line as they are. Add no number, method or tool, and say nothing the person did not say:
   the short version says less than they did, never something else.
3. **Three fresh readers at once, words against words.** Each gets the draft and the checks in words, with no
   number in them (step 10 says why). For each check it gives: the words of the draft the check reads, or
   "none"; whether a result that does what the draft says, and that someone who knows the real thing would call
   right, could still fail what the check asks; whether that result is a likely way to do the job or far-fetched;
   and the fewest words that would close it.
4. **Two of three.** A check counts as not covered only when at least two readers say a likely result fails it,
   or two say no words read it. One reader alone is noise: three readers of one draft disagree on about a third
   of the checks. For each check not covered, put back the fewest words, taken from the person's own
   (`sources.md`).
5. **Read again with three new readers. Stop when no check is flagged by two.** At most three rounds. Each
   round's words pull the draft back toward the full one, so a check still flagged after three rounds gets its
   sentence from the full wording and the loop ends.
6. **Then the readers of step 3 on the result**: against the start, and against the reference, which must
   satisfy every sentence that is left. Close every finding as step 3 says.
7. **Show the person once**, the short version beside the full one: "This is what the other AI will be given.
   Is it still what you want?" Their answer is the last word; put back anything they miss.
   Skip this confirmation when repeating this step during the blind-build review in step 6.
8. Keep each round in `instruction_check/shorter/round_<n>/` (the draft, the three readers' tables, what was
   put back and why).

Run it again, from the wording then in force, whenever a sentence is added, reworded or taken out, and whenever
a check is added, taken out or made to read something else. Nothing is built, graded or sent to a solver on a
wording that has not been through it.
_(why: the first task's instruction ran to ten lines of what was wanted. Cut to one line it left five of
thirteen checks with nothing to read, the five where the film was a choice and not just realism. Put back by
this loop it came to six lines, passed the readers, and the buyer's model scored lower on it than on the ten)_

### Step 5. Write the measure for each check

Each task carries its own measuring code, in `<task>/measures/<name>.py`:

```python
def measure(q, tools):
    """The check's sentence. What this reads, on what, in which shot, in what unit."""
    return [{"at": "mid", "gap_cm": 1.4}]
```

`tools` gives `bpy`, `scene`, `np`, `pick`, `shot_list`, `camera_of`, `frames_of`, `render_still`, `render_mask`,
`read_picture`, `hsv_of`, `pictures` and `exclude` (the start's object names). Use it in an item with
`"measure": {"probe": "script", "file": "measures/<name>.py", "field": "gap_cm"}`, or under `"parts"`.

A good measure:

1. reads one check;
2. **reads what the film's camera sees**, in the shots the instruction covers, for every check about how the
   result looks: shape, size, colour, movement, how many, where. Something hidden behind another object in every
   shot counts neither for nor against. A measure may hide an object to find its subject (the kettle, to locate
   the flames), and then scores only the pixels the camera shows with everything back in place. The scene itself
   is read for two things only: that the thing is really there in three dimensions and is not a flat picture
   facing the camera (step 4), and that what had to stay is unchanged. Never object counts, names, modifiers or
   keyframes. _(why: a check for a few flames standing too tall read the flame with the kettle taken away, counted
   flames the camera never shows, and scored clips as very different that looked the same to the person)_
3. finds its subject without the solver's names: by a name the start has, by place, by being new, by the pixels;
4. returns numbers a person can picture, and contains no pass mark;
5. gives the same number every time on any machine: fixed frames, render size and samples, no randomness, no GPU;
6. says so when it cannot read (`{"found": false}`), never a guessed zero;
7. **is tried before it is trusted**: on the start and the reference the readings differ the right way; in a copy
   of the reference with its subject changed by hand the number moves; with something else changed it does not.
   Keep the trial in `measures_trial/`.

**A provisional pass mark, so the check can say met or not met from the first clip on.** Rule 7 has already
read the measure on the reference and on a copy of the reference with the subject changed by hand, and the
start gives a third reading. Put the provisional mark midway between the reference's reading and the nearest of
those bad ones (the hand-changed copy, or the start where the start can be read). Write it in
`measures_trial/<check>/provisional.json` with the three readings it came from. It is a working line, not the
task's pass mark: it exists so that step 6 can record a prediction before the person answers. Step 9 replaces
every one of them with a mark from the results the person accepted.

**Building a measure is a loop, and the session runs it without the person.** Any property a viewer can see in a
clip can be measured. When the first reading does not work, do not stop and do not fall back on the clips the
person happens to have judged. Make the test material the property needs, and iterate:

1. **Say the property as a difference a viewer sees, from the two clips in hand.** "The tip moves sideways while
   the flame's length stays the same" against "the length changes while the tip stays over the same place". Do
   not start from the dictionary meaning of the person's word ("curve" as distance from a straight line). Start
   from what the reference does and what the turned-down result does, in numbers you already have: put the
   readings of the checks nearest to it side by side for both, along the whole subject (the angle at every
   height, the width at every height), and say the difference in those terms ("the angle rises steadily from the
   holes to the kettle" against "it jumps to straight up and then to flat"). The first reading to try is usually
   a new figure taken from data another check already reads.
2. **Build test clips made for it.** Take each accepted solution and make versions with the fault put in on
   purpose, at several strengths, and versions without it: the same scene with only that one thing changed. Do it
   on every accepted solution, however differently they are built. These clips are yours; the person is not asked
   about them.
3. **Look at them.** Open frames from each test clip yourself, side by side and in sequence, and confirm the fault
   is plain in the ones meant to have it and absent in the others. A test clip that does not show the fault to
   the eye is rebuilt.
4. **Write a reading, run it on all of them, and look at where it is wrong.** For each clip it puts on the wrong
   side, open the frames again and find what the number is really responding to. Change the reading, not the
   clips. Use whatever picture analysis the job needs with what Blender ships (numpy): how each part of the picture
   moves between frames and in which direction, how a shape's outline changes, the path a bright tip takes, how
   often a change reverses, measured per part and not for the whole frame.
5. **Repeat from 4** until one reading puts every with-fault clip on one side and every without-fault clip on the
   other, on every accepted solution, and still passes rule 7. Then run it on the results the person turned down
   for that fault: they must fall on the fault's side.
6. **Only then show the person**, as one ladder on the page, to confirm the reading draws the line where their eye
   does.

**Look before you measure, and look before you ask.** The session can see pictures, and so can a fresh reader it
starts. Use that at three points, and keep each sheet and each answer in `measures_trial/<check>/looking/`:

- *Before the first reading.* Put frames of a result the person accepted and one they turned down for this thing
  side by side, unlabelled, a strip of frames in order for anything that moves. Give three fresh viewers the
  person's own words and the two sheets, and ask which one has the thing and what in the picture told them.
  When they pick the right one, what they say they looked at is the list of readings to try, in their order.
  When they cannot, the difference is not in those frames: change the frames (another moment, another shot,
  the subject alone) before writing any code.
- *After every reading.* Draw what the reading found on the frame it read: the edge it traced, the patch it
  counted, the points it compared. Open that picture for every clip the reading put on the wrong side. Either
  the drawing misses what a viewer sees (fix what it reads) or it finds it and something else moves the number
  (height, speed, brightness, how much of it there is). For each such thing, build a pair that differs only in
  that and require the reading to stay on the same side for both.
- *Before the person is asked anything about this thing* (rule 13). Three fresh viewers answer first, each alone,
  from the sheet and one plain question of fact. Where all three agree, that is the working answer: use it to
  knock a reading out or keep it, and try again, without the person. The person gets one page when a reading
  has come through all of that: the clips the viewers split on and the reading's line among them, each with
  "does this one have it?". Their answers are the final call and are labels: write them in
  `measures_trial/<check>/labelled.json` beside the viewers' answers (kept apart), and run every later reading
  on all of them at once.

The person is asked for labels on clips, never to look at an experiment, approve a reading or decide what the
checks should do about it. A measure that is still being worked on is the session's work: say in the status line
that it is and what is left, and carry on without them. _(why: a session tried a dozen readings of steam that
looked enclosed, showed the person a page after most of them, and then asked whether to go on with a gap. Three
viewers given the question had agreed with the person on seven of nine clips without the person being there)_

Keep every attempt, its test clips and where it failed in `measures_trial/<check>/`. The loop does not give up
after a number of tries. It changes course in two cases:

- **A reading works on the test clips and disagrees with the person.** It moves the right way on the clips built
  to have the fault, and still puts a result the person turned down for that fault among the accepted ones (or the
  other way round). The property being measured is not the one the person saw, and more readings of it will not
  help. Ask the person one plain question about what they saw, with the clip beside it ("you said the tips were
  too wide: is it how wide they are, or their shape?"). Their answer may name a different property, which gets its
  own sentence and its own loop. Try once more with the answer; if that reading disagrees with them too, go to the
  question below.
- **Five different kinds of reading have failed.** Different means a different thing read from the picture (how
  far an edge travels, where a tip is, the shape of an outline), never a new setting on an earlier one. Failed
  means it does not separate the test clips, or the clips the person accepted from the ones they turned down for
  this.

**Then ask a model about the picture** (a judge item, `docs/task-check.md`) in place of measuring code:

1. One plain question of fact about named frames, answered yes or no or on a short scale, never whether something
   looks good. For movement, give it several frames side by side in order.
2. It is tried like a measure: on the purpose-made test clips, on every clip the person has judged for this
   property, and on the ladder. It must agree with the person on every one.
3. Ask each clip three times. A clip that gets different answers fails the trial.
4. Only for +7 and +3 checks, and all such questions together carry at most a fifth of the task's weight (step 4).
5. Say in `changes.md` that the check is answered by a model and what was tried before it.

**A thing the instruction asks for is never handed over unchecked.** There is no "known gap" for something the
person asked for and turned a result down for: the task waits and the loop goes on. Do not ask the person
whether to go on with a gap. `known_gaps.md` is only for what the instruction does not say (step 11).

**Giving up is the last step and has a record.** Something the person asked for leaves the instruction only when
`measures_trial/<name>/NOTES.md` shows all of this:

- the property said as in point 1, with the reference's and the turned-down result's figures side by side;
- five different kinds of reading, each with its test clips, its figures and why it failed, or a reading that
  worked on the test clips and disagreed with the person, with the question put to them and their answer;
- the question to a model about the picture, with its trial.

- the three looks above, with the sheets: what the viewers said told the clips apart, the drawing of what each
  reading found, and the labelled clips.

One failed reading is one failed reading. It is never a reason to take words out. **Taking a statement out is not
a way to make the instruction and the checks match** (rule 3): when a reader says nothing reads a clause, the
answer is the loop, and the next run waits for it. A step that would remove the person's words without that record is not done: go back into the loop. Then, with
the record, show the person the ladder and say plainly that nothing checks this property; the only thing they
are asked is whether those words stay in the description, and while they stay the task is not handed over.
_(why: a person said the film's flames "have some curve to them". One reading was tried, how far the edge bows
from a straight line; it failed; the words were taken out of the instruction and written down as a gap. The
session's own reader had already measured the film's flame rising from 25 degrees at the holes to 60 under the
kettle, and the check next to it already read the angle at every height)_

If the model fails that trial too, show the person the ladder and say plainly that nothing checks this property.
`cannot_measure` (part 7) is written only with the person, after they have seen what was tried, and it means the
sentence comes out of the instruction. _(why: a session tried four readings of a
swaying flame against the handful of clips the person had judged, found none separated them, and took the sentence
out. It had never built a flame that swayed on purpose and one that did not, so it had nothing clean to test
against, and the fault it could not measure was the one the person had just rejected a result for. Later, nine
readings of "tips too wide" all responded to widened test flames and all read the rejected flame as narrow: the
person had meant something else, and one question would have found that at the second reading)_

### Step 6. The first clips: blind builds

What the person sees first is attempts made **without knowing the answer**. A solution you build yourself comes
out like the reference, because you have seen it, and a copy of the reference with one thing changed keeps the
reference's shape. Neither shows the faults a solver brings. So the first clips come from blind builders: the
same fresh agent as the solver run, given the instruction, the start and one line that pushes it somewhere a
solver might go by itself.

```
T solve <task> --nudge "<one line>" --kind method|reading|unsaid
```

It needs no checks. **Start the builds the moment the instruction has been through step 4a, one at a time, in
the background, and write the measures (step 5) meanwhile.** Never several at once: the person's machine is theirs. Each
is one pass with a time limit, so six fit inside the time steps 4 and 5 take.

**The nudges come from three lists, never from what the reference looks like.** Write the candidates and what was
picked in `builds/nudges.md`.

1. **Built another way** (`method`). The ways Blender makes something a viewer sees: a mesh; curves; a volume;
   particles or hair; a material on simple geometry; geometry nodes. Cross off the way the reference was made
   and any that cannot make the subject. Nudge: "Build the flames as a volume." Take the two furthest from the
   reference's way.
2. **Read another way** (`reading`). The readers of step 3 listed the words two artists would read differently
   and what each reading looks like. Nudge: "Read 'slightly' as barely at all." Take the two words whose readings
   look most different on screen.
3. **Where the instruction says nothing** (`unsaid`). A fresh reader goes down this list of what a viewer can
   notice about the subject and marks each "said" or "not said" by the instruction: overall shape; width and
   proportions; size; how many; spacing; where it is; colour; brightness; how see-through; edges; how it moves;
   how fast; how regular or varied; whether it reads as one piece; how it meets what it touches. Rank the "not
   said" ones: first those plain to see in the main shot that also read differently between the start and the
   reference (`start_build/differences.md`), since the film's maker changed them and nobody asked for it. Nudge:
   "Do everything asked. Nothing is said about width, overall shape or how even the sizes are: on those, do not
   do the ordinary thing." Two or three things to a builder, two builders. The builder never sees the reference,
   so it cannot steer toward it or away from it.

**From the builds to the page.** As each build lands, open a frame. Drop a build that failed or is unfinished.
Put the rest through rule 13: a build three viewers each say plainly fails something the instruction asks for
is knocked out and recorded, with the checks' prediction beside what the viewers said. From what is left keep
about five: the ones that differ most from the reference and from each other, to the eye.
Render clips for those only and show them on one page with the reference among them, unmarked: "Does this look
right to you?", and after a No what looks wrong and what the film's version gets right
on that point (part 2).

**Predict before the person answers.** By then the checks exist, each with its provisional mark (step 5). Before
the page is shown, read every clip on it and write `builds/predictions/<page>.json`: for each clip and each
check, the reading, the provisional mark, and met or not met; and for each clip which things the checks say are
wrong with it. Have a reader tick the statements off against each clip too (part 2). Nothing in this file is
changed after the person has answered.

**Then compare, fault by fault.** When they have answered, write `builds/predictions/<page>.md`: one row per clip
with what the person named, which checks said not met, and for each thing they named whether its own check
said so. A clip the person and the checks both turn down for different reasons is not agreement: the check for
the thing they named passed, and that is a blind spot. Sort every row into one of four:

| The person | The check for that thing | It means |
|---|---|---|
| names a fault | not met | the check caught it; nothing to do |
| names a fault | met | blind spot: the measure cannot see it, or the provisional mark is on the wrong side of it. Fix the measure (step 5) or move the mark to between this clip and the reference |
| names a fault no check is about | none | the one window, below |
| accepts the clip | not met | the check reads how it was built, or the provisional mark is too tight |

This comparison is what a round of clips is for. It is made on every round, whether or not the person accepted
anything: **clips they turn down test whether the checks catch what they reject, and need no accepted clip to
do it.** An accepted clip is needed for one other thing only, to show that the checks pass a good result built
differently.

- **One build the person accepts, besides the reference, is enough to go on.** If a second is accepted, set it
  aside untouched (`examples/kept_out.json`) and grade it once after step 10.
- **Build another round only while the last one taught something.** A round taught something when the person
  named a fault nobody had named, or a prediction was wrong. Run two more with other nudges after such a round.
  When a round brings neither (every fault was named before and every prediction was right), more blind builds
  are dice: stop. If nothing besides the reference has been accepted by then, get accepted results the other
  ways and say in `changes.md` that no blind build was accepted: a whole solution you build yourself by another
  method (below), and the steps of step 8 that the person still marks right, which are accepted results beside
  the reference. Until one of those is accepted, the task has not been shown to pass a good result built
  differently, and the hand-over says so.
- A build is never a solver run. It was nudged, so it says nothing about whether the task is fair or can be done
  from the instruction alone. That is step 7.
- You may still build a whole solution yourself when the blind builds leave a way of making it untried. Say in
  `how` that you built it.
_(why: on one task every fault that mattered, flames too tall, tips like candles, a few large spikes, a drum
under a bowl, first appeared in a solver run at the very end, one run at a time. No copy of the reference with
one thing changed had shown any of them)_

- Every clip the person judges, here and later, is one line in `examples/examples.jsonl`:
  `{"name", "quality", "base", "end": "base | high | method_fault | aimed | build | solver", "how", "nudge", "verdict": "yes | no", "words", "right", "fails": [check numbers]}`,
  with its scene saved as `examples/<name>.blend`. Show clips for anything that moves, shuffled, with no scores
  and no names that hint at the answer. The session never answers for the person.
- `fails` is the checks their reasons name.
  **A rejection counts only against the checks its reasons name**; for every other check that clip counts as good.

**The one window.** Seeing other attempts for the first time, the person names things they never said. For each
reason no check covers:

- the reference shows what they asked for: add it to the instruction in their words (a clause on a sentence about the same thing, or a sentence), run step 3 again in full
  on it, add its check and its measure. Tell them in a line what was added. Do not ask whether it is a requirement;
- the reference has the same thing they complained of: write it down; nothing scores it;
- the remark cannot be read: ask them to finish it.

During this review the person judges the clips. The session writes any amendments from the person's words
and runs the usual reader and measurement reviews. If a visual choice remains open, show the relevant clip
and ask what looks right there. Once it is settled, proceed to the next builds. Do not ask the person to
edit or reconfirm the description or approve a builder's nudge.

After this, changing the instruction is the fourth thing to try, not the first (part 7, the order of changes).

### Step 7. Start the isolated solver run

As soon as the four lines of `ready.md` say yes (the top of part 4). The checks go into `task.json` with their
provisional marks so that `T check` can prove the task; step 9 sets the marks again later. Then:

```
T solve <task>          # the answer is one bpy script (the default); --answer scene only when asked for
```

It starts the agent's own command line, headless, in a new empty folder with only the start scene in it, and gives
it the instruction word for word. The script it hands in is run twice on fresh copies of the start. A script
that errors, or that leaves a different scene the second time, scores 0: that is the solver's result, not a
fault of the run, unless the error is in the environment (Blender missing, the scene not there).
Before the first run, see that the film's own steps, run as one script, score 1 in this form
(`T harbor <task> --answer script --out <a scratch folder>` runs them and must say SOLVED); if they do not, the script form is broken, not the solver. Let it run in the background; its answer is graded in step 11 by the checks as
they stand then. Do not start a solver any other way, and never write its prompt.

### Step 8. Where "too much" begins

A pass mark sits on the outermost result the person has accepted (step 9), so each step they accept on a ladder
moves it out to that step. Build ladders for "too much", where too much could look wrong: faster until frantic,
more of a second colour until it is all that colour. Build one for "too little" as well where the accepted results
all read far from the start and nobody has seen what lies between: less of the second colour, a lower climb. Two
or three steps from one accepted solution. This is the one job copies of the reference with one thing changed are
good for: placing a pass mark. They are not how faults are found (step 6). Build nothing that only puts back a
fault the person already named.

Show them as ladders, one per quality, starting with the accepted solution; the person answers each step for
itself (part 2).
Expect a handful. An unanswered ladder leaves that check without an upper mark and blocks nothing.

### Step 9. Set the pass marks and prove the task

```
T separate <task>      # every measure on every judged clip, the start and the reference
T check <task>         # the start must score 0, the reference must be solved
T regrade <task>       # only where the task and the person disagree
```

- These marks replace the provisional ones of step 5, for every check. Where the reference is still the only
  accepted result for a check, its mark would be the reference's own reading, which nothing else can meet: keep
  the provisional mark for that check, say so in `checks.md`, and show the person steps toward it (step 8) so
  that an accepted reading can take its place.
- **A pass mark is the worst reading among the results the person accepted.** For "at least", the lowest
  accepted reading; for "at most", the highest; for a range, both ends. The accepted results are the reference,
  every clip the person said looks right, and every solver result they approved. A clip turned down for some
  other check is not counted on either side for this one. Nothing is added as a margin and nothing is rounded
  outward: the mark is a reading the person has said yes to.
- A mark moves for one reason only: the person accepts a result that reads beyond it, and then it moves to that
  reading. It is never moved toward the reference to make a task harder, and never outward to let a result
  through that the person has not accepted.
- Between the worst accepted reading and the nearest one turned down, the person has judged nothing. The mark
  treats that stretch as not yet accepted. Where it is wide, show them steps inside it (step 8): each one they
  accept moves the mark out to it.
- Expect a good result nobody has seen to miss a check now and then: with some twenty marks, each set on the
  outermost of the accepted results, a new one will often read just past one of them. That costs it one check's
  weight, which is what the score is for. When the person accepts it, the mark moves and it passes.
- Every check passes every accepted clip and fails every clip rejected for it. A clip rejected for another
  reason may read either way on this check: nobody judged it for this. A check whose measure cannot do that is rewritten (and tried again as in step 5).
- Write each check into `task.json` with its line from `checks.md` as `description` (the format is in
  [docs/task-check.md](../../docs/task-check.md)). Only a VALID task goes on. If the reference fails a check, the
  check is wrong: fix it so it asks exactly what its sentence asks. Never widen a mark to get a task through.
- **After any change to a check, run `T regrade <task>`.** It scores every judged clip and solver result again
  and lists only where the task and the person disagree: a clip they accepted that fails a check or is not solved,
  a clip they turned down that is solved, a clip turned down for a check that passes. Fix those. Do not report the
  rest: the clips are not what is delivered, they are what the checks were tested on.
  - Readings are saved. Blender reads again only a measure whose code changed, so a moved pass mark or a changed
    weight costs seconds, and one new measure costs one reading per clip. Never grade the clips one by one in a
    loop of your own, and never pass `--fresh` without a reason you can name.
  - Code that measures share (`measures/lib/`) is stamped into every measure: changing it reads everything again.
    Keep a new measure's own code in its own file.
  - A clean regrade says the checks still agree with the clips their marks were set from. It says nothing about a
    result nobody has seen. The tests of that are the ladder, the blind-spot clips and the next solver run.
  _(why: after one check was added, every clip was opened in Blender and all 25 measures read again, about ten
  minutes, to learn scores that followed by arithmetic from readings already on disk)_

### Step 10. Aim at the checks' blind spots

**The session tests its own checks in a loop, by looking, and the person sees the end of it.** One turn of the
loop, which needs nobody:

1. **Make a result with one thing changed on purpose.** A blind build with a nudge (step 6); a copy of an accepted
   result with one thing pushed too far or taken away (step 8); a result meant to look wrong while passing every
   check; one meant to look right while failing a check. Say in `selftest/<n>/intent.md` what was changed and
   what the checks ought to say.
2. **The checks answer first.** Write their answer for every check before anything is looked at (step 6).
3. **Three fresh viewers look** (rule 13), each alone, with the instruction and the clip, and say for each thing
   the instruction describes: plainly done, plainly not done, or unclear.
4. **Sort each thing into one of five**, in `selftest/<n>/result.md`:

   | The check said | The viewers said | It is | Do |
   |---|---|---|---|
   | met | plainly done | rightly passed | nothing |
   | not met | plainly not done | rightly failed | nothing |
   | met | plainly not done | wrongly passed: a blind spot | fix the measure or the provisional mark (step 5), run this clip again |
   | not met | plainly done | wrongly failed: too tight, or it reads how the thing was built | the same |
   | either | unclear, or they split | not settled by looking | keep the clip for the person |

5. **Go again.** After a wrong call: the same clip, until the check gets it right, then every earlier clip again
   (`T regrade`), since a fix can break what worked. After a turn with no wrong call: a new change aimed at a
   check that has not yet been made to fail and to pass by something built for it.

Stop when every check has been rightly failed by something made to fail it and rightly passed by something that
differs from the reference, and a whole round brings no wrong call (rule 9). Then the person gets one page: the
clips the viewers could not settle, and for each check that was changed in the loop, one clip either side of its
line. Their answers are the final call. Where they disagree with the viewers, their answer stands, the check is
fixed to it, and the loop runs again for that check. Pass marks for hand-over are still set only from what the
person accepted (step 9); in the loop only provisional marks move.
_(why: every wrong call a check made was found by the person, one page at a time, when most were plain to
anyone looking)_

Then grade the set-aside solution, if there is one: it must pass.

Then the **fairness test**, which is made on real results and never by a reader. Take every result that was built
from the instruction alone: the blind builds (step 6) and the solver runs. Score each, and for every check list
the results that miss it and by how much. For each miss the person has not already judged, show them the clip
with the usual question (part 2). They accept it: the check failed a good result, so the pass mark moves to that
reading (step 9). They turn it down: the check did its job. A check that fails results built in different ways
by different sessions, which the person then accepts, has a measure that reads how the thing was built: rewrite
it (step 5). Write the list and what was done in `instruction_check/fairness_results.md`.

**No reader is ever given a pass mark, a reading or any other number and asked whether it is fair.** A reader has
not seen the scene. It cannot know how large 2 cm is beside the kettle, what a change of 0.07 a frame looks like,
or what solvers build, so it invents a result and a number for it, and flags any loose word that stands beside a
tight number. Readers compare words with words (steps 3 and 4). Whether a number is fair is settled by results.
A reader's finding, here or anywhere, is a guess to test, and is not reported to the person as a result.
_(why: three readers were given the pass marks as numbers and all three called nine checks unfair, each with an
invented failing result. Ten real results built from the same instruction missed four of those nine checks once
or never)_

**When the instruction changes, the check that is made at once is the light one: words against words.** A fresh
reader gets the instruction as it now stands and the checks in words, with no number in them (step 4), and says
whether every thing described has a check, whether every check reads something described, and whether a check's
words ask for more or other than the sentence does. That takes a minute and is done for every change. Nothing is
built in Blender for a change of wording. The results that come next anyway (the next blind build, the next
solver run) are made from the new wording and go through the fairness test above; until one has, write in
`fairness_results.md` that the changed sentence's pass mark has not been tested on a result built from it.
The wording is then cut back again by step 4a, which is also words against words and builds nothing.
When only a pass mark moves, score the results already there again (`T regrade`).

### Step 11. Read the solver run, fix, and run again

When the run of step 7 has finished:

1. `outside.json` in its folder must be empty. Anything in it means the run does not count: run again.
2. **Read the whole record before the score** and write `solver_runs/<run>/fairness.md`: what the solver took the
   task to be, set beside the instruction; where it hesitated, guessed or went back, and on which sentence; what
   stopped it that was not the task.
3. Grade it. For every check it failed, record the reading, the pass mark, what it actually made, and a class:
   **hard** (understood, did not manage it), **unclear** (did something the words allow), **wrong check** (does
   what the sentence says and the check says not), **broken** (the environment or the grader failed).
4. Show the person its clip beside the film's own, unmarked: "Does this look right to you?", a few words on what
   looks wrong, and after a No what the film's version gets right there (part 2). That is all they are asked.
   Meanwhile a fresh reader ticks the statements off against the clip (part 2). They are never asked whether a reason of theirs belongs in the instruction.
5. **From the record**, change only this:

   | Finding | Change |
   |---|---|
   | hard | nothing |
   | wrong check | its measure or its pass mark |
   | unclear | the wording of that one sentence, to what the person meant; step 3 again in full; **and its check now reads the new words** (rule 3) before any new run |
   | broken | the environment or the grader |

6. **From the three views (part 2)**, the run is one of these cases. Where the person says it looks right and
   the reader finds a statement not done, that statement is loosened as part 2 says; that is not one of the four
   below and it comes first.

   | Case | What it means | Do |
   |---|---|---|
   | A. They and the task agree (accepted and solved, or turned down and not solved) | nothing is wrong | nothing |
   | B. They turn it down for something the instruction says, in any clause, and its check passed | the check is wrong or has no part for it | its pass mark, then its measure, then a part added (the order of changes, part 7) |
   | C. They accept it and a check failed | the check is too strict | its pass mark, then its measure |
   | D. They turn it down for something the instruction says nowhere | the instruction may be short of a sentence | the two tests below |

   **Case D is decided by the session with two tests, both run and neither guessed:**

   1. **Does the reference avoid the fault?** Look at the reference's clip for the thing they named, and once a
      reading exists (test 2) read the reference with it. If the reference shows the same thing, stop here: the
      reference is what is good, and the instruction cannot ask for more than it shows.
   2. **Is there a check that passes every clip they accepted and fails this one?** Find out by building it: the
      loop of step 5, on purpose-made test clips, then on the judged clips. A question to a model about the
      picture counts only after its own trial (step 5). Do not reason about whether a check could exist, and do
      not write the sentence first and hope.

   Both yes: it goes into the instruction. **Widen a statement that is already there before adding one.** Most
   often the result did what a statement literally says and no more: the statement covers one place, one moment
   or one part ("leave the holes closer to horizontal than straight up") and the fault is the same want not kept
   up further along (straight up after the first few millimetres). Then the fix is that statement made to cover
   the whole of it ("from the holes to the bottom of the kettle the flames lean outward, closer to horizontal
   than straight up"), and its check reads the wider thing. Add a new statement only when nothing there is about
   the same want. Either way it is in the person's own words, with its check or part.
   - **Nothing the person said is cut to make the wording easier.** A "do not" of theirs is said as the wanted
     thing inside the widened statement; its meaning stays. (Step 4a alone shortens the wording, and it does so
     by its own loop with the person's yes at the end; run it again after this change.)
   - Where widening goes past their words (how far the statement now reaches), ask one direct question with what
     you will do on a yes, the clip beside it: "You said the flames leave the holes closer to horizontal than
     straight up. I will ask for that all the way from the holes to the bottom of the kettle, as in the film.
     OK?" Never ask where a "do not" applies.
   - Then step 3 again in full on the wording that results, the step 4 match, step 4a and the fairness test (step 10),
     before anything is proved, regraded or run
   (level 4 of the order of changes; step 3 again in full). Either no: it is a **known gap**, and test 2 is a "no" only with the record step 5 asks for before
   giving up (five kinds of reading and the model's trial), never after one try. Write one line in
   `<task>/known_gaps.md` (what they said, on which clip, which test failed, and where the record is) and tell the
   person in one sentence: "I could not find a way to check for wide tips, so the exercise will not catch that."

   Never change a weight or tighten a mark because the solver did well. After a change to a check, run
   `T regrade`: it must list no disagreement that is not already in `scoring_cases.jsonl` (part 7) or
   `known_gaps.md`.
7. **After any change, and once the instruction and the checks match again (rule 3), run `T solve` again with a
   new agent, and repeat from 1.**
8. **The task is finished when a run is case A, or case D ending in a known gap.** Do not run again after that,
   do not build more clips, and do not go back to turned-down clips that still score as solved: those are
   scoring cases (part 7), written down and left. Keep every run. _(why: the aim is not a set of checks that
   agrees with the person on every result that could ever be made. It is a task where the reference is solved,
   the start scores nothing, a good result built another way is not failed, a plainly wrong one is not passed,
   and everything the instruction asks for is checked. The person's verdicts are samples that find gross faults
   in the checks. On one task, every turned-down clip that still scored as solved started another round of new
   checks, and the work did not end)_

### Step 12. Hand the task over

**First settle how much each thing matters.** This is the last question the person is asked, and it is asked
when the instruction and the checks will not change again.

1. *Gather what their verdicts already show.* For each thing the instruction describes, go through every clip and
   solver result they turned down: was this the only thing they named, or the only check not met (they turned a
   result down for this alone)? Was it one of several? Or did nothing they saw ever have it wrong?
2. *Propose an answer for each.* Turned down for it alone: "I would turn a result down for this alone". Named only
   among other things: "It counts against a result, but not enough alone". A qualifier or a secondary object:
   "A small thing". Where nothing they saw had it wrong there is no evidence, so propose from how they spoke of
   it (the provisional weight) and say that nothing tested it.
3. *Ask on one page* (`ask-page`, one `choice` question per thing, the proposal as `assume`). Each question is
   the thing in the instruction's own words, the three answers above word for word, and under it the reason for
   the proposal in a line: "You turned a result down, and this was the only thing you named", or "No clip you
   saw had this wrong". They change any they disagree with and leave the rest.
   **The clip beside a question is what the person answers about, so it must be a near miss.** Show the mildest
   result they turned down for that thing: the first step of its ladder that they marked wrong, or the result
   whose reading lies nearest the pass mark. Say so under it ("the mildest one you turned down for this").
   Never show a step from further along a ladder or a clip built to make the fault plain: beside that, the
   answer to "would you turn a result down for this alone" is always yes, and every thing ends up mattering
   most. Where there is no near miss, show no clip and let them answer from the words. Nothing is built or
   rendered for this page: it uses only clips the person has already judged.
   _(why: the page showed, for each thing, a clip made to push that one thing far. The person put seven of
   thirteen things in the top group and said afterwards that the clips were why)_ **Nothing on the page says weight, points, score, check, +10, 7 or 3**, and the session never
   explains the answers in those terms.
4. *Write the weights from the answers*: the three answers are +10, +7 and +3, and a check takes the answer given
   for the thing it reads. Errors keep -7 and -3 from the table. The checker needs at least two things of the
   first kind and the errors to weigh less than half of the rest (`T validate`). If only one thing was put in
   the first kind, ask which other thing they would most mind being wrong; never pick it for them.
5. *Record and prove.* `weights.md`: each check, the answer, and the clip or words behind it. Then `T check` and
   `T regrade`. From here the instruction, the checks and the weights are frozen. A change to any of them means
   this step again, and every run that was to count is made again; scores from before are not mixed with scores
   from after.

_(why: weights were first given from the notes made during the film, days before the instruction took its final
form. Ten of its fourteen lines came later, from answers and verdicts, and could never carry the top weight; the
thing the person had turned down five results for carried less than one they had only mentioned)_

Then say to the person, in a few lines, what the task is and that it is finished on their side. Then:

```
T bundle <task>        # one zip: tasks/<slug>/<task name>.bundle.zip. Needs no Docker.
```

The zip holds:

- `harbor/`: the task as Harbor tasks, one folder where the solver saves the scene and one where it hands in a
  script. They are written here, on the machine the task was made on, so what is later built and run is exactly
  what this session proved. Building the images and running a solver in them is admin mode (part 6);
- `task/`: the whole task folder, which is everything that does not fit the Harbor layout and that nobody else
  could recreate: `checks.md`, `changes.md`, `known_gaps.md` (what the checks do not catch), `start_build/`,
  `check/`, `instruction_check/` (sources, reader reports, findings), `examples/` with every judged scene, `ask/`
  (the questions and the person's answers), `solver_runs/` (each run's prompt, record, answer, grade and
  `fairness.md`), `measures_trial/`;
- `film/`: `SPANS.md`, `spans_chosen.md`, `skipped.jsonl`, `scoring_cases.jsonl`;
- `session/`: what the person and the agent said and what the agent did, for every session that worked on the
  task, from the film's recording, with the agent's own transcript. Tell the person in one sentence that the
  conversation of this session goes with the task.

Rendered pictures and clips are left out, since they can be made again from the scenes; the ones the person was
shown (`ask/`) are kept. Do not build the zip by hand, and do not
leave anything out of it. If the command says the Harbor folders have a problem, fix the task; never send a
bundle without them.

Tell the person where the zip is and where to send it. In contractor mode the session stops here.

## 5. What may run at the same time

Start a slow step as soon as everything it reads is settled. A step may start early only when nothing it reads can
still change.

| Step | Reads only | May start |
|---|---|---|
| the two readers of step 3 | the draft | together |
| the three readers of a round of step 4a | the draft, the checks in words | together |
| the blind builds of step 6, one at a time | the instruction, the start | when step 4a is done, alongside step 5 |
| rendering the trial copies of step 5 | the reference | while the other measures are written |
| the solver run of step 7 | the instruction, the start | when the instruction is frozen, alongside steps 8 to 10 |
| regrading judged clips after a check changes | the checks, the clips | while the next clips are built |

Never together: two pages of questions; a pass mark before the verdicts it rests on. If something a running step
read changes after all, that run does not count: say so and run it again.

## 6. Admin mode: container, Harbor, and the buyer's model

Only in admin mode. It starts from a task that has been through step 11, here or from a bundle.

1. **Export.** Use the `harbor/` folders from the bundle as they are. Only when a check or the instruction was
   changed here, export again: `T harbor <task> --out tasks/<slug>/harbor` writes two Harbor tasks from the same instruction and
   checks: `-scene` (the solver saves the scene) and `-script` (the solver hands in one bpy script, which the
   verifier runs twice on fresh copies of the start; it must run and give the same result both times). The script
   form's hidden solution is the film's own steps as one script; the command runs and grades it, and it must say
   SOLVED.
2. **Build both images.** `docker build --platform linux/amd64` on `environment/` and on `tests/`. The verifier's
   build runs `check` inside the image and fails unless the start scores 0 and the reference is solved there.
   When it fails, a reading differs in that environment: fix the measure, export again. Never move a pass mark to
   get a build through.
3. **In the verifier image, grade and keep the output of:** the reference three times (same verdict on every
   check); every judged clip (each check still agrees with the person; a mark set from another machine's readings
   is set again from these); a result that does what is asked but changes something kept (that penalty only); an
   answer the verifier cannot use: missing, will not open, a script that errors or never ends (0 with a reason,
   never a hang or part credit); the reference saved under a new name and reopened (same score).
4. **One sealed run by the model the task was written with**, on the `-script` task, in the solver's image, where it can reach nothing
   but the instruction and the start scene. Read it as in step 11. This is the fairness run that counts.
5. **The buyer's model.** Run the model the delivery standard names, on the `-script` task, in the harness and
   at the effort it names, set explicitly. Three runs; keep all three whatever they score; report their mean. Run any baseline models the
   standard names beside them. A run spoiled by the environment or the grader is fixed and run again and is never
   a low score.
6. **Read every run** as in step 11, and show the person the clips blind. Then:

   | The person | The checks | Change |
   |---|---|---|
   | accepts | pass | nothing |
   | rejects | fail, on a check that covers their reason | nothing: the task is hard there |
   | accepts | fail | that check's measure or pass mark; `T regrade` |
   | rejects | pass | the measure of the check that covers their reason; outside the instruction: the order of changes (part 7) |
   | rejects, and several solvers made the same mistake while following the instruction | the wording of that sentence; the runs are made again |

7. **Difficulty.** Report the mean of the buyer's model's three runs. Where the standard accepts only tasks under
   a given mean, a task over it is not delivered as it stands. Making it harder means a wider span or more joined
   runs, never a stricter check.
8. Keep the two Harbor folders, every run's record and grade, and the person's verdicts together.

## 7. When a step cannot be finished

**The order of changes.** When a verdict of the person and the task disagree, there is no
change that is forbidden outright. There is an order. Try the first that would settle it, and go further down only
when the ones above cannot:

1. **a check's pass mark**;
2. **what the check measures** (its measuring code);
3. **the check itself** (a part added, a check added for a sentence nothing reads, or a check taken out);
4. **the instruction**: first a statement already there widened to cover more of the same want, then a statement
   reworded to what the person meant, then one added in their words;
5. **the span** (where the task starts and ends);
6. **the task itself**: something that was not in the film's record at all, written new and only inspired by it.

Each step down costs more and is needed less often. A change at 1 to 3 means `T regrade` (seconds for a pass mark, one reading per clip for a measure). A
change at 4 also needs step 3 run again in full (readers, every finding repaired, the list checked), and every solver run made so far no longer counts. A change at 5 starts the
task again from the two scenes. A change at 6 is no longer a record of how the film was made: do it only with the
person, and say so in `changes.md`.

Three things still apply at every level:
- **the reference is what is good**: nothing is added to the instruction that the reference does not show;
- **a check scores only what the instruction says**: to score something new, the sentence goes in first (level 4),
  then its check;
- **never to lower a score**: a change is made because the person and the task disagree, never because a solver
  did well.

**How scores are added up is not on this list.** No session changes the 0.9 line or any other part of part 3
for a task, weights are set only by the person's answers in step 12, and none writes a check or moves a mark to get the same effect. When a
result the person turned down is solved although every check agrees with them (the check for their reason fails,
and the points lost are too few to matter), nothing in the task is wrong. Write one line in
`tasks/<slug>/scoring_cases.jsonl`: `{"task", "clip", "the person said", "checks failed", "weights", "score"}`.
Tell the person in one sentence and go on. The cases from several tasks are read together by whoever keeps the
scoring, and the scoring changes for every task at once or not at all. _(why: changing the sums until one
turned-down clip falls under the line fits the scoring to that clip, and makes two tasks score differently)_

Prefer the higher levels strongly once pass marks exist, and say to the person in a line what was changed and what
it cost. _(why an order and not a ban: a rule that the instruction could never change after the first clips left a
solver's result scoring 1.0 that the person had turned down for a fault no sentence named)_

Never weaken a task to get it through.

| Where | What it means | Do |
|---|---|---|
| the start already shows what is asked | the start is too late | join earlier runs or pick an earlier start |
| the reference fails something the person asked for | wrong reference | end the span at the round they accepted |
| the film does not build without the subject's steps | the steps depend on each other | use the single runs, or a wider span |
| a finding survives its own rewording | the trouble is in what is asked | the person |
| the person accepts none of the whole solutions, for reasons the instruction covers | the builds are poor | build again, differently |
| no code reads a check | measuring code has not found it | a question to a model about the picture (step 5); if that fails its trial, `cannot_measure` with the person; fewer than three checks left: skip the span |
| the checks keep disagreeing with new clips | the measures read the wrong thing | rewrite them from the sentence, not from the clips |
| solver runs keep bringing changes | the instruction is unclear at its core | tell the person; widen or drop the span |

A span that does not become a task is one line in `tasks/<slug>/skipped.jsonl`:
`{"span", "directions", "ask", "reason": "too_small | no_verdict | cannot_measure | start_already_right | reference_does_not_meet_it | does_not_build_without_it | instruction_not_settled", "detail"}`.
Never drop one silently, and never bend one into a task by checking something easier than what was asked.

## 8. What must never reach the solver

The solver gets the instruction and the start scene. The checks, the measures, the reference, the examples, the
readers' reports, the film and its step scripts never reach it. The start has nothing of the answer in it
(`leftovers`), and the instruction says nothing of the checks.

## 9. When a task comes back from review

A reviewer reads `CARD.md` and asks: does each check follow from the instruction; would another good solution pass
each; is anything counted twice or scored from something the instruction never says. Fix what they name under
these rules, run `check` again, and say in one line what changed.
