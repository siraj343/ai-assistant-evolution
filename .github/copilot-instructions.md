# Commit-Based Day-Wise Learning Notes

When the user says **"Lesson Update"**, maintain the project textbook in
`NOTES/` using the following workflow.

## Evidence and Historical Accuracy

1. Inspect the current worktree, current-branch Git history since the last
   documented checkpoint, and current project README. The Git commit message
   and actual patch are the primary evidence; README progress and current code
   are supporting evidence.
2. For each meaningful commit, inspect the parent-to-commit diff and historical
   source at the relevant commit. Identify added, modified, renamed and deleted
   files. Never change branches, restore old files into the worktree, amend
   history, or describe current code as if it were historical code.
3. Treat each meaningful code, experiment, fix, documentation or configuration
   commit as a checkpoint. Group multiple checkpoints into the correct day;
   do not infer one day per commit. Map using the README progress and code
   chronology. Mark any uncertain or cross-day mapping explicitly.
4. Preserve historical mistakes and limitations, then explain later fixes in
   chronological order. Do not silently correct, invent code, fabricate
   outputs, or claim an experiment ran unless verified. Clearly label
   environment-dependent outputs as illustrative.
5. Inspect uncommitted changes as well as new commits. Explain uncommitted
   changes as **uncommitted** with no fabricated hash. Do not include secrets,
   `.env` values, ignored chat history, generated vector stores or other
   private/local data.

## Teaching Style

Write like a patient personal tutor, not like formal API documentation or a
Git report. The learner's goal is to understand the project deeply enough to
write the code independently.

1. Put the actual historical code first, split into small logical sections.
   Keep each section beside its explanation. Avoid commit hashes/messages in
   lesson files; keep any necessary checkpoint tracking in a separate
   maintenance file.
2. Explain technical terms in simple English before relying on them. For an
   API, client, response object, JSON, or asynchronous flow, first explain
   what it means in this code.
3. Explain each meaningful line and important keyword, variable, method,
   parameter and attribute: what goes in, what value comes out, why it is
   used, and where that value goes next. Do not explain blank lines or routine
   delimiters separately.
4. For nested expressions, show a simplified or representative value first,
   then walk through each attribute, key or index one level at a time. For
   conversions, show the value before and after. Label illustrative values
   and do not present them as a run result.
5. Use short diagrams, tables, request/response examples and iteration
   traces when they make the code easier to understand. Explain every loop
   iteration when that is important; show how function arguments enter and
   how results are used.
6. Keep notes focused on the actual code. Avoid repetitive summaries,
   unrelated theory, unnecessary exercises, formal introductions and
   statements about absent features unless they clarify a meaningful
   historical boundary. Do not mechanically repeat identical headings for
   simple lines.
7. Before finishing each file, check that a beginner can recreate the code,
   explain its important values and understand its execution path. Expand
   where that is not yet true; do not add length without teaching value.
8. Scale explanation depth to code complexity. Advanced topics such as
   streaming, RAG, embeddings, ChromaDB, persistent memory, MCP, asyncio,
   threading and tool routing need more than a summary paragraph. Explain
   required terms first, then trace each important line and the data moving
   through it. For a nested expression, separate every meaningful attribute,
   key, index, conversion and call; show representative input/result shapes,
   intermediate values, and where each value goes next.
9. For asynchronous and concurrent code, explain the coroutine, event loop,
   thread or process involved; show who schedules the work, where execution
   pauses, what waits, and how the result returns to the caller. For streaming,
   trace fragments as they accumulate. For loops and routers, show meaningful
   iterations or both branches. For retrieval and persistence, trace one
   query/document or save/load cycle with concrete illustrative values.
10. Before completing a lesson or review, audit every complex source line:
    can the learner explain its individual components and follow its inputs
    and outputs without guessing? Add only the missing walkthroughs; retain
    sections that already meet this standard, and do not expand simple code
    merely to make lessons uniform.

## Folder and File Organization

1. Create `NOTES/Day_XX/` for each documented day, using two-digit day
   numbers. Do not put a whole day's textbook into one Markdown file.
2. Each day folder must contain `README.md` with an overview and clickable
   links to that day's notes. Add only the concept, code explanation, execution,
   dry-run, revision or practice files that the actual lesson needs; do not
   force every day to have an identical file count.
3. Use meaningful numerically prefixed Markdown filenames to preserve reading
   order. Keep each historical source excerpt beside its detailed explanation
   so the reader does not need to switch files to follow the code.
4. Code-explanation notes must include the actual relevant historical source
   followed by a beginner-friendly, line-by-line explanation. Explain variables,
   functions, parameters, methods, conditions, loops, return values and
   important syntax; trace concrete values through execution.
5. Maintain `NOTES/README.md` as the main index: roadmap and topics for all
   documented days, clickable day-folder links, progress and recommended
   reading order. Do not create future day folders before their lesson notes
   are ready.
6. Do not create folders for additional days until the user approves them when
   approval was requested. In particular, after an initial Day 01 quality
   check, wait for approval before generating Days 02 onward.

## Lesson Update Steps

1. Find the newest commit hash already documented in `NOTES/` and compare all
   later meaningful commits plus the current worktree against it.
2. Add only new checkpoints, avoiding duplicate hashes and explanations already
   present. If the lesson advances to a new day, create that day's folder and
   notes.
3. Update the day's README, `NOTES/README.md`, and the main project README
   progress/link as appropriate. Correct only directly related inaccuracies.
4. Follow the separate-commit workflow using local commits only: keep the
   textbook/instructions change separate from the main project README update.
   Never amend an existing commit, and do not stage unrelated work. Inspect
   the staged diff before committing and include the repository's Copilot
   co-author trailer unless the user says not to. Never push to a remote
   unless the user explicitly permits it.
