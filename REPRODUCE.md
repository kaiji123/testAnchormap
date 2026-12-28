# Reproduction guide

Open [Explorer.html](Explorer.html) directly in a browser. It contains the rank aggregates and all 260 locally generated 2-D maps, with no external dependencies. The views scale each map uniformly for display. Scores use the original coordinates. The Node smoke test exercises the four ranking presets, every dataset and every seed using a substitute DOM and canvas. Actual browser rendering was not verified.

## Inputs and software

The upstream and meridian folders contain selected source files and their licences, downloaded from GitHub. They are partial snapshots, sufficient for this audit. [sources.json](sources.json) records the repositories, revisions and Git blob IDs. No upstream source text was changed. The Mac build places a compiled library alongside the original sources. The archive excludes compiled binaries and the machine-local Python environment.

The runs used macOS ARM64, Python 3.12.15, NumPy 2.5.5, SciPy 1.18.1, scikit-learn 1.9.1, PyTorch 2.15.0, Numba 0.68.1 and LLVM OpenMP. The existing workspace environment uses local cached Python packages. For a fresh install use a Python 3.12 virtual environment with those packages. Source env.sh from the project root to select .venv and set module paths and thread counts.

## Reanalyse without running any models

The following commands use the saved inputs and maps. Only the validation and scoring steps need scikit-learn. The last smoke test requires Node.js.

```sh
source env.sh
python audit.py > results/audit.txt
python gallery.py > results/gallery.txt
python score_trials.py anchor meridian tsne pca global off > results/scoring.log
python summarize.py > results/summary.txt
python validate.py > results/validation.txt
python explorer.py
node verify_explorer.cjs
```

[results/audit.txt](results/audit.txt) contains all sensitivity checks. In paired.csv positive values favour AnchorMap. Average-rank differences in audit.txt have the reverse sign because lower ranks win. The bootstrap draws multinomial dataset weights with a fixed seed. The two missing datasets are excluded before the paired tests. Cross-dataset rankings average the per-metric means, including centre order as one of seven equally weighted scores.

## Refit the models

The build script targets macOS with Apple Clang and Homebrew libomp. Override LIBOMP_PREFIX if necessary. The C++ loop uses the project's source. To reproduce using Linux and GCC with OpenMP, skip build.sh and let the included native loader compile on first use. CPU and library differences may change the embeddings. The following commands overwrite the generated data in maps and results. Run the analysis commands above afterward.

```sh
source env.sh
mkdir -p maps results
sh build.sh
python -u trials.py anchor pca tsne > results/runs.log
python -u trials.py meridian > results/meridian.log
python -u trials.py global off > results/variants.log
python checks.py > results/checks.txt
python roll_sweep.py > results/sweep.log
python roll_sweep.py --detail > results/threshold.log
```

[exact_cpu.py](exact_cpu.py) raises the dimensionality cutoff for the package's own exact cKDTree branch. It supplies a no-op FAISS thread setter when FAISS is absent. No approximate search is replaced. All inputs are small enough for exact search and all have more rows than the requested neighbours. The 3-D input shapes already select this branch at the default cutoff. Do not extrapolate these timings to the normal FAISS path.

[trials.py](trials.py) fixes the data and input order, then varies the mapping seed from 0 to 4. The real cases are unscaled Digits from the benchmark loader and column-standardised Wine, Breast Cancer and Iris from scikit-learn. The synthetic cases have 1,000 observations each, with a fixed generator. The PCA solver uses full SVD. The zero-weight variant sets global_weight and cluster_weight to zero. The separate repeat check reruns the default at seed zero.

[score_trials.py](score_trials.py) scores all unordered non-self pairs. Distance ranks use average ties. The neighbour calculations break exact ties by row order. Stress is ‖dX − a dY‖ / ‖dX‖ with a = (dX · dY)/(dY · dY). Trust and continuity use k = 10. Standard deviations in summary.csv are population standard deviations across seeds. Label metrics are omitted for fewer than three classes. The 3-D Digits fit and 20,000-point surface checks are separate from the 260-map experiment.

[roll_sweep.py](roll_sweep.py) compares nested samples for five independently generated datasets. It samples 200,000 pairs with replacement, removes self-pairs and uses the same indices for both distance targets. The detailed sweep repeats two sizes from the initial sweep so there are 50 unique (size, data seed) combinations across the 60 rows. These repeated sizes and the original Swiss roll check must not be counted as independent replications.

The saved logs are diagnostic. Model runs overlapped and some include compilation. They should not be used to benchmark speed.

## Regenerate the PDF report

The two Swiss roll illustrations are saved under maps as roll-example-2000.npz and roll-example-3000.npz. The optional command `python report_examples.py` recreates them after the native library is built and checks their scores against threshold.csv.

From the project root, run `source env.sh` and then `python make_report.py` with NumPy and PyMuPDF installed. The original build used PyMuPDF 2.2 with the Arial and Georgia regular and bold TTF files in the macOS supplemental fonts folder. Set REPORT_FONTS to a directory containing those files on other machines. The script writes output/pdf/AnchorMap-audit.pdf. The prose reports the audited snapshot, so review it before using the generator with new runs.
