# Run GENESIS-10 on this Windows computer

## 1. Open the lab

Keep the laptop plugged in and prevent sleep. Close other large applications. Reserve about 90 minutes and at least 1 GB of free disk for the study. The notebook uses this checkout’s local Qwen weights, CPU and existing Python 3.13 installation. Colab would require uploading the project, dependencies and weights.

In File Explorer open the EvoMind folder containing this file. Double-click **Start-GENESIS-10.cmd**. Leave the console open. If the browser does not open, copy the localhost URL printed in that console into Edge. Keep the token private. Open **GENESIS-10.ipynb** from the left sidebar if needed. Select Python 3 (ipykernel).

Alternatively, in PowerShell from the project root run

```powershell
.\Start-GENESIS-10.cmd
```

## 2. Learn the task and check your setup

Select the top cell and press **Shift+Enter** to run it and move down. Repeat one cell at a time. The checks verify the parent and model files, then show two copies of the same practice job. One still needs placement. The other has a confirmation. Read the printed feedback for both possible actions.

The experiment runs in a separate Python process. Jupyter is under runs/jupyter10. Training uses C:\Python313\python.exe and the preinstalled runs/qwen-deps. No model download is required. Leave the notebook at the project root.

## 3. Train your branch

In the development cell replace the empty string with TRAIN and run that cell once. Restore the empty string after the cell finishes. Do not use Run All with edited switches. The notebook runs the unit suite, checks files, loads GENESIS-06 epoch three and scores it on development jobs. Training then writes epoch1.pt through epoch3.pt in runs/GENESIS-10 and compares all three. These are final MLP weights. Keep them together with the original model and study records.

Expect long quiet intervals during CPU inference. A busy kernel shows [*]. Watch the latest development.log in runs/autoresearch for progress. Epoch files can appear well before development ends. Wait for the review prompt. Do not close the server or start another run.

## 4. Review and freeze the decision

Run the review cell. Look for the cost of stopping too early. A correct stop is useful only when the job is actually finished. Compare completed jobs out of eight, acknowledgements out of two and premature responses. Read the practice log. Positive and negative feedback apply to the generated response on each of twelve practice turns. The auxiliary loss adjusts its first token only. A wrong destination with the correct opening relies on supervised training for correction.

The selection rule is fixed before scoring. Highest completions plus stops minus premature replies wins. Ties favor completions, efficient cases, fewer calls and then earlier epochs. The parent is a reference. If results look suspicious, inspect the saved prompts and calls before proceeding. Do not hand-pick an epoch or modify choices. New hypotheses require a new study ID.

## 5. Evaluate once

When satisfied, set the evaluation switch to EVALUATE and run its cell once. This commits only research/GENESIS-10-choices.json locally and runs the parent and selected epoch on fresh jobs. No push. The following cell reads the audited results. Keep these protected cases out of future lessons. Even a scientific failure is a valid result.

## 6. Save and verify

The last optional cell uses ARCHIVE. It copies the audited result into research, marks only this study archived in the registry, commits those two files locally and replays the logged actions. This closes GENESIS-10 to further training in the runner. It never promotes a checkpoint. Save your own interpretation separately. Reset switches to empty strings before saving. Shut down the kernel and press Ctrl+C in the server console to stop Jupyter.

## Recovery

- If a model hash check fails, stop. Check the files against research/GENESIS-06-choices.json and research/GENESIS-04-candidate.json. Do not substitute another branch.
- A dirty Python source or configuration file blocks AutoResearch. Inspect git status and preserve your changes. Avoid editing code during a run.
- If the browser disconnects, reconnect to the same kernel. Check the newest runs/autoresearch folder and manifest.json before retrying. A kernel interrupt may leave an external Python process running. Do not start a duplicate.
- If development completed, restart with setup and review only. If interrupted before choices exist, preserve the incomplete run and check the logs before retrying with identical code. The runner can repeat training from the parent. It does not resume mid-epoch.
- If evaluation completed, use its evidence folder in the results cell. Do not rerun protected cases to improve scores. If archive verification failed after the commit, run `C:\Python313\python.exe -m autoresearch verify GENESIS-10 --replay` from the project root and inspect the first failure.
- To rebuild only the notebook environment if missing, from PowerShell in this folder run `C:\Python313\python.exe -m venv runs\jupyter10` and then `.\runs\jupyter10\Scripts\python.exe -m pip install jupyterlab ipykernel`. This repair requires internet access. Never install these into runs/qwen-deps.
