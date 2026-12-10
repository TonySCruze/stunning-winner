# H4-P03 | Reproduce the combined disruption study

Run from the existing EvoMind repository on the original CPU environment with Python 3.13.2 and PyTorch 2.10.0+cu126. Keep the original directories intact. Use a fresh destination for each repeat. The 401–410 parents must remain under runs/P02. The 501–510 parents belong in the new destination. Both cohorts are excluded from Git. Use the original files to match the committed file hashes. Reserializing equivalent weights can change a file hash.

~~~powershell
python -m unittest discover -s tests -v
New-Item -ItemType Directory runs/repeat-P03
Copy-Item runs/P03/*-fixed.pt runs/repeat-P03/
python -m combined.prepare runs/repeat-P03
python -m combined.study runs/repeat-P03 dev
python -m combined.choose runs/repeat-P03 runs/repeat-P03/choices.json
python -m combined.study runs/repeat-P03 test
python -m combined.study runs/repeat-P03 verify
python -m combined.score runs/repeat-P03 runs/repeat-P03/results.json
python -m combined.audit runs/repeat-P03 runs/repeat-P03/results.json
~~~

The prepare command resumes fixed parents at 120-step boundaries or validates completed files. Without copied test parents it trains from scratch. Test reads the original committed choices, checks the parent hashes and features, and runs each chosen action first. Scoring repeats the entire selector fit and compares every decision, predicted value, weight and buffer with the committed lock. Verification reruns the selected arm on each test episode, checking scores and final tensor hashes. The audit compares all local episodes and parent hashes against the specified archive. For the original audit use the following command.

~~~powershell
python -m combined.audit runs/P03 research/H4-P03.json
~~~

Timing varies. Episode records include byte hashes of the source files, so line-ending normalization can also change metadata. Use one checkout per run. To compare scientific outputs across runs compare the combined, conditions, worlds, comparisons and passed fields and each arm's sha256, current and retained fields. Preserve any error logs and inspect them before resuming. Rerun an interrupted phase with the same folder and source. Completed episodes are validated and skipped. Partial episodes restart from their parent.
