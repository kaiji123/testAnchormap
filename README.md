# AnchorMap audit · 28 December 2026

**Verdict.** AnchorMap is a strong default for 2-D exploration when both local overlap and broad distance order matter. The evidence against default UMAP and openTSNE is convincing on those two targets. The case for choosing it over MERIDIAN is much weaker. Reading a specific nearest group from the map is risky even when the overall score is excellent.

[**Download the six-page PDF report**](output/pdf/AnchorMap-audit.pdf) · [Interactive explorer](Explorer.html) · [Paired comparisons](results/paired.csv) · [Independent results](results/summary.csv) · [Reproduction guide](REPRODUCE.md)

The [project page](https://jacobgil.github.io/anchormap/) and the [pinned repository snapshot](https://github.com/jacobgil/anchormap/tree/3739f4a4a420c603f40defa75b276526e3e6fa11) are the subjects of this audit. Sections 1–3 examine the authors' data. Sections 4–5 use fresh CPU fits. All model comparisons below refer to the tested versions and settings.

To use the interactive explorer, download the HTML file and open it locally in a browser. It contains the maps, scores and ranking controls.

## 1. What can be reproduced?

I read all 2,519 rows of the [score file](upstream/bench/results/scores.csv), checked for duplicate keys and recomputed descending midranks within each dataset and score. I averaged each metric over its valid datasets before averaging the seven ranks. Lower ranks are better.

| Evidence | Coverage | What it establishes |
|---|---|---|
| CSV and [benchmark script](upstream/bench/ranks180.py) | 14 methods, 179 complete datasets | AnchorMap 3.2905, NCVis+ 4.6134, DREAMS 5.3070. AnchorMap first globally, second locally. |
| CSV aligned to the website | 14 methods, 178 datasets | Removing nx_stl10 in addition to the missing UMATO run on d2_img_pathmnist reproduces every shared mean, all 98 values within 1e−14. I found the second omission by testing all 179 possibilities. |
| [Website data](upstream/docs/results.json) | 15 methods, 178 datasets | Averaging the supplied metric ranks reproduces the page's overall, local and global ranks for all 15 methods. AnchorMap leads overall 3.7415 to MERIDIAN's 3.9470, and globally 3.4118 to 3.7181. Local ranks favour openTSNE 3.7978 over AnchorMap 3.9888. |

The CSV, [export script](upstream/bench/export_scores.py) and [installation instructions](upstream/bench/competitors.sh) omit MERIDIAN. There is a wrapper for it in the runner. The site's aggregates are internally consistent, but they cannot recover the missing dataset-level effect sizes. A paired uncertainty interval for the **15-method overall lead** would require those rows. This audit did not fit 15 methods on 180 datasets.

**An error that actually understates AnchorMap's performance.** The page credits MERIDIAN with 106 class-centre wins. Only 134 datasets have valid centre scores. The page gives AnchorMap 72 win credits. The correct complement is 62. The published 106 equals 178 minus 72, counting all 44 missing scores against AnchorMap. Adding one method worsens each existing rank by 1 for a loss and ½ for a tie. Multiplying the change in AnchorMap's mean rank by each metric's valid count independently gives the same 62 and recovers the other six comparisons. These are tie-adjusted credits, not necessarily strict wins.

## 2. How large is the benefit?

| Measure | AnchorMap mean | MERIDIAN mean | AnchorMap win credits | MERIDIAN win credits |
|---|---:|---:|---:|---:|
| LCMC at 10 | .44992 | .44935 | 91 | 87 |
| Recall at 10 | .43707 | .43498 | 107 | 71 |
| Trustworthiness | .95628 | .95555 | 110 | 68 |
| Continuity | .95263 | .95418 | 78 | 100 |
| Distance Spearman ρ | .77562 | .76995 | 85.5 | 92.5 |
| Graph-distance ρ (DEMaP) | .74202 | .73210 | 123 | 55 |
| Class-centre ρ | .84355 | .83458 | 72 | 62 |

The site's two plotted **mean scores** put AnchorMap ahead of all 14 rivals. The advantage over MERIDIAN is .000565 in LCMC and .005665 in distance ρ. On the 107 complete datasets from the later batch, MERIDIAN leads LCMC by .000692 while AnchorMap leads distance ρ by .004158. An advantage in the plotted averages establishes a result for these default configurations. A claim about the full attainable frontier would require comparing settings across methods under comparable tuning budgets.

* The seven-metric win survives removing any single metric and removing both overlap metrics together. LCMC and recall rank almost identically across dataset-method pairs (r = .983). They use different sample sizes on large datasets. Both emphasise the same neighbourhood scale.
* If only the two plotted metrics are used and **ranks** are averaged, MERIDIAN leads narrowly, 2.334 vs 2.371. The choice between averaging scores and averaging ranks changes the winner. Removing DEMaP alone reduces AnchorMap's seven-score rank lead from .205 to .097.
* For MERIDIAN, a two-sided paired sign test over datasets gives the strongest evidence for DEMaP and trustworthiness. Maximum p-values over tie counts consistent with the credits are .0000027 and .0143 respectively after multiplying by seven. The trustworthiness gap is still only .00073. These tests describe direction, assume independent datasets, and do not test the mean score or overall rank. Related datasets weaken that assumption.
* Among the 13 rivals with raw scores, only DREAMS beats or matches AnchorMap on both plotted axes with one strict improvement, on Möbius and Klein. AnchorMap is undominated on 176/178 tasks and best on both axes at once on 47. The missing MERIDIAN rows could reduce both counts.

### Direct checks against established baselines

Differences below are AnchorMap minus the other method on the same 178 datasets. Brackets show percentile intervals from 20,000 paired dataset bootstraps. Wins count strictly higher scores.

| Baseline | Distance ρ difference [95%] | ρ wins | Recall at 10 difference [95%] | Recall wins |
|---|---:|---:|---:|---:|
| openTSNE | +.274 [.252, .296] | 177 | +.011 [.006, .016] | 99 |
| UMAP | +.298 [.270, .327] | 174 | +.133 [.126, .140] | 178 |
| NCVis+ | +.035 [.018, .054] | 80 | +.044 [.039, .050] | 168 |
| PCA | +.085 [.065, .106] | 125 | +.326 [.306, .346] | 176 |

NCVis+ wins distance ρ more often, yet its larger losses give AnchorMap the better mean. The median paired difference is −.003. openTSNE wins trustworthiness 116 times with three ties. UMAP wins continuity 146 times. The intervals reflect dataset mix only. They assume exchangeable datasets and omit seed variation, model selection and multiple-comparison adjustments.

The [data loader](upstream/bench/data.py) maps both mfeat and nx_mfactors to the same OpenML dataset, version and preprocessing. Their PCA rows match exactly. Dropping the second barely changes the 14-method ranks on the aligned sample (3.296 vs 4.610 for NCVis+). The loader also documents development splits and previous design decisions. This is a useful comparative benchmark with repeated sources and development history. Treating all 180 names as independent, unseen tests would overstate the evidence.

## 3. Can you tell which group is closest?

I checked every starting group in all 15 datasets in the [interactive group's source file](upstream/docs/why/pairs.json). I used Euclidean distances between the published group means and treated tied true minima as correct. True distances are rounded to four decimals and displayed centroids to one decimal. The [full results](results/gallery.csv) include each nearest neighbour and every within-hub pair comparison, omitting tied pairs.

| Method | Correct nearest group, pooled | Mean nearest accuracy, equal dataset weight | Mean ordering accuracy, equal dataset weight |
|---|---:|---:|---:|
| AnchorMap | 101/174 | 65.6% | 86.9% |
| NCVis+ | 102/174 | 66.0% | 86.6% |
| PCA | 92/174 | 61.8% | 88.7% |
| t-SNE | 79/174 | 49.5% | 76.3% |
| UMAP | 82/174 | 53.0% | 74.7% |

In the nested-cluster demo, AnchorMap's centre ρ is .946 and it gets 90% of relative comparisons right. It preserves the closest group for only **8 of 24** groups. On COIL-20, object 7 looks closest to object 10. Object 2 is actually nearest, and object 10 is 63% farther away in the input. This is why a high rank correlation alone is insufficient for a particular decision. The gallery is a selected sample, and small differences between methods here should carry little weight.

The supplementary [group file](upstream/docs/why/groups.json) gives 58.0% mean nearest accuracy on 130 datasets for AnchorMap and 57.3% for PCA. Its version is unclear, so I kept it separate. The website JSON also includes k-means adjusted Rand index on 162 datasets. AnchorMap ranks 11th by mean (.295 vs .333 for t-SNE and .339 for UMAP). This is a different task, useful if the intended goal is recovering labels by clustering.

## 4. Fresh CPU tests

I computed 260 two-dimensional maps on four real and six synthetic cases. The ten cases were chosen to expose different behaviours. Five mapper seeds per stochastic configuration were averaged within each dataset. Full PCA ran once. Scikit-learn t-SNE happened to give identical maps at all five seeds on every case. The [per-seed results](results/trials.csv) use all unordered pairs, average ranks for tied distances, and exact neighbourhoods. Stress is relative RMS distance error after fitting a single scale, so lower is better.

| Method | Recall 5 | Recall 10 | Recall 50 | Trust | Continuity | Distance ρ | Stress ↓ |
|---|---:|---:|---:|---:|---:|---:|---:|
| AnchorMap | .605 | .596 | .655 | .948 | .952 | .826 | .291 |
| MERIDIAN | .594 | .601 | .672 | .949 | .953 | .790 | .284 |
| scikit-learn t-SNE | .595 | .597 | .667 | .954 | .950 | .680 | .335 |
| PCA | .300 | .352 | .562 | .892 | .941 | .809 | .243 |
| AnchorMap global preset | .598 | .590 | .654 | .945 | .952 | .837 | .290 |
| AnchorMap global and cluster weights zero | .614 | .604 | .645 | .954 | .947 | .695 | .311 |

**The nearest rival was essentially tied on the four real cases.** On Digits, Wine, Breast Cancer and Iris, mean distance ρ was .8277 for AnchorMap and .8283 for MERIDIAN. Recall at ten was .6130 and .6129. Across all ten cases, AnchorMap won recall at five on nine, recall at ten on three and distance ρ on six. Removing the Swiss roll and pure noise post hoc reduces its mean distance advantage from .0357 to .0012. This sensitivity matters because noise has no true clusters and a folded surface has two defensible distance targets.

AnchorMap beat scikit-learn t-SNE on ambient ρ on all ten cases. PCA had lower stress than AnchorMap on nine. A perfectly flat 2-D signal rotated into 24 dimensions is a useful control. PCA preserved every top-ten neighbour, while AnchorMap preserved 89.8% despite ρ = .998. On Digits, AnchorMap's ρ ranged from .588 to .652 across seeds. All ten same-seed repeats were bitwise identical on this machine with four threads.

Disabling both global weights lowered distance ρ in all ten cases and raised recall at ten in eight. This supports a real trade-off. The software also changes the optimiser schedule when the weight is zero, so this intervention cannot isolate the anchor force alone. The website's [ablation table](upstream/docs/why/ablation.json) reports ranks of 2.74 with anchors and 9.45 without, whereas its prose gives 2.2 and 8.5. The direction agrees.

**Limits.** This Mac had no CUDA device or FAISS package available. I built AnchorMap 0.3.0's native CPU code and used its exact SciPy k-d tree for all fresh fits, extending that path above ten features. The three-feature surfaces use the normal CPU search algorithm. Floating-point ties can differ from FAISS. MERIDIAN is the [cited 0.7.0 release](https://github.com/openevidence/meridian/tree/v0.7.0) on CPU. The fresh t-SNE baseline is scikit-learn, distinct from the site's openTSNE pipeline. UMAP and NCVis+ comparisons use published data only. There was no parameter search.

## 5. A repeatable failure to unfold a sparse Swiss roll

On the authors' 20,000-point Swiss roll, I obtained .371 for ambient distance ρ against their .372, and .999 for correlation with exact distances along the clean sheet. For the S-curve the corresponding ambient scores were .904 and .905. On a separate clean 1,000-point roll, mean sheet ρ was .382 for AnchorMap, .747 for MERIDIAN and .913 for scikit-learn t-SNE. This led to a controlled follow-up.

I generated five 20,000-point rolls with noise .05 and used nested prefixes within each draw. The mapper seed remained zero. I scored about 200,000 fixed pairs per fit both against 3-D straight lines and against the known unrolled coordinates. For curve parameter t, arc length is (t√(1+t²) + asinh(t))/2. The other coordinate is the clean height. These are analytic distances, independent of the benchmark's estimated graph.

| Points | Ambient ρ | Sheet ρ | Sheet ρ range | 10-NN recall |
|---:|---:|---:|---:|---:|
| 1,000 | .829 | .394 | .365–.418 | .835 |
| 2,000 | .831 | .419 | .397–.431 | .848 |
| 2,500 | .556 | .771 | .427–.999 | .873 |
| 3,000 | .367 | .999 | .999–1.000 | .891 |
| 5,000 | .370 | .999 | .999–.999 | .893 |
| 20,000 | .369 | .999 | .999–.999 | .885 |

The [CPU implementation](upstream/anchormap/_cpu.py#L158-L172) changes its target when graph distances fit a plane sufficiently well. The recorded sheet weight was zero for all five 2,000-point fits, one for three of five at 2,500, and one for all five at 3,000. The switch is consequential. A map that preserves the rolled shape in space can score well on straight-line distance while failing to unfold the sheet. The transition depends on this generator and sampling density. It is not a universal sample-size threshold. See the [sweep](results/roll.csv) and [threshold diagnostics](results/threshold.csv).

## 6. Reproducibility and speed

* The [runner](upstream/bench/run.py#L43-L94) passes random_state=None to UMAP and no seed to TriMap. It applies PCA to 50 dimensions before openTSNE and DREAMS for wider inputs. AnchorMap has its own internal preprocessing. These can be reasonable workflow choices. The blanket description of identical defaults and seed zero is inaccurate. The effect of those choices is unmeasured.
* The [scorer](upstream/bench/score_final.py) uses double argsort for Spearman instead of average ranks for ties. It excludes unreachable pairs from graph distances. With disconnected groups a high DEMaP may therefore say little about the gaps between them. The advertised two million pairs is a cap per subsample, with replacement. Small datasets use fewer. These issues do not establish which method benefits.
* The [timing CSV](upstream/bench/results/timing_warm.csv) supports the reported medians, .2695 s GPU and 2.3275 s CPU for AnchorMap, versus .3355 s for cuML UMAP and 1.902 s for CPU NCVis+. All 100 shared timing entries match the site. [Timing code](upstream/bench/timing.py) takes the minimum of two warm runs when the cold fit takes under 20 seconds, otherwise one. All 20 AnchorMap timings use best-of-two. That differs from presenting every number as the second fit. Speed ratios across hardware, unequal threads and mixed repetition counts need care.
* The [GPU code](upstream/anchormap/_gpu_setup.py#L22-L123) does all-pairs neighbour search in chunks up to 200,000 points. Chunking reduces memory, but the pair count grows quadratically in that regime. The larger-input path assigns points to roughly 4√n centres. Those operations contradict a literal linear cost for every step. Three timings on a Gaussian mixture can show practical speed on that workload. They cannot establish linear complexity.
* A fresh 3-D Digits fit returned finite coordinates with distance ρ .709. I did not establish comparative 3-D quality, CPU/GPU agreement within .01 over the full suite, GPU memory, or million-point timings. No local timing is offered as a hardware comparison.

**Recommendation.** Use AnchorMap as a serious candidate. Compare it with MERIDIAN on representative data, record multiple seeds, and verify any scientifically important neighbour or group relationship in the original space. If the goal is to recover a continuous surface, check intrinsic distances explicitly and repeat after subsampling.
