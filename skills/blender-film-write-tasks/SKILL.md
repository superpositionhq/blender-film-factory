---
name: blender-film-write-tasks
description: 'How a blender-film-factory session writes the tasks a film ships with, after the film is finished: the two scenes, the instruction in the person''s own words cut to the least it can say, a check and a measure for each thing asked, a loop in which the session tests its own checks by looking, a real solver run answered with a bpy script, the analysis of that run, and the bundle sent to the factory''s owners. Contractor mode by default (no Docker, no extra keys); admin mode adds the container, the Harbor export and the runs by the buyer''s model. Use when the person asks for tasks, at the end of a film session after the release, and when a task comes back from review.'
---

# Writing a film's tasks

A task gives another agent one stretch of this film's real work to do again: a scene to start from and a written
description, and nothing else. It hands back one bpy script. Checks then score the scene that script leaves.
Tasks are written after the film is finished, from how it was really made.

**What the session is building: a fair description and a fair verifier.** Fair means the description says what
the person asked for and no more, and each check says "met" when its thing is in a result and "not met" when it
is not, on results nobody tuned it to. In the end the buyer's model is run on the task and should score low.
The finished result already exists: it is the reference, and it already shows the task can be done. **The
session is never trying to make or find a result that does well.** A clip, a build or a solver run that scores
high is not progress, and one that scores low is not a failure. Every result made or run is material to test
the description and the checks on. Results that have a thing are needed only so that its check is seen saying
"met" on something besides the reference; results that lack it, so that it is seen saying "not met".

**The session works out how the result is scored, from evidence, by itself.** This is the behaviour the whole
skill depends on, and no other rule here may be read as limiting it. The person says what they want, in their
own words, and judges what they can see. Everything about how that becomes checks is the session's to find out
by experiment: it makes versions of the reference with one control changed, measures them all, and lets what
moves together and what moves apart decide which of the person's points are one thing and which are several,
which readings belong to a check and which do not, and which things can be judged by eye at all. It acts on
what it finds without asking leave ("should these be one check?" is never a question for the person), keeps
the brief in their words whatever the scoring becomes, and tells them afterwards in a few plain lines what it
found and what changes for them. _(note 33; rule 3; C, step 8)_

Tasks live outside the film, in `<BFF_ROOT>/tasks/<slug>/<task name>/`. Use this skill and the blender-film-factory
tools only. `T` below is `python3 <BFF_ROOT>/blender-film-factory/tools/task-check.py`. The reason behind each rule
marked _(note n)_ is in [docs/write-tasks-why.md](../../docs/write-tasks-why.md).

**Two kinds of task.** A *subject task* is one subject of the film, from a start with that subject stripped out
to the finished film; parts 1 to 9 describe it. A *whole-film task* is the entire film from an empty scene; a
film gets one, written **last**, after every subject task of the film is handed over (part 10).

**Two modes.** Contractor mode is the default: parts 1 to 7 and 10, on the person's own machine with the agent they
already use, no Docker, no key beyond the agent's own sign-in, ending with a bundle. Admin mode is part 8, done by
the factory's owners after a bundle arrives: do it only when the person says they are working in admin mode or
the machine config has `"role": "admin"`. In contractor mode never start it and never say it is missing.

**Words.** The **person** directed the film. The **instruction** is the text the solver is given. The **start**
and the **reference** are the two scenes. A **check** is one thing that is scored; its **measure** is the code
that reads it; a **reading** is the number that code gives for one scene; its **pass mark** is the line the
reading has to reach. A **solver** is an agent attempting the task. A **reader** is a fresh agent given words to
compare with words. A **viewer** is a fresh agent given pictures to look at.

**The whole process.**

| Phase | What happens | The person |
|---|---|---|
| A. Scenes | pick the span; the start and the reference | told which part of the film |
| B. Instruction | settle it in their words; a check in words for each thing asked; cut it to the least it can say | answers what is open; sees the brief as it stands on each page, and is never asked to approve it |
| C. Measures | a script per check, with a working pass mark; each kept thing broken once; a ladder for each asked-for thing | nothing |
| D. Self-test loop | four classes of test result in a fixed order; the checks answer; viewers look; sort; fix; repeat | one page of ladders at the start, one page at the end |
| E. Real solver run | a fresh agent, alone, hands in a bpy script | nothing |
| F. Analysis of the run | the same sorting, with the person's eye; back to D or E when something was wrong | says, thing by thing, what the eye could not settle |
| G. Hand over | how much each thing matters; prove; bundle | one page |

## 1. Rules that apply everywhere

1. **The reference is what is good.** The person accepted it. Nothing later reopens that, and the instruction
   never asks for more than the reference shows.
2. **The instruction says what the person said, and nothing else.** No outcome, quality word, quantity or scope
   of the session's own, and it never describes the reference to make a loose word exact.
3. **Every thing the instruction describes is read by a check, and no check reads anything it does not
   describe, at all times.** The unit is the thing described, not the sentence and not the word: "each flame
   fans outward and upward smoothly, as one soft shape" is one thing and needs one check, not one for "smoothly"
   and one for "soft". **One thing is one check, one ladder and one question to the person.** Two phrases are
   two things when a result can be changed in the one while the other visibly stays as it was, and the person
   could answer about the one alone; when changing one always changes the other, they are one thing. This
   will not always be clear-cut: decide by trying to build the ladder (C, step 8), and write the decision in
   `checks.md`. **Merging and splitting checks is the session's own decision, made on that evidence and
   never asked of the person.** When versions of the reference with one control changed show several of the
   person's points going right and wrong together, those points are one thing and become one check; when one
   can be made to fail while the others stay, it is its own check. The brief keeps every point in their words:
   only the scoring is regrouped. Tell them afterwards in a few plain lines what was found and that there will
   be fewer (or more) rows to judge; do not ask "should these be one?". _(note 32)_ A thing is covered when a result that plainly does not do it fails. One want is never
   spread over several checks so that it counts for more. Both directions are kept matched after every change:
   a new or changed sentence gets a check with a tried measure before anything else runs, and a check never
   gains a part, a limit or a condition the instruction does not already say. _(note 1)_
4. **A check reads the result, never how it was built.** A result that has the thing, built another way, meets
   the check.
   This is kept in three ways, all in C, before any row is shown or any pass mark is set on the reading
   _(note 46)_:
   - *How a measure is written.* It reads the picture, or the shape as Blender finally makes it (the evaluated
     object, after modifiers, curves and geometry nodes). It does not read the points of the base mesh, a
     material's settings or nodes, how many objects a thing is made of, or any name the brief does not give. It
     does not take only meshes when the thing could be a curve, a volume or points. `T otherways <task> --lint`
     lists the lines that do; each is fixed, or answered on the line with `# built-any-way: <why it cannot
     matter>`.
   - *A reader with the list of other ways.* When a family of measures is written, start one fresh reader
     (part 3) with the checks' sentences, the measures' code and this list, and nothing else: the thing made as
     a curve; by a modifier or geometry nodes on an empty mesh; as one mesh where the film has many parts, and
     as many where it has one; as a volume or particles where the film has surfaces, and the other way round;
     with other names for everything the brief does not name; at half and at twice the size; placed elsewhere
     in the world; lit or coloured by another kind of material that looks the same. For each measure it says
     which of these would change the reading or stop it, with the line. It also says, for each, the cheapest
     scene that would meet the measure without the thing being seen. Build the one or two likeliest of each
     kind as copies of the reference and read them with `--only`: seconds each. A reading that moves is
     repaired; a fake that passes is closed or goes in `known_gaps.md` with the reason.
   - *The proof.* `T otherways <task>` makes copies of the reference that show the same picture and are built
     differently (other names, another place in the world, shapes that come from modifiers), drops any whose
     stills differ from the reference's, stacks the rest into one copy and grades it. Every check must answer
     as it does on the reference. Run it once at the end of C and again after any measure changes; `T ready`
     asks for it on a whole-film task. It cannot make a real rebuild (a flame as a volume): the blind builds
     of D are for that.
   - *One audit from outside, at the end of C.* `T audit <task>` starts one fresh agent that may only read, the
     other agent than your own when it is installed (another model reads differently). It gets what the solver
     gets and reads it blind: what it would build, what is unclear, what it expects to be scored. Then it gets
     the checks, the marks and the measure code and lists the checks a good result could fail, the ones a wrong
     result could pass, what it expected to be scored and is not, code that can stop with an error, weights
     that look wrong, and files that disagree. It runs nothing and takes about ten minutes. Its report
     (`audit/REPORT.md`) is a list of claims: test each on a scene, write true or false in `changes.md`, repair
     the true ones where a good result built another way would fail or stop a measure, close the cheap passes
     that can be closed, and put the rest in `known_gaps.md` with the reason. Never loosen a mark the person
     placed because the audit says it is tight. Run it before the rows go to the person, so that nothing it
     finds moves a mark they have already placed; run it again only if the measures were rewritten.
5. **The person reacts; the session analyses, and gets on with it.** They are asked about things they can see,
   and only about what the session and its viewers cannot settle by looking. They are never asked to approve a
   document, review an experiment, weigh checks, or say which way the work should go: they do not have what the
   session knows about why it is stuck. The session does not stop work to wait for them; whatever does not
   depend on their answer goes on in the background. _(note 21)_
6. **No vision inside a check. Vision everywhere else.** The only place a model's eye is banned is the scoring
   of a result: a check is a measurement, so the same result always gets the same score. Making the checks is
   the opposite. The session and its viewers look at frames at every stage: to find what to measure and where
   in the frame to read it, to tell whether a measure reads what a person sees, to sort test clips and builds,
   and to find faults nothing checks. Never skip a look because "checks do not use vision". Plain cases are
   settled without the person, and the person makes the final call on what comes through (part 3).
7. **The session's own work is never the test of the task, and it never briefs the solver.** The session has seen
   the reference, so anything it builds comes out like it and cannot test whether the description and the checks are
   fair to someone who has only the description. Only a fresh agent, given the instruction and the start and nothing from the session, is a
   solver. The session never writes a solver's prompt or adds a hint to it. It may build results as material to
   test the checks on (D), and those are never counted as solving the task.
8. **How a task is scored is fixed (part 4).** The session writes checks, measures and pass marks, and nothing
   else about scoring. It never changes one to lower or raise a score.
9. **Stop when a step brings nothing new, not after a count.**
10. **Say so when a tool or a rule does not work as written.** Do not work round it silently, and never edit
    the factory's tools or this skill from a writing session: write what failed in `changes.md`, tell the person
    in a line, and go on with what works. _(note 20)_
11. **Write every change down** in `<task>/changes.md` with what forced it, and **keep `<task>/STATE.md` current**
    (below): it is how the session finds its place again and how the person is told where things stand.
12. **An earlier task of the same film may be read; what is taken is listed.** (A whole-film task, part 10, is
    the exception: it is assembled from the film's finished tasks.) Take only what is about the film:
    the checks on what must stay, the code that finds a named object or renders a shot, the list of spans used.
    Copy those, try each again on the new start and reference, and list them in `<task>/reused.md` ("nothing"
    when nothing). Take nothing about the subject: no instruction text, measure of the subject, pass mark,
    verdict or clip. _(note 2)_
13. **There is no overall verdict on a result.** A check is judged on one thing: whether it says rightly if
    that thing is in a result. Every question to the person, every viewer's answer, every pass mark and every sorting is about one thing in
    the instruction. Nobody is asked whether a result passes, fails, is accepted or looks right overall, and the
    total score and the "solved" flag never decide a step: a high or a low total is not itself a finding.
    _(note 24)_
14. **Nothing the solver could use reaches it.** It gets the instruction and the start scene. The checks, the
    measures, the reference, the examples, every report, the film and its step scripts never reach it, and the
    instruction says nothing of the checks or their limits.

**`STATE.md`, one file, rewritten at every change of phase and after every page.** Anyone, the session included
after it has lost its place, must be able to go on from this file alone. It has, in this order:

- *Phase*: the letter and one line on what is being done now, and what is running in the background.
- *Ready for a real run*: the four lines of part D, each "yes" or "not yet, because ...".
- *Each check*: its sentence, its measure, working or final pass mark and what set it, and whether it has been
  rightly failed by something made to fail it and rightly passed by something that differs from the reference.
- *The reference and the start*: one line, copied from the top of `check/REFERENCE.md`: VALID or not, and the
  two scores. That file is the table of what every check and every part reads on the reference and on the
  untouched start, beside its pass mark. The tool rewrites it at every `T check`; never write it by hand.
- *Counts*: readings tried per check, turns of the loop, pages shown, clips knocked out, solver runs.
- *Open with the person*: every question not yet answered, and every answer not yet acted on.
- *Left to do*: in the person's terms, in order. The status line they are given is read from here.
- *Where things are*: the files of the last page, the last prediction, the last run.

## 2. The person

The person knows the film and nothing about tasks, checks or solvers.

**What they are asked, and nothing else:**

| When | The question |
|---|---|
| The record leaves something open (B) | one plain question about what they want, with the picture beside it |
| The row of each thing (D) | what changes along the row and which end is which, then "Which is the first one where [the thing, said plainly, as it should be]?" (or the last one that still has it) |
| A clip and one thing the viewers could not settle (C, D, F) | "Here, does [the thing, said plainly]?" with the film's version beside it as one that does, then how clear that is |
| After a No | on that same thing, what the film's version gets right |
| The end of a page (D, F) | "Is there anything else in these that you would change?" |
| Hand-over (G) | how much each thing matters |

**How to ask.**

- Say once, in two sentences, why you are asking. Use the film's words ("the close-up of the flame", "the
  finished version", "the other AI"). Never "span", "instruction", "reference", "check", "verdict", "weight",
  "score", "pass mark" or a direction's row number.
- One question, one decision, about something they can see. Quote their own words back when the question is
  about something they said. Say what you will do if they just say yes. Number the questions. Ask only what
  changes what you will write.
- **Say first where things stand**, every time you hand them something, in one or two lines: what is left before
  the other AI's real try or before hand-over, what this page settles, and how many attempts were knocked out
  since the last page. Once a solver is running, say how long it has to go. _(note 3)_
- Never ask for approval of a page. When an answer contradicts an earlier one, point it out and let them
  correct it before acting on it. _(note 4)_
- **The question is whether the thing is there as it should be, never whether the clip resembles the film.**
  A result is not asked to copy the film's version. It is asked to have each thing to a level that passes, and
  the film's version is one result that passes: it is shown beside every question as an example that does,
  not as the look to match. So a question states the thing plainly ("Here, does the steam have a soft, uneven
  outline?"), and never asks "is it like the film's version?". _(note 32)_
- **One thing per question, never the whole clip.** Ask about one thing the instruction describes, in their
  words, with the clip beside the film's version: "Here, does the steam have a soft, uneven outline?".
  Never "does this look right", "would you accept this" or "does this meet the description": nobody can weigh
  a dozen things over a two-second clip, and an overall yes or no says nothing about which check was right.
  Outside the ladders, ask only about the things the viewers could not settle or where the viewers and the
  checks disagree; the rest the viewers have answered. A ladder always goes to the person whole: viewers never
  answer one for them or leave steps out of it. Several things on one clip are several questions. _(note 5)_
- **Then how clear it is** (`"close": true` on the question): after Yes, "Clearly yes" or "Yes, but only
  just"; after No, "Clearly not" or "Close, but not quite". Leave room for a few words either way. Take all of
  it down as they say it. It is used like this:
  - *Yes, but only just*: this clip is at the edge for that thing. Its reading is the best evidence there
    is for where that check's pass mark belongs.
  - *Clearly yes, and it would move a pass mark a long way*: before the mark moves, show them the clip again
    beside the nearest one they said does not have that thing and ask if they meant it. One careless yes must
    not open a mark wide.
  - *Close, but not quite*: a near miss on that thing. It is the clip to show beside that thing at hand-over
    (G), and the best test of whether its check draws the line where they do.
  - *Clearly not*: the check must fail it by a distance, not by a hair.
- **At the end of a page, one open question**: "Is there anything else in these that you would change?". What
  they name is a thing for the table (part 5): a check that missed it, or a fault nothing checks.
  - What they liked or disliked beside their answer goes into `person_words.md` under the clip. It changes
    nothing by itself; it is where the next question to them comes from.
- **After every No, ask what the film's version gets right on that same thing**, with their words quoted and
  both clips in front of them (`"compare"` on the question). What they found wrong names one way of failing;
  what the film gets right says what is wanted. Take it as they said it; never ask for a number. Save both
  (`"note"`, `"right"`) in `examples/examples.jsonl` and `instruction_check/person_words.md`. _(note 6)_
- **On a row they pick the cut-off, and the page says it back.** A row (the `cutoff` question of
  `tools/ask-page.py`) says what changes along it and names its two ends in their words, marks where the
  film's version sits, and shows one version at a time with a slider, so they flip between steps in place.
  They pick the first step where the thing is as it should be (or the last that still has it), or say "none
  of them", "all of them" or "I can't see a difference along this row". "All of them" means the row must be
  extended until something fails (D, class 1); it is never taken as a cut-off at the row's end. The page says back in words what it
  recorded. Nothing beyond what it says back is taken from their click. "I can't see a difference" sets
  nothing: the row is rebuilt or the thing goes back to its measure (C, step 8). _(notes 7, 32)_

Questions with clips or pictures go on the factory's page, one page at a time, never a page of your own:

```
python3 <BFF_ROOT>/blender-film-factory/tools/ask-page.py <task>/ask/<name>/questions.json
```

It prints an address; open it in the agent's browser pane if there is one and give the person the address.

**As few pages as there can be, and work never stops for one.** Every page is a break for the person, and a
person who does not know a page is open blocks the task without knowing it. _(note 45)_

- *Rows go up together.* Before the first page of rows, the rows of every thing that will have one are built and
  through their ordering test. A page does not go up for one family of checks while another family's rows are
  still being made; what is to be scored is settled (C) before any row is shown. A row that has failed its
  ordering test twice does not keep the page back: it is left off and dealt with as C step 8 says.
- *One page of re-asks at most.* Every finer row and every row asked again goes on one later page, together,
  once all the answers of the first page are in. A third page of rows means the steps were too coarse: note it
  in `skill_notes.md`.
- *While a page is open, everything that does not read its answers goes on*: grades, broken copies, measures
  still being tried, blind builds, regrading. Say in the hand-over line what is running meanwhile.
- *The first line says who is waiting.* When a page is open the first line of the message is "Waiting on you:"
  with the page's address and how many questions it has. When nothing is needed from them the first line says
  "Nothing is needed from you" and what is running.
- *A turn ends only for one of two reasons*: a page is open for the person, or a background job is running that
  will report back. Never end a turn with a list of next steps and nothing running: do the first of them.
Answers are saved to `answers.json` as they are given. Kinds: yes or no, a ladder, a choice.

Every clip the person answers about is one line in `examples/examples.jsonl`
(`{"name", "end": "build | step | aimed | own | solver", "how", "nudge", "things": {"<check>": "has | lacks"}, "close": {"<check>": "clear | close"}, "words", "right"}`)
with its scene as `examples/<name>.blend`. `things` has their answer for each check whose thing they were
asked about, and nothing else: a check they were not asked about is not in it. Clips are shuffled, unmarked,
with the film's own among them. **An answer counts only for its own thing.** The session never answers for the
person. (Older lines with an overall `"verdict"` are kept as a record; that verdict sets nothing.)

## 3. Readers and viewers

The session can compare words and look at pictures, and so can a fresh agent it starts. Both are used the same
way everywhere: **three of them, each alone.** For readers a finding counts when two of the three make it. For
viewers a clip is settled without the person only when all three say the same.

**Readers compare words with words.** They are given the instruction and the person's words, or the instruction
and the checks in words. **No reader is ever given a pass mark, a reading or any other number**: it has not seen
the scene, so it invents a result to fit. _(note 8)_ A finding counts when two of three readers make it. A
reader's finding is a guess to test and is never reported to the person as a result.

**Who they are.** Readers and viewers are fresh agents on the session's own model, never the smaller one: what
they say decides what is knocked out before the person sees anything. They are fresh, and not the session
itself, because the session knows what each clip was built to show and would see it. Give a viewer the frames
and the question and nothing about how the clip was made. Builders make the clips (the smaller model, part D);
viewers judge them (the session's own model); the two are never the same agent.

**Viewers look at frames, beside the film's version.** The person approved the film's version, so it is the
standard for the eye. Every sheet a viewer gets shows the clip and the film's version at the same frames from
the same camera (and the start, where it helps to see what changed). A viewer is never asked a bare "what looks
wrong": it is asked how the clip compares with the film's version. There are three looks:

1. **The sweep: the whole list.** For every thing the instruction describes, each viewer says: has it (the
   film's version is the example of having it, not a look to match), plainly does not, or unclear (saved as `examples/statements/<clip>.md`). Every build and every solver
   result gets one. It is the cheap first pass.
2. **The focused look: one thing.** One thing in the instruction's words, one clip beside the film's version,
   and nothing else asked. Each viewer says: plainly has it, plainly does not, or unclear, and **where in the
   frame and at which frames** it shows. Anything a sweep did not call "has it" gets a focused
   look before a clip is knocked out or a measure is changed on it. The "where and when" goes to whoever writes
   the measure: it says what part of the picture the reading should come from.
3. **The open look: what else differs.** No list is given. Each viewer lists every difference between the clip
   and the film's version that someone watching would notice. A difference two of three name is sorted:
   - a check already reads it: compare with the check's answer; where they disagree it is a wrong call (the
     table, part 5);
   - the instruction describes it and no check reads it: a fault nothing checks (the table, row 5);
   - the instruction does not describe it: a candidate. It goes to the person on the next page with the clip,
     as "does this matter to you?". Their answer adds a sentence and a check, or leaves it free. It never
     becomes a check without the person.
   Every result that scores well gets an open look, in D and in F: a high score on a clip that looks different
   from the film's version is the case this look exists to catch.

**The session looks too, all the time.** After every build, every reading and every changed measure, the session
opens the frames itself, beside the film's version. What it sees is a lead: an idea for a measure, a suspicion
that a reading follows the wrong thing, a clip worth a focused look. Decisions (knocking a clip out, changing a
measure) are made on fresh viewers' answers, because the session knows what each clip was built to show. **A
pass mark is set and moved only by the person's answers** (part 4): viewers and the session never set one, move
one or hunt for where one belongs.

**A measure is judged against the eye.** A measure is right when it sorts clips the way the viewers and the
person do, on clips it was not made from. When it disagrees with three plain viewers, the measure is what
changes, and the viewers' "where and when" is the first place to look for a better reading.

- *All three the same and plain:* settled without the person. A test clip that does not show its fault is
  rebuilt. A build that plainly fails something the instruction says is knocked out. A measure that calls a
  plainly bad clip fine, or a plainly good one bad, is changed and tried again.
- *Unclear, or they split:* this goes to the person.

**Viewers are tried before they are trusted.** Before the loop of D relies on them, give them the clips the
person has already judged, the reference and the start among them, with the same question. Where they are all
three plain and wrong against the person on a thing, their answers on that thing settle nothing: every clip
about it goes to the person until a differently worded question passes the same trial. On every page the person
is also shown two of the clips knocked out since the last one, picked at random and unmarked, with the thing
it was knocked out for: if they say it has that thing, the viewers are tried again.

A viewer's answer never stands over the person's on the same thing. Every clip knocked
out is a line in `examples/knocked_out.jsonl` (the clip, what the viewers said, the sheet they saw) so the person
can ask to see it, and it still tests the checks, marked as the viewers' answer and not the person's.
_(note 9)_

## 4. How a task is scored (fixed)

- Score = (weight of the checks met, less the weight of any error that happened) / all the positive weight, from
  0 to 1. A sum below 0 is shown as 0, so `T grade` and `examples/REGRADE.md` also print the points before that
  floor: read those, because two results at 0.0 can be far apart. Every check earns all of its weight or none; a check with `parts` passes when every part passes.
  There is no part credit and no cap. _(note 10)_
- The tool also writes a "solved" flag (score 0.9 or more, every +10 check met, no error of -7). It is the
  factory's own, not the buyer's: the buyer reads the mean score of its model's runs. This skill never uses it
  to decide anything (rule 13).

  | weight | the thing the check reads |
  |---|---|
  | +10 | the person would turn a result down for this alone |
  | +7 | it counts against a result, but not enough alone |
  | +3 | a small thing: a qualifier on something already checked, or anything on a secondary object |
  | -7 | something the instruction said to keep was changed |
  | -3 | a fault of the closing line: a placeholder shape left visible |

- **Weights are provisional until hand-over (G).** Until then: +10 for the main thing each direction asked for,
  +7 for anything else said in so many words about the main subject, +3 for qualifiers and secondary objects.
  Do not patch them as the task changes. The rules on how they balance (two +10 checks, one error, errors under
  half the positive weight) only warn before hand-over and never stop a proof or a run.
- **A pass mark has two lives, and only the person's answers end the first.** A *working* mark is set when
  the measure is written (C): midway between the untouched start's reading and the reference's. Where the
  start has nothing to read there, midway between the reference's reading and the nearest known-bad one. The
  far end of a range (too much of the thing) is set the same way from the nearest result with too much. A
  working mark never sits on the reference's own reading, and nothing moves it: not a viewer, not a build, not
  a solver run. The *final* mark comes from the person's answers on the check's ladder (D, class 1): **the
  reading of the step they picked as the cut-off** (the first that has the thing, or the last that still
  has it), in each direction the ladder runs, with no margin. It
  may land nearer the reference than midway or further from it. After that it moves only when they say, of
  a result they are asked about on that thing, that one beyond the mark has it or one inside the mark lacks
  it. It is never moved toward the reference to make a task harder. What they said about other things on the
  same clip has no bearing on this mark. _(notes 11, 27, 28)_
- Each mark sits on the outermost reading the person said has the thing, so a new result with the thing a
  little further out misses that check. When they say it has the thing, the mark moves.

- **A grade that could not finish is not a score.** When the grader stops (it cannot render on this machine,
  a measure raises, the time runs out, the machine is lost), the result has no score: find why, repair or run
  again, and never record it as 0. The same when two grades of one result differ (render noise moving a
  reading across its mark): that is the measure's fault, to be repaired by a steadier reading, and the result
  is not marked down for it. A result is scored 0 only by a grade that finished and found nothing met.
  _(note 53)_

The checker does the sums. The person is never shown any of this.

## 5. The table every result is sorted by

Every result that is tested, in the loop (D) or after a solver run (F), is sorted the same way, **one thing at a
time**. "The eye" is the three viewers in the loop and the person wherever they have answered; the person's
answer always stands over the viewers'.

| | To the eye it is fine | To the eye it is wrong |
|---|---|---|
| **The check says met** | 1. rightly passed | 4. wrongly passed: a blind spot |
| **The check says not met** | 3. wrongly failed: too tight, or it reads how the thing was built | 2. rightly failed |
| **No check is about it** | | 5. a fault nothing checks |

And outside the table: **6. the run itself failed** (the agent quit, the environment or the grader broke).

A clip where the eye and the checks both find something missing, but different things, is not agreement: it is a cell 2 for one
thing and a cell 4 or 5 for the other.

**What to do, cheapest first:**

| Cell | Do |
|---|---|
| 1, 2 | Nothing. Cell 2 is the task being hard there. Only when several solvers fail the same sentence the same way while following it: reword that sentence (E below). |
| 3 | A. the pass mark, when the person said this result has the thing: it moves out to this reading. If that would let in a result they said lacks it, B. If the eye is fine and a viewer says a thing the instruction asks is not done, the sentence asks for more than the person needs: D. |
| 4 | Ask the person about this clip on that thing. When they say it lacks the thing: A, if tightening fails nothing they said has it; otherwise B. |
| 5 | The two tests below; then C, or a line in `known_gaps.md`. |
| 6 | F. run again. It is never a low score. |

- **A.** Move the check's pass mark.
- **B.** Change what the check measures (the loop of part C).
- **C.** Add a check or a part, with its sentence when the instruction does not already say it.
- **D.** Narrow or take out a sentence and its check, in the person's words, with one direct question.
- **E.** Reword a sentence to what the person meant; the check is unchanged.
- **F.** Run again.

**Cell 5 is decided by two tests, both run and neither guessed.** (1) Does the reference avoid the fault? If the
reference shows the same thing, stop: write it in `known_gaps.md`; nothing scores it. (2) Is there a check that
fails this one and passes every result the person did not find this fault in? Find out by building it (part C). Both yes: it goes
into the instruction. **Widen a statement that is already there before adding one**: most often the result did
what a statement says at one place or moment and no further, and the fix is that statement made to cover the
whole of it. Where widening goes past the person's words, ask one direct question with the clip beside it. Test
2 is a "no" only with the record part C asks for; then it is a line in `known_gaps.md` and one sentence to the
person. `known_gaps.md` is only ever for what the instruction does not say. _(note 12)_

**After every action:** `T regrade` (every earlier clip and run again, from saved readings: a fix can break what
worked). **The reference comes first.** Any change to a check, a part, a pass mark or a measure's code is tested
on the reference and the untouched start before anything else: the reference must still meet every check and
the start none. `T regrade` and `T grade` do this by themselves: when anything changed since the last proof they
prove the two again (Blender reads only the measure that changed, so it costs seconds to a few minutes) and
grade nothing while the proof fails. A change that makes the reference fail is undone or fixed at once. It is
never left in place while other clips are tried, and a pass mark is never moved to let the reference back in
without asking why the reading moved. Read `check/REFERENCE.md` after every change: it shows each reading beside
its mark, so a reference that now passes by a hair is seen too. Actions A and B change nothing the solver is given: no solver run is made because of them. After C,
D or E the instruction changed: **collect every change to the wording that one analysis calls for and make them
together**, then three readers match it to the checks once, it is cut back once (B, step 3), and every solver
run made on the old wording no longer counts.

Never widen a mark to get a task through, and never change anything because a solver did well.

## 6. The phases

**The task that is delivered is answered with a bpy script.** The task is saved in two forms from the same
instruction and checks: the solver hands in one script, run once on a fresh copy of the start, or the solver
saves the scene. Both go into the bundle. Every solver run in E, F and part 8 is a script-form run. The scene
form is run only when someone asks. Clips made in D save the scene, since they are only material to look at.

### A. Scenes

```
T spans <BFF_ROOT>/films/<slug>
```

writes `tasks/<slug>/SPANS.md`: every step in order with the direction it served, the person's directions and
verdicts in their words, and the runs of steps on one direction.

A **span** is the stretch between two saved scenes: a before and an after. It is a task when the person
reviewed its subject more than once and accepted where it ends, a viewer can plainly tell the start from the end
on at least two things, and at least three checks can be written for it. **How the film got from the one to the
other does not matter**: the steps between need not have been directed by the person, and the agent's own steps
on the subject count the same as directed ones. What marks a span worth taking is several rounds of review on
one subject, because that shows the subject was not got right first time. _(note 29)_

1. Group the directions by subject (two are one subject when one cannot be fixed and judged without the other)
   and **join the runs of one subject**: one task for all the work on it, from before the first step that
   touched it, directed or not, to its accepted last. A late run alone starts where most of the work is done.
2. **A reference close to its start is too easy.** Look at both. Strip the start further back (step 4), join
   more runs, or drop it.
3. Exclude subjects already used (`tasks/<slug>/spans_chosen.md`). Pick one unused candidate you expect to be
   hard to recreate, preferring the subject the person sent back most often, and record there the steps, directions, accepting verdict and why. Tell the person in one
   sentence which part of the film you are starting; do not ask them to choose.
4. **The two scenes.** The reference is always a scene the film saved, the one the person accepted, and it is
   never changed: the task builds toward what they approved. **The start does not have the subject.** Whatever
   the reference has that the task asks for is absent from the start. Build the start forwards from the film's
   own step scripts with every step that touched the subject left out, directed or not
   (`T snapshot <film> <task name> --reference <step> --leave-out <the subject's steps>`), so that everything
   else in the film is finished and the subject is not there at all. This is the standard for every subject
   task, and it will usually mean building a start the film never passed through.

   The one exception is a subject the rest of the scene cannot do without (other things are attached to it, or
   the shots are framed on it). Then keep only its first rough step, the plain grey blockout, and leave out
   everything after. A start that already has a working version of the subject, to be corrected, is not a
   start: a task that only re-tunes something already placed and timed is too easy. The start need not be a
   state the film was
   ever in. It is still made only of the film's real steps: never take the finished scene and put faults back by
   hand, and never worsen what a step made. A saved scene is used as the start
   (`--start <step> --reference <step>`) only when it already is that stripped-back state. Record in
   `spans_chosen.md` which steps were left out and, where the blockout was kept, why the subject could not be
   taken out.
   `T leftovers <task>` must say START CLEAN. _(note 31)_
5. Compare the scenes object by object (`start_build/differences.md`). An object no left-out step touched must
   read the same in both; fix one that does not with `tools/blender/take_from_reference.py`. Render the start:
   the subject must not be in it (or only its grey blockout). A difference their directions do not cover is one question to
   them.

A span that cannot become a task is one line in `tasks/<slug>/skipped.jsonl` (part 9).

### B. The instruction and the checks in words

**1. Settle the wording.** Draft first, from the record alone: what is wrong now (or, when the start has none of
the subject or only its placeholder, what is missing), what is wanted, what to keep,
and the closing line (everything is made in the scene, no placeholder shapes left visible, the file still opens
and renders). Then ask whatever the record leaves open: which objects and shots their words cover, what must
stay, which of two things said at different times counts, and for a loose word a few more of their own words.

**The person sees the whole draft from the first page on.** Every page of wording questions has the draft as it
stands at the top, whole, as text (the page's `"context"` blocks; never a picture of text), under a line such
as "This is the brief so far. The questions below are its open places." Each open place is marked in it with its question's number, and on a later page the sentences that
changed since the last one are marked too. This is context for their answers, not a request to approve it:
ask nothing about the draft as a whole, here or later. A question about a phrase is hard to
answer without the sentences around it, and they should see the brief shrink or grow as their answers land.
_(note 30)_

- Only what a viewer sees. No method, setting, tool or value the person did not say.
- **Say what is wanted, not what is not.** A "do not" of theirs is written as the wanted thing so that it also
  rules out what they ruled out; when they gave only a "do not", ask what the film's version does there. Keep
  lines are the one place a "do not" belongs. Nothing they said is cut to make the wording easier.
- Name what the start has by the name it has there. Never name something the solver must add. Nothing about
  checks or about handing in.
- Every sentence names its source (the direction, their words) in `instruction_check/sources.md`.

Three readers get the instruction, the person's words and the start as rendered; three more get the instruction
and the reference. They list: methods or values the person did not say; anything about checks; asks left out or
added; words two artists would read differently, with what each reading looks like; statements the start
contradicts; sentences the reference does not satisfy. **Every finding two readers make is repaired** in
`instruction_check/findings.md`: reworded; or asked of the person, when two readings would look different on
screen; or closed as "no difference on screen" with one line why. Read again after every change.

**2. The checks in words.** `<task>/checks.md`: one check for each thing asked and one for what must stay. For
each: what is looked at and in which shot, what passes and fails in words with no number, the words it reads,
its provisional weight.

- **One thing in the instruction is one check** (rule 3). Its parts are the readings needed to tell whether
  a result has that one thing: the same thing read in each shot it is seen in, or more than one reading of
  it. **A part belongs only when its reading moves along the check's ladder** (C, step 8): a reading that
  stays put while the thing goes from there to not there is reading something else, and comes out (`T ready`
  lists it). **Too much of a thing is the far end of a range on the same part** (`"op": "between"`), set by
  the ladder's steps past the reference. It is never a separate part or a separate check: that would count
  one reading twice. `T validate` warns about a positive check with many parts or with parts from different
  measures; answer each warning in `checks.md` or take the parts out. _(notes 25, 28)_
- **Error checks are few.** They are for what the instruction says must stay (one for the objects and
  effects kept, one for the cameras and when each shot begins and ends, each with a part per thing) and for
  the closing line (a placeholder left visible; the file does not open and render). Everything about a thing
  the person asked for, too much of it included, is in that thing's positive check.
- Something the person asked for is never an error check.
- A thing the start already meets cannot be a positive check. The same goes for a part: **no part the start
  already meets sits inside a positive check** (`T check` says INVALID). A range is one part, and the start
  fails it at its near end.
- Every result scored from a picture also has a check that the thing is really in the scene and not a flat
  picture facing the camera.

Three readers match the list to the instruction: every thing described has a check, every check reads something
described, and for each check whether a result that does what the words say could fail what the check asks.

**3. Say no more than is needed.** A solver handed everything the person said has little to work out. Save the
settled wording as `instruction_check/instruction_full.txt`, then draft the shortest version: one sentence for
everything the real thing settles by being real, naming the properties it covers; one plain sentence for each
thing that is a choice of this film; "what is wrong" in a line; the keep list and closing line unchanged. It
says less than the person did, never something else. Three readers, words against words, say for each check
which words it reads and whether a likely result that does what the draft says could still fail it. Where two
agree, put back the fewest words, from the person's own. Repeat with new readers until no check is flagged by
two; after three rounds a check still flagged gets its sentence back whole. Then the readers of step 1 on the
result. Keep each round in `instruction_check/shorter/`. _(note 13)_

**The person is not asked to approve the brief.** It is made of their own words, every open place was put to
them as a question about what they want, and readers have matched it to those answers: reading two versions
of a paragraph and saying yes is not something only they can do, and it is not a good use of their time. The
finished short wording is shown at the top of the next page they get anyway (the page of rows, D), under
"This is what the other AI will be given", as context for the rows and with no question attached. If they
say something about it there, act on it as on any other answer. **No check goes into `task.json` before the
short wording has passed its readers.** Until then measures may be tried on the two scenes
(`measures_trial/`), since that depends on no wording.

**Whenever the instruction or a check changes later**, steps 2 and 3 are run again on what changed before
anything is built, graded or sent to a solver. That is words against words and builds nothing.

### C. Measures

Each check has its own measuring code in `<task>/measures/<name>.py`:

```python
def measure(q, tools):
    """The check's sentence. What this reads, on what, in which shot, in what unit."""
    return [{"at": "mid", "gap_cm": 1.4}]
```

`tools` gives `bpy`, `scene`, `np`, `pick`, `shot_list`, `camera_of`, `frames_of`, `render_still`, `render_mask`,
`read_picture`, `hsv_of`, `pictures` and `exclude` (the start's object names). An item uses it with
`"measure": {"probe": "script", "file": "measures/<name>.py", "field": "gap_cm"}`, or under `"parts"`.

A good measure reads one check; **reads what the film's camera sees** in the shots the instruction covers (the
scene itself is read only to confirm the thing is really there in 3D and that what had to stay is unchanged;
never object counts, names, modifiers or keyframes) _(note 14)_; finds its subject without the solver's names;
returns numbers a person can picture and contains no pass mark; gives the same number on any machine (fixed
frames, size and samples, no randomness, no GPU); says `{"found": false}` when it cannot read, never a guessed
zero.

**Building a measure is a loop the session runs alone.**

1. **Look first.** Put frames of a result that has the thing and one that does not side by side, unlabelled, a
   strip in order for anything that moves. Three viewers get the person's words and the two sheets and say
   which has it and what in the picture told them. What they point at is the list of readings to try. When
   they cannot tell, change the frames before writing code. Do not start from the dictionary meaning of the
   person's word. _(note 15)_
2. **Make test clips for it**: copies of each result that has the thing (the reference, and results the person
   or the viewers said have it) with the fault put in at several strengths, and without it. Viewers confirm each shows what it was built to show.
3. **Write a reading and run it on all of them.** For every clip it puts on the wrong side, draw what the
   reading found on the frame (the edge it traced, the patch it counted) and look. Either the drawing misses
   what a viewer sees, or some other property moves the number. For each such property (from the list of what
   a viewer can notice, part D, `unsaid`) build a pair that differs only in that and require the reading not
   to flip.
4. **Repeat** until one reading puts every with-fault clip on one side and every without-fault clip on the
   other, then run it on every result the person answered about for this thing, both ways. Then run it on
   other builds of the same thing (a solver run's scene, or a copy built another way: a mesh flame and a
   volume one, glass as an object and as a material, steam as a volume and as cards), each with and without
   the fault. A reading that finds nothing or the wrong thing on a build that plainly has it is reworked to
   find it there too. The other ways go inside the measure, and its row says which way it found; a check
   never passes through "this part or that one". Any ray or mask render that stands in for the camera leaves
   out what the camera does not show (`hide_render`, or `visible_camera` off): scene ray casts and Workbench
   masks still see those. _(note 50)_
5. **Set the working pass mark** (part 4) in `measures_trial/<check>/provisional.json` with the readings it
   came from.
6. **Read the reference and the start with it, and save that.** A new reading, or a new part of a check, goes
   into `task.json` and `T check` runs before any other clip is graded with it. The reading on the reference
   and on the start is then in `check/REFERENCE.md` with every other check's. A reading that was only tried in
   `measures_trial/` and never proved this way is not part of the task.
   Then the reader with the list of other ways and `T otherways --lint` (part 1, rule 4), before its ladder is
   built: a mark set on a reading that is repaired afterwards has to be placed again.
7. **For a keep error, break the kept thing** (class 2 of part D). Make a copy of the reference with that one
   kept thing changed and nothing else. The error must fire and no positive check may change its answer. No
   viewer is needed. Keep them in `selftest/keep/`.
8. **For a positive check, build its ladder** (class 1 of part D): versions made from the reference with only
   this check's thing changed.
   - **Its shape comes from the pass mark.** "At least": steps run from the reference back toward the start,
     and beyond the start's level if the start is not plainly wrong; one cut-off. "At most": steps run from
     the reference toward too much; one cut-off. A range: steps both ways with the reference in the middle;
     two cut-offs, asked as two rows.
   - **Coarse first, spaced for the eye, and extreme enough to fail.** From a plainly wrong end to the
     reference with two to four steps between, spaced by what looks different, not by equal readings (for
     many things each step doubles the change). Never bunch steps around the working mark: steps a person
     cannot tell apart tell nothing. **By default every row goes far enough that its end is certain to be
     turned down**: at least to the start's level, and past it when the start is not plainly wrong on this
     thing; for too much, well past anything a sensible result would do. A row that stops where everything
     still passes has not found the cut-off, it has only shown the cut-off lies further out.
   - **Small next to the reference.** The steps get smaller toward the reference: the step beside it is the
     smallest change the viewers can still put in order, and each step further out about doubles it. A row
     whose step beside the reference is already plainly wrong can only be answered with the reference, and
     that answer says no more than "somewhere between those two". Before a row is shown, three viewers say of
     the step beside the reference whether they would accept it: if all three turn it down at once, the row
     is too coarse there, so add smaller steps until one is in doubt. This is a test of the row's spacing; it
     sets no mark. A thing with no amount between (it is built or it is not) has no such step and needs none.
   - **Still or clip, by the thing.** A thing that is true at a moment (how much, how soft an edge, where it
     comes from) is shown as stills at one fixed frame, cropped and enlarged to where viewers said it shows
     (part 3, the focused look). A thing that only exists over time (it varies, it answers a movement, when
     it is gone) is shown as clips, as short as will show it.
   - **Viewers must be able to order it before the person sees it.** Three viewers get neighbouring steps in
     unmarked pairs and say which has more of the thing; all three must order every pair rightly and call the
     wrong end plainly wrong. Save the result as `selftest/ladders/<check>/order.json`
     (`{"ordered": true, "pairs": [...]}`). This measures whether the difference can be seen. It sets no mark.
     If it fails: spread the steps, push the end further, or change how it is shown. **After two tries a row
     that still cannot be ordered is not shown to the person**: the thing cannot be seen at the film's size, so
     the measure reads something a viewer does not, or the thing is not separate from another (rule 3). Go
     back to the measure or the grouping.
   - **Read every step on its own check only, and list them** in order, furthest toward the start first, in
     `selftest/ladders/<check>/steps.json` (`["<example name>", ...]`):
     `T grade <task> examples/<step>.blend --out examples/_grade/<step> --only <check>`. That runs this check's
     measure and no other, so a step costs seconds, not a whole grade of the film, and the row can go to
     viewers and to the person as soon as its steps are built. Along the ladder every part of this check must
     move; a part that stays put comes out of the check.
   - **Grade in full only the steps beside the mark.** Once the person has answered the row, grade the two
     steps either side of their cut-off without `--only`, into the same folders (what was read already is not
     read again). **On the step they accepted, every other check must still answer as it does on the
     reference.** If one does not, a result that is right about this thing would lose points for it elsewhere:
     the two read one thing between them (merge them, rule 3), the step changed more than one thing, or that
     other check's mark sits too close to what the step shows; repair that before going on. The step they
     turned down may be turned down by other checks too: one honest change often has two visible effects, and
     nothing is repaired for it. _(note 49)_
     A step that is rebuilt, dropped or far from the mark is never graded in full. Full grades run in the
     background and never delay a page. `T ready` tests all of it.

Only clips the viewers could not settle go to the person, together on one page, as "does this one have it?".
Their answers are labels (`measures_trial/<check>/labelled.json`, kept apart from the viewers'), and every
later reading is run on all of them. Keep every attempt in `measures_trial/<check>/`.

**When a reading does not sort the clips, the answer is more and more varied clips, not the person.** Anything a
viewer can see can be measured with enough examples to measure it against. A handful of clips lets a reading
look right for the wrong reason, or leaves nothing to tell two readings apart. So widen the spread, in a loop
that needs nobody. Keep it in `measures_trial/<check>/spread/`:

1. **Make many, cheaply, several at once.** Start fresh builders on the smaller model, each given a copy of the
   reference, another result that has the thing, or the start, and one line: have the thing strongly; have it only just; nearly have it;
   not have it at all; have it built another way; have it, or not, while something else a viewer can notice is
   changed. Take the "something else" from the list of what a viewer can notice (part D, `unsaid`), one or two
   at a time, so that every other property is seen both with the thing and without it. Two or three dozen is a normal spread. Add clips swept by a script where a
   single setting changes the thing. Run as many at once as the machine takes without slowing each to a crawl.
2. **Viewers label every one** for this thing and nothing else: plainly has it, plainly does not, unclear. The
   plain ones are the labelled set. Drop a clip that does not show what it was built to show.
3. **Put a third of the labelled set aside**, unseen, spread across the kinds.
4. **Try readings against the rest, many at a time.** Write each candidate as a small function, run all of them
   on all the clips, and table how each sorts the labelled set and whether it flips on any pair that differs
   only in something that should not matter. Combine readings when no single one sorts them. Look at the
   drawing for every clip a promising reading gets wrong.
5. **Test the best on the third set aside.** It must sort those too. If it does not, it was fitted to the clips
   it saw: go back to 4.
6. **Make new clips where it is wrong or unsure**: more like the ones it misjudged, and more between the nearest
   "has it" and the nearest "does not". Then from 2 again.

It is done when a reading sorts the clips it was not built on, stays put on every pair that should not move it,
and agrees with every clip the person has judged for this thing. Only the clips the viewers called unclear go
to the person, together, when the loop has otherwise finished: those are what looking could not settle, and
their answer with a few words on what they see is the input the loop needs. If a reading that sorts the whole
spread still disagrees with the person on a clip they judged, the thing measured is not the thing they saw:
show them that clip beside the nearest one that reads the same and ask what differs between the two.

This runs in the background. Every other check, the loop of D and the solver run go on meanwhile; the open
check is a line in `STATE.md` with how many clips and readings it has been through.

A model may be asked one plain question of fact about named frames in place of measuring code only for a thing
that is not a main check, after the spread has been through this loop, tried as a measure is (each clip asked
three times, on the whole labelled set and every clip the person judged); all such questions together carry at
most a fifth of a task's weight.

**A thing the instruction asks for is never handed over unchecked.** There is no gap for something the person
asked for, and they are not asked whether to go on with one: the loop above goes on. Words of theirs leave the
instruction only if they say so themselves. _(note 16)_

Write the checks into `task.json` (format in [docs/task-check.md](../../docs/task-check.md)) and prove it:

```
T check <task>         # the start must score 0, the reference must meet every check
```

If the reference fails a check, the check is wrong: fix it so it asks exactly what its sentence asks.

`T check` writes `check/REFERENCE.md`: every check and part, what it reads on the start and on the reference,
its pass mark, met or not. From here on that file is always true of the task as it stands, because every later
grading proves the two scenes again first when anything changed (part 5).

### D. The self-test loop

**The session tests its own checks, by looking, and the person sees the end of it.**

**What gets tested: four classes.** Every result made to test with belongs to one class, and each class
answers its own question. _(note 25)_

| Class | What it is | What the checks must do | How it is made | Who settles it |
|---|---|---|---|---|
| 1. An asked-for thing, at a different amount | the reference with one asked-for thing done less (toward the start) or more (past the reference) | that thing's check changes its answer at the right step; no other check moves | the check's ladder (C, step 8) | the person, on the ladder |
| 2. A kept thing, broken | the reference with one thing that had to stay changed | its keep error fires; no positive check moves | C, step 7 | nobody: the error fires or it does not |
| 3. A thing the reference does not have | a fault added, or something wrong that nobody asked for | an error fires when the instruction rules it out; a fault no check notices is a gap to settle (cells 4 and 5) | a fault put into a copy of the reference at several strengths; a result built to look wrong while passing every check; blind builds `unsaid` and `reading`; later the solver run | viewers; the person only for a fault no check covers |
| 4. Another way of doing it right | a result that differs from the reference where the instruction leaves it open, or is built another way, and still has the things | no check changes its answer (cell 3: a check too tight) | a pair differing only in one other property a viewer can notice; a blind build `method`; the session's own build by another method | viewers, then the person once per build, thing by thing |

**The order is fixed.** Class 2 was done in C. In D:

1. **Class 1 first, for every positive check, with the person.** As soon as the rows pass their ordering
   test the person gets one page with one row for each thing (two for a range): a `cutoff` question, saying
   what changes and which end is which, with the film's version marked, asking for the first step where the
   thing is as it should be or the last that still has it (part 2). Every thing's row goes to them, whatever
   the viewers think of where the cut-off is. Where their cut-off falls between two steps that look far
   apart, show one finer row between those two: at least three new steps in that gap, each about halving
   what is left of the change toward the better end, down to the smallest viewers can order. One step in the
   middle is not a finer row. **Where the first step they accept is the reference itself, that is this
   case**: the step beside the reference was too far from it, no mark is set from the answer, and the finer
   row goes between that step and the reference. If a finer row is again answered with the reference, the
   mark is put between the reference's reading and the smallest step viewers could order, and the row is
   not shown a third time. **Where they would accept every step of a row ("all of
   them"), the row did not reach far enough: extend it further out and show it again, until a step is turned
   down.** No mark is set from a row on which nothing failed. If they still accept the row's end once it
   has been taken as far as the thing can go (to the start's level and beyond), the thing is not something
   they would turn a result down for: narrow or take out its sentence with one direct question (action D of
   part 5), and its check goes with it. Their answers set that check's pass mark (part 4), and
   nothing else does: no viewer, build or solver run moves a mark or is used to look for where one belongs.
2. **Class 4 next.** A check that says "not met" on one of these while viewers see its thing is too tight.
   When a check has said "met" only on the reference and on its own ladder, make the session's own build by
   another method for it.
3. **Class 3 last.** Faults the session can think of, then the blind builds, which bring the faults nobody
   thought of.

Start the slow builds of classes 3 and 4 in the background as soon as the wording is through B; they are
sorted in this order when they arrive. Builds on the smaller model run several at once; builds on the
session's own model one at a time. **A whole fresh attempt differs from the reference in many things at once,
so it never sets a pass mark and never stands in for a ladder.**

```
T solve <task> --nudge "<one line>" --kind method|reading|unsaid     # a blind build: one pass, saves the scene
```

A blind builder is the same fresh agent as the solver, given the instruction, the start and one line. Nudges
never come from what the reference looks like: `method` takes the two ways furthest from how the reference was
made; `reading` takes the two loose words whose readings look most different; for `unsaid` a reader marks what a
viewer can notice (shape, width, size, how many, spacing, place, colour, brightness, how see-through, edges,
movement, speed, how varied, whether it reads as one piece, how it meets what it touches) as said or not said,
and the builder is told to do the unusual thing on two or three of the unsaid ones. Record them in
`builds/nudges.md`. A build is never a solver run and says nothing about whether the task is fair. _(note 17)_

**One build with the least work, always.** Before the solver run, the session makes one result itself that
does the least a lazy solver would: every object the instruction names as a plain shape of about the right
size, place and colour; every event at its time; and each of the cheapest fakes the reader of rule 4 named.
Nothing in it is made well. Grade it. It should score **under 0.6**. When it scores more, list the checks it
met: each is paying for a thing being there and not for the thing the person asked for. Repair the measure so
that it reads the thing (its shape, its surface, how it moves), or say in `known_gaps.md` why it cannot. Never
change a weight for this: weights are the person's (G). Record it in `builds/least_work.md` with its score and
the checks it met. _(note 51)_

**Three tests of where the points sit, after every change.** A task is too easy when a large share of its points
goes to things every attempt gets right. `T regrade` takes every blind build's and solver result's answers
(`builds/`, `solver_runs/`) from the readings its last grade saved, and writes the three tests at the end of
`examples/REGRADE.md`; `T ready` refuses on any of them. No attempt is measured again for these tests: the stated
test needs only the task, and an attempt graded on older checks is left out (the report names it) until a grade
on the current checks brings it back. Re-grade old attempts only when too few are left to read a test. They are made again whenever a check, a weight, a mark or a measure changes, because
`T ready` asks for a regrade of the task as it stands.

1. **Stated.** Does the brief give the check's answer outright: a frame, a number, a count, a name? Then meeting
   it takes copying, not judgement. Every positive check of a whole-film task says which it is in `task.json`
   (`"stated": true` or `false`). The stated checks together carry at most 15% of the positive points.
2. **Together.** Do several checks give the same answer as one another on every attempt, at least two attempts
   meeting them and two not? Three or more such checks are one decision of the builder's counted several times
   (one set of markers and keyframes earning five checks). Merge them, or say on each why it is its own thing
   (`"apart": "<why>"`). Read once there are five attempts.
3. **Floor.** The checks every attempt meets carry at most 25% of the positive points. Read once there are three
   attempts; a whole-film task needs three before it is ready.

The repair is to the structure, which is the session's to work out: merge the checks about one subject into one
check with every part required, at the weight the table gives that one thing, keeping each part's measure and
mark. Do not ask the person which to merge. The weight of a thing that stays its own check is still theirs. The
report also lists the checks no attempt meets: such a check is hard or is wrong, so look at its readings on the
attempts before trusting it. _(note 54)_

**Which model builds.** `unsaid` and `reading` builds are there to bring faults, so run them on a smaller, faster
model of the same family (`--model`; in Claude Code `--model sonnet`): several fit in the time of one, and a
model unlike the session fails in other ways. `method` builds, and anything meant to come out with the things done, run
on the session's own model. Never the smallest model: a builder that cannot drive Blender fails everything
and teaches nothing. The person's sign-in covers these; no extra key is used.

**One turn of the loop**, which needs nobody. Keep each in `selftest/<n>/`:

1. **Make the result** and write what was changed and what the checks ought to say (`intent.md`).
2. **The checks answer first.** Write their answer for every check (`prediction.json`: reading, mark, met or
   not). It is never changed afterwards.
3. **Three viewers look**, beside the film's version (part 3): the sweep over every thing the instruction
   describes; a focused look at anything not called "has it"; and, when the checks' answer is a
   high score, the open look for what else differs.
4. **Sort each thing by the table of part 5** (`result.md`) and do what the table says.
5. **Go again.** After a wrong call: the same clip until the check gets it right, then `T regrade`. After a clean
   turn: a new result aimed at a check not yet tested both ways.

**The loop stops when** the person has answered the ladder of every positive check, every keep error has
fired on its broken copy, every check has been rightly failed by something made to fail it and rightly passed by
something that differs from the reference (a check only ever seen saying "met" on the reference has not been
tested for being too tight), and a whole round brings no wrong call. Then the person gets **one
page**: for each check, the clips the viewers could not settle on its thing, each asked about that one thing, with
the film's own among them. Their
answers are the final call: sort again by the table with their eye, fix, and run the loop again for any check
they overturned. When a second result
built differently has, by their answers, a thing every check reads, set one aside untouched
(`examples/kept_out.json`) and grade it once before hand-over: each check must agree with their answers on it.

**Ready for a real run.** `STATE.md` has these four lines, each "yes" or "not yet, because ...":

1. The untouched start scores 0 and the reference scores 1 (`T check` says VALID).
2. Every fault the eye has named on a clip has a check that said "not met" on that clip.
3. No check disagrees with the person on a thing they answered about.
4. The last round named no new fault and made no wrong call.

**The tool decides the part it can read.** `T ready <task>` says READY or lists what is not yet so, and `T solve`
(a real run) and `T harbor` refuse to start until it says READY:

- every positive check has a ladder that viewers could order (`order.json`) and the person answered with a
  cut-off: the page's `answers.json` is saved in `selftest/ladders/<check>/` beside `steps.json`, and each step they answered is a line of
  `examples/examples.jsonl` with their answer on that thing;
- along each ladder every part of its check moves and the check's answer changes somewhere (each step read
  with `--only` at least); the steps either side of the mark are graded in full, and on the accepted one no
  other check is lost;
- every error check has been seen to fire: the broken copy of C, step 7 is graded with
  `T grade <task> <copy> --out selftest/keep/<check>/grade`, where the error fires and every positive check is
  still met;
- `T regrade` was run after the last change to a check, a pass mark, a measure or a scene, and no check
  disagrees with the person on its thing.

**Going back changes all of it.** After any change made back in B, C or D, the proof is made again by itself
(part 5), the structure rules are tested again (`T check` says INVALID for a positive check with a part the
untouched start already meets, and warns about many parts or mixed measures), and the task is NOT READY until `T regrade` has been
run on the task as it now stands. A solver run made before the change says nothing about the task after it:
make a new one (E). _(note 26)_

The moment all four say yes and `T ready` says READY, go to E. Do not wait for a tidier measure. What has not been shown (for example
"check R04 has said "met" only on the reference so far") is written in `STATE.md` and worked on while the solver runs.

### E. The real solver run

Before the first run, see that the film's own steps, run as one script, score 1
(`T harbor <task> --answer script --out <a scratch folder>` must score 1). If they do not, the script form is
broken, not the solver.

```
T solve <task>          # one bpy script is the answer (the default); --answer scene only when asked for
```

**Start it early.** The solver is handed the instruction, the start scene and the pictures, and nothing else. Its
result does not depend on the checks, the measures or the pass marks, so the run does not wait for them: start it
with `T solve <task> --early` as soon as those three things are settled, while C and D go on, and grade it with
`T solve <task> --grade <solver_runs/run>` when `T ready` says READY. A long run and a long grading queue then
take the time of the longer one, not the sum. _(note 48)_

- *Settled* means: the instruction is through B and has been read for sentences that give too much away (each
  sentence traced to the script, the shot list or a direction of the person's; one the session added with no
  source comes out); the audit of part 1, rule 4 has been run and nothing it found still changes the wording; the
  stills are chosen; the start is built. It does not wait for rows the person has yet to answer: their answers
  move marks, not words.
- *If the instruction, the start or a picture changes afterwards, that run was of another task.* The tool
  refuses to grade it and says so; make the run again. Do not keep its score, and do not edit what the solver
  was handed back to what it was in order to keep the run.
- The run is still not read, watched or steered while it works (part 1, rule 7), and nothing about it is used
  to change a check before it is graded: the checks' answer is written first, as F says.

It starts the agent's own command line, headless, in a new empty folder with only the start scene, and gives it
the instruction word for word. **The solver is the session's own model at its own effort, never a smaller one**:
this run tests the description and the checks on a serious attempt by someone who has only the description,
and a weak solver fails for reasons that say nothing about either. It is not there to show the task can be done:
the reference shows that. The script it hands in is run once on a fresh copy of the start. A script that
errors scores 0: that is the solver's result, unless the error is in the environment. Grade with one run; a second
run (`--repeat`) only when the person asks for it (note 55). Let it run in the background. Never start a solver another way, and never write its prompt.

### F. Analysis of the solver run

1. `outside.json` in its folder must be empty. Anything in it means the run does not count: cell 6.
2. **Read the whole record before the score** and write `solver_runs/<run>/fairness.md`: what the solver took
   the task to be, set beside the instruction; where it hesitated, guessed or went back, and on which
   sentence; what stopped it that was not the task.
3. **The checks' answer is already written** when the run is graded. Three viewers then look at its clip beside
   the film's version (part 3): the sweep, a focused look at anything not called "has it", and
   always the open look for what else differs.
4. **Ask the person, thing by thing, about what the eye has not settled**: each thing the viewers could not
   settle or where the viewers and the checks disagree, one question each (part 2), with the run's clip beside
   the film's own, and the open question at the end. What the viewers settled plainly and the checks agree with
   is not asked.
5. **Sort each thing by the table of part 5**, with the person's eye, and do what it says. For every check the
   run failed, also say from the record whether the solver understood and did not manage it (cell 2, nothing
   to do) or did something the words allow (the sentence is unclear: action E).
6. **A solver run is the costly test. What it shows is worked out in the loop, not by running the solver
   again.** For every cell 3, 4 or 5, go back to D with this run's result as the base: make copies of it with
   that one thing put right, and with it made worse, add them to the clips, and turn the loop until the checks
   sort the result and its copies rightly and the four lines of `STATE.md` say yes again. Moving a pass mark
   because the person said the result has that thing needs none of that: move it and `T regrade`.
7. **Then a fresh solver run confirms it.** Whenever a measure, a check or the instruction changed because of a
   run, the loop is where the fix is worked out and a new solver run (E, a new agent) is where it is tested:
   the copies in the loop were made from results already seen, and a fix that sorts those rightly has not yet
   met a result nobody has seen. Start it as soon as the four lines of `STATE.md` say yes again. The only
   change that needs no new run is a pass mark moved because the person said that run's result has the thing.
8. **The task is finished when the latest solver run needed no change to a measure, a check or the
   instruction**: every thing in it sorted into cells 1 and 2, or what did not was settled by a pass mark their
   answer on that thing moved, or is a line in `known_gaps.md`. A run that was followed by a fix is never the
   last run. Do not run again after a run that needed none, and do not build more clips. The score is not part
   of this: the analysis is finished when its check called every thing in the run rightly, met or not met.
   _(note 18)_

Keep every run.

### G. Hand over

**1. How much each thing matters.** This is the last question, asked when the instruction and the checks will
not change again.

- For each thing the instruction describes, read what they said whenever they found it missing (their words
  and `close` on each answer, `person_words.md`, the open question): did they speak of it as something that
  spoils the result by itself ("that's a reject", "that's wrong"), as one fault among others, or as a small
  thing?
- Propose an answer for each from those words: "I would turn a result down for this alone", "It counts against
  a result, but not enough alone" or "A small thing". Where they never found it missing, propose from how they
  spoke of it in their directions and say so.
- One page (`choice` questions, the proposal as `assume`): each thing in the instruction's own words, those
  three answers word for word, and the reason for the proposal in a line. **The clip beside a question must be a
  near miss**: the mildest result they said lacks that thing, labelled as such, or no clip. Nothing is
  built for this page, and nothing on it says weight, points, score or check. _(note 19)_
- The three answers are +10, +7 and +3; errors keep -7 and -3. The checker needs two things of the first kind
  and errors under half of the rest (`T validate`). If only one thing is of the first kind, ask which other
  they would most mind being wrong; never pick it for them. Record it in `weights.md`.

**2. Prove.** Every pass mark is the one the person's answers set: the last step of the check's ladder they
said has the thing, moved since only by their answer on a clip about that thing (part 4). No mark is fitted to
whole clips at this point or any other. `T check`, then `T regrade`, which must list no thing on which a check and the person disagree that is not
already in `known_gaps.md`. Readings are saved, so a moved mark or weight costs seconds; never grade clips in a loop
of your own or pass `--fresh` without a reason. From here the instruction, the checks and the weights are
frozen: a change to any of them means this part again and every run that was to count made again.

**3. Bundle.** Say to the person in a few lines what the task is and that it is finished on their side, then:

```
T bundle <task>        # one zip: tasks/<slug>/<task name>.bundle.zip. Needs no Docker.
```

The zip holds `harbor/` (the task in both forms, with `tests/rubric.md` stating every limit in words for whoever
receives it), `task/` (the whole task folder), `film/` (the span files and `scoring_cases.jsonl`) and
`session/` (what the person and the agent said and did, with the agent's own transcript; tell the person in one
sentence that the conversation goes with the task). Do not build the zip by hand or leave anything out. Tell the
person where it is and where to send it.

**4. Tidy, once the bundle exists and never before.** A finished task leaves gigabytes of rendered frames that
its scenes can make again. `T tidy <task>` lists what would go; `T tidy <task> --delete` removes it and writes
what went to `tidy.json` and `changes.md`. It deletes still pictures, Blender's backup files and caches, and
nothing else: both scenes, every judged scene and solver result, clips, readings, answers, records, what the
person was shown (`ask/`) and the sheets viewers were given all stay. Tell the person in one line how much
space was freed. Never delete a task's files by hand, and never tidy a task that is still being written: a
clip in the middle of the loop may be the one the next question needs. In contractor mode the session stops
here.

## 7. What may run at the same time

Start a slow step as soon as everything it reads is settled.

| What | Reads only | May start |
|---|---|---|
| the readers of one round | the draft, the checks in words | together |
| the viewers of one clip | the sheet | together |
| blind builds and the builders of a spread, several at once on the smaller model | the instruction, the start, a result that has the thing | when the wording is through B, alongside C |
| the test clips of a measure | the results that have the thing | while other measures are written |
| the solver run, started early (`T solve <task> --early`) | the instruction, the start, the pictures | as soon as those three are settled, alongside C and D; graded with `T solve <task> --grade <run>` when `T ready` says READY |
| regrading after a check changes | the checks, the clips | while the next result is made |

Never together: two pages of questions. If something a running step read changes after all, that run does not
count: say so and run it again.

## 8. Admin mode: container, Harbor, and the buyer's model

Only in admin mode, from a task that has been through F, here or from a bundle.

1. **Export.** Use the `harbor/` folders from the bundle as they are. Only when a check or the instruction was
   changed here, export again (`T harbor <task> --out tasks/<slug>/harbor`): `-script` and `-scene`.
2. **Build both images** (`docker build --platform linux/amd64` on `environment/` and on `tests/`). The
   verifier's build proves the task inside the image. When it fails, a reading differs there: fix the measure
   and export again; never move a pass mark to get a build through.
3. **In the verifier image, grade and keep:** the reference three times; every judged clip; a result that does
   what is asked but changes something kept; an answer the verifier cannot use (missing, will not open, a
   script that errors or never ends: 0 with a reason, never a hang).
4. **One sealed run by the model the task was written with**, on the `-script` task.
5. **The buyer's model**, on the `-script` task, in the harness and at the effort the delivery standard names:
   three runs, all kept, their mean reported, with any baseline models the standard names beside them. A run
   spoiled by the environment or the grader is run again and is never a low score.
6. **Analyse every run as in F**, the clips shown to the person blind.
7. **Difficulty.** Where the standard accepts only tasks under a given mean, a task over it is not delivered as
   it stands. Making it harder means saying less in the instruction, a wider span or more joined runs, never a
   stricter check.

## 9. When something cannot be finished

Never weaken a task to get it through.

| Where | What it means | Do |
|---|---|---|
| the start already shows what is asked | the start is too late | join earlier runs or pick an earlier start |
| the reference fails something the person asked for | wrong reference | end the span at the round they accepted |
| the film does not build without the subject's steps | the steps depend on each other | use the single runs, or a wider span |
| a finding survives its own rewording | the trouble is in what is asked | the person |
| no reading sorts the clips for a check | the spread is too narrow or the thing measured is not what the person saw | widen the spread (part C); it goes on in the background |
| the checks keep making wrong calls on new results | the measures read the wrong thing | rewrite them from what viewers point at |
| solver runs keep bringing changes | the instruction is unclear at its core | tell the person; widen or drop the span |

Beyond the actions of part 5 there are two more, each needed rarely: **move the span** (the task starts again
from the two scenes) and **write something new that was not in the film's record** (only with the person, and
said in `changes.md`).

A span that does not become a task is one line in `tasks/<slug>/skipped.jsonl`:
`{"span", "directions", "ask", "reason": "too_small | no_verdict | cannot_measure | start_already_right | reference_does_not_meet_it | does_not_build_without_it | instruction_not_settled", "detail"}`.
Never drop one silently, and never bend one into a task by checking something easier than what was asked.

**When a task comes back from review.** A reviewer reads `CARD.md` and asks: does each check follow from the
instruction; would another good solution pass each; is anything counted twice or scored from something the
instruction never says. Fix what they name under these rules, run `check` again, and say in one line what
changed.

## 10. Whole-film tasks: the entire film from an empty scene, written last

**Not before the film's subject tasks are finished.** A whole-film task starts from what they settled: their
wording, their checks and the person's answers. Do not start one, draft its wording, or pick its pictures
while any subject task of the film is still being written: every subject task folder beside it must have its
bundle (`T validate` refuses a whole-film task otherwise). If the person asks for one earlier, say in one line
which tasks have to be finished first. When the subject tasks are done, write **one** whole-film task, in
`<film>-whole-film`, with `"kind": "whole_film"` in `task.json`. The solver is given a written brief and a few
stills of the finished film, and nothing else.

**The two scenes.** The reference is the released film's scene, as the person accepted it. The start is the
film's empty scene: the scene saved after the film's first step, before any object (`T snapshot <film> <task
name> --start <first step> --reference <last step>`). `T leftovers` must say START CLEAN.

**One rule decides which checks a task has: the solver was shown it or told it.** A check is in a task only
when its thing can be seen in a picture the solver is given, or is said in the words it is given. Nothing is
scored that the solver had no way to know.

**What the solver is given, and what it is not.**
- *Pictures are frames of the reference*, rendered from the released film's scene. Never a picture made for
  the task: no mood board, sketch, illustration or picture of another film. A picture that is not the film
  leaves open what is wanted, and then a check either accepts almost anything or marks down a fair answer.
- *The brief says everything that is wanted; the stills show how it looks and where it is.* What happens
  over time (what moves, what changes, when, in what order) can only be in the brief. No video is given.
- *Neither says how to build it.* No object or material names from the film's scene (the short list of
  names below is the one exception), no node setups, no
  values, no Blender features to use.
- *The task is hard because the whole film has to be built and made to work, not because the solver has to
  guess what is wanted.* Write the words as a full account of what the result must show. Do not leave things
  out or make the wording vaguer to make the task harder.

**The blind reader's list.** Before C, give a fresh reader only what the solver will be given (the brief and the
stills) and ask it to list everything a result must
show. Do this three times. Match the lists to the checks (`inputs_check/<task>.md`): a check none of the three
lists names is one the solver could not have known, so say its thing in the brief, show it in a still, or
leave the check out. A thing all three lists name that no check reads needs a check (below).

**The whole-film task has its own verifier, made for the whole film.** The subject tasks do not cover the
film: each took one subject, and most of what the brief asks for (the room, the props, the light, the framing
of each shot) was never a task. So the list of checks is not what the subject tasks happen to have. It is
written from the inputs:

1. **List every thing a result must show**, from the brief sentence by sentence and from each still, joined
   with the blind readers' lists (`checks_wanted.md`). One line per thing, with where it is said or shown.
   Rule 3 applies as in any task: one thing, one check, and the grouping is worked out from evidence.
2. **For each thing, look for an existing check first.** Read `task.json`, `checks.md`, the measures and the
   person's answers (`ask/`, `selftest/ladders/`) in every task folder of this film that exists. Where one
   reads this thing, it is the starting point: take its sentence, its measure and what the person answered.
   Record the source in `reused.md`. There may be none; then write the check as in C.
3. **Expect to rework what you take.** A subject task's measure was written for a result that began as that
   task's start scene, and will usually lean on it. Before using one, read its code for each of these and
   repair it:
   - it finds its subject as "whatever is not in the start", or by comparing with stored pictures or readings
     of one scene: make it find the subject in the result itself, and make any comparison picture from the
     result (the same scene with the subject hidden);
   - it picks objects by the film's own names: use only the names the brief gives (below), or find the thing
     from the render;
   - its paths or helper files assume its own task's folder: copy each task's measures into
     `measures/<source task>/` and fix the paths;
   - its pass mark was set on an earlier state of the film (other lighting, colour or sampling): read the
     reworked measure on the subject task's reference and on this task's reference. If they differ, the mark
     has to be placed again from what the person answered, not carried over as a number.
   A reworked check is a new check that began from an old one: prove it here on both scenes, and test it as
   in D. Do not edit the subject task it came from.
4. **The structure of the film** (how many shots, their order and length, the camera's move in each) is read
   from the result's own cameras and markers, checked against the film's shot list. Check what the brief or
   the stills establish (the kettle is in frame in shot 3), never a particular the film happened to choose
   (the camera stands 1.4 m from it).
5. **The closing line**: nothing left in the scene that is not part of the film; the file opens and renders.
   "Added since the start" means nothing here, since everything is added: write this check for the whole-film
   case. There are no "must stay" errors, because the start has nothing to keep.

**So that a check can find its thing, the brief gives a short list of names.** A film built by someone else
has its own object names, and a check cannot tell which object is the kettle. The brief ends with a list of
what to call the things the checks must find (the kettle, its lid, the burner, the flame, each steam, the
camera of each shot): plain names chosen for the task, one line, no more than the checks need. This is the
one exception to "no names": it says what to call a thing, never how to make it. A check may pick an object
by name only when the name is on that list, and a result that does not use the names fails those checks,
which the brief says.

**A thing with no check is not left out quietly.** Every line of `checks_wanted.md` ends as one of: a check;
part of another check (say which); or unscored, with the reason, in `known_gaps.md`. "No subject task covered
it" is not a reason. Unscored is for a thing no measure can read fairly yet, and the hand-over says how much
of the brief that is.

**The brief, the stills and the checks.**
- *The brief:* it is not the script the film started from. That script is the first part; the rest is
  everything the person added while the film was made and while its tasks were written. In order:
  1. the film's script as the person gave it (`Brief.md`);
  2. for each subject that has a subject task, the settled wording of that task: its sentences on what is
     wanted and what to rule out, in the person's words. Leave out the sentences that describe the start
     (what was wrong or missing there) and the keep list, since a whole film has no start to correct;
  3. for every other subject, what the person directed during the film: their `user.direction` rows on it and
     the wording of the verdict that accepted it, said once each, in their words;
  4. the order and length of the shots.

  It is long; do not shorten the subject paragraphs, they were already cut to the least they can say. Where
  a later direction overrode the script, the direction stands and the script's sentence is taken out. Readers
  check it as in B, and the person sees it at the top of the next page they get, as "this is what the other AI
  will be given for the whole film", with no question attached.
- *The stills:* one still for each shot, rendered from the reference scene at the film's own size, in
  `<task>/inputs/`, named in order. List them under `"inputs"` in `task.json`: the tools hand them to the
  solver as `reference/<name>`. **Which frame:** for each shot, list the things the checks read in it, render
  a sheet of its frames (every tenth, say), and take the frame in which the most of those things can be seen
  at once and at their plainest (the steam at full strength, not as it starts; the flame lit). Not the middle
  frame by habit. Add a second still of a shot only for a thing the first cannot show (a state before and
  after: the flame lit and the flame out), and never more than three for one shot: a row of stills is a
  video. Record the frame chosen and what it shows in `inputs/frames.md`. The blind reader's list is the test
  that the choice worked.
- *Checks:* every check whose thing the brief says or a still shows. Readers match the list to the brief and
  the stills (B, step 2).

**What changes in the phases.** B is the brief, the stills and the blind readers. C is the largest part: the
list, the search of the existing tasks, the rework, the new checks, proving each on the empty start and the
reference, and building the rows. D class 1 is the person's rows, as above; there is nothing for class 2. **Class 4 is where most of the testing is**, since a whole film
can be right in far more ways than one subject can: blind builds by other methods and every solver result get
the viewers' sweep, thing by thing, and a check that says "not met" on a film that plainly has its thing is
too tight and is repaired here. E and F are unchanged. A whole film takes a solver longer: set
`"script_seconds"` in `task.json` (the time its script may run) and give `T solve` a longer `--limit`.

**With the pictures first, then without.** The task is written, proved and handed over with its stills. When
its solver runs (E) show it is hard with them, the same task is run again with the stills taken away, to see
whether it is then still hard or cannot be done: `T solve <task> --without-pictures`, and for container runs a
second export, `T harbor <task> --out <other dir> --without-pictures`. The brief and the start do not change;
the solver gets the brief alone and is not told pictures exist.

**The checks are not the same set without the pictures.** With only the words, many more films are right
answers, and a mark the person placed against the film's pictures would fail them. So `inputs_check/<task>.md`
says two things for every check: where its **thing** is (in the brief, in a still, or in both), and where its
**amount** is. An amount is in the brief only when the words give it: a fact, a count, a time, an order, a
place, or a size or colour the brief states in so many words. A mark the person set on a row of pictures (how
pale, how dark, how much of the flame is reddish, how hard an edge) is in the stills alone, even when the
brief names the thing. Then, for the run without pictures:

- a check whose thing and amount are both in the brief counts as it is;
- a check whose thing is in the brief and whose amount is in the stills alone counts with its **working mark**
  (section 4), not the person's: anything on the right side of midway between the start and the film fits the
  words;
- a check whose thing is in a still alone does not count.

In `runs_inputs.md` give each run its score on all the checks and its score on this set. For a run without
pictures only the second is a score; the first shows what the missing pictures cost. The tool does not make
this set yet: work the second figure out from the run's readings and say so. Do not edit the brief to make up
for the stills between the two sets of runs: that is a different task. _(note 50)_

**Pass marks: the person sets them on rows, as in any task.** A whole film has many things with an amount
(how shiny the kettle is, how much of the frame the window takes, how dark the room is). Their marks come from
the person's answers on ladders, made and shown exactly as sections 2 and 4, C step 8 and D class 1 say: for
each such check, versions of the reference film with only that thing changed, from a plainly wrong end to the
film in steps that get smaller toward the film; viewers must be able to put neighbouring steps in order before the person sees the
row; one cut-off question per row in plain words; "all of them" extends the row. Nothing about that is
different here. What is different is how many rows there are, so:

- *Show the thing, not the film.* A row for the kettle's surface is a still of the shot that shows it best,
  cropped to the kettle, not five shots of film. Use a clip only for a thing that exists over time.
- *One page for the whole film, in sections by part* (the room and its light; the kettle and hob; the props;
  each shot's framing), rows in the order the film shows them, so the person answers everything in one sitting.
  The page waits until every part's rows are ready (part 2, "As few pages as there can be").
- *One row for a kind, where the things are judged the same way.* Several checks often ask one question of
  different things: is this surface the colour the brief names (the tiles, the counter, the cupboards, the
  mug). Make one row from the one or two of them most seen in the film, in a reading all of them share (how
  far the colour is from the film's, how much lighter or darker), and use the person's answer for each check
  of the kind, saying in `selftest/ladders/<check>/carried.json` which row it came from. A thing of the kind gets its own row only
  when viewers looking at its steps cannot order them with the shared reading, or the person says at the row
  that one of the things matters differently. _(note 52)_
- *Three kinds of check need no row of their own.* Say which in `task.json`, per check:
  - `"mark": "fact"`: a fact of the film with no amount (five shots, in this order; the camera does not move
    in shot 3). It is tested like an error instead: a copy of the reference with that one fact broken must
    fail it (`selftest/keep/<check>/grade`).
  - `"mark_from": "<task folder>/<check>"`: a check that began from a subject task whose row the person
    already answered. Their answer carries over only if the mark still sits where they put it: read this
    task's version of the measure on the two steps either side of their cut-off (from that task's ladder),
    set the mark between those readings, and record them in `selftest/ladders/<check>/carried.json`. If the
    steps can no longer be read or built, or the reworked measure does not put them in the same order, the
    check gets its own row.
  - the closing-line errors, as in any task.
- Until a row is answered the check has its working mark (section 4), and `T ready` says so.

**Weights.** A check that began from a subject task keeps the weight the person gave it there. The fact checks
are +7 until hand-over;
the person is asked about them on the one page of G, in words ("every shot is there, in order").
