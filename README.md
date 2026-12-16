# Accelerate Bench project website

Static project page for **Accelerate Bench: Evaluating Agents for Application-Level Program Optimization**.

Site: https://acceleratebench.com/

This repository hosts the website. [Benchmark code](https://github.com/AdAstraAbyssoque/accelerate-bench) is available on GitHub; [versioned task packages and access requests](https://huggingface.co/datasets/AdAstraAbyssoque/accelerate-bench) are on Hugging Face, and all 32 tasks (`@v1.1-rc2`) are public on [Harbor Hub](https://hub.harborframework.com/datasets/accelerate-bench/accelerate-bench).

## Preview and deploy

Run `python3 -m http.server 8765 --directory dist` and open http://127.0.0.1:8765/.
After updating results, task metadata, FAQ entries (`scripts/faq.json`) or task descriptions (`scripts/task-pages-copy.json`), regenerate the committed homepage, task pages, Chinese page, llms.txt and sitemap with `node scripts/render_static.mjs`. Run `python3 scripts/verify.py` before committing. GitHub Actions deploys `dist/` on pushes to `main`.

The Chinese page and English llms.txt read the release excerpts in `scripts/messaging.md`. Sync those sections verbatim from the project messaging document. Review Chinese interface translations and source fields in `scripts/zh-ui-strings.md`. To also compare the generated copy with the upstream document, run `python3 scripts/verify.py --messaging /path/to/messaging.md`.

## Content and provenance

`dist/assets/results.json` holds the rounded benchmark v1.1 leaderboard and per-task rewards for all **22 coding agents** across **32 tasks**: the 16 frozen paper Table 1 agents (manuscript of November 16, 2026; 512 single-run outcomes) plus 6 post-paper additions (`GPT-6.3 Astra` at 1 run per task, and 5 models marked `‡` — `Gemini-4-Neon`, `DeepSeek-V4.1-Flash-1214`, `MiniMax-M4`, `GLM-5.4`, and `Hy4-Flash` — evaluated over 3 independent runs per task, 96 trials each), all scored under pinned physical-core EPYC 9K84 verification. `scripts/build_results_v11.py` rebuilds the 16-agent paper Table 1 baseline from the frozen snapshot (`v11-round1-unified-20261116`), on top of which verified post-paper additions are maintained; areas, illustrations and authors keep their published values. Gemini-3.8-Flash is not listed because its v1.1 runs are not yet complete. On Graph sparsification, PRESTO and VPIC the provider's safety system stopped the Claude Opus 5.5 run; as in the paper, these runs count as failures with zero reward (`stopped_tasks` and `stopped_agents` in the JSON). Task versions and resource limits come from the `task.toml` files of the released v1.1 packages (`scripts/task-metadata-v11.json`). Null per-task rewards indicate failed correctness. Do not recompute main-table aggregates from the rounded per-task table. The 480-run analysis cohort is separate and uses benchmark v1.0.

DeepSeek-V4.1-Flash-1017 (paper Table 1) and DeepSeek-V4.1-Flash-1214 (post-paper 3-run addition) identify distinct model versions evaluated on benchmark v1.1; the historical `deepseek-v4.1-flash-expires-on-0910` deployment belongs to v1.0. Benchmark versions are never combined.

The task illustrations and control layout build on the authors' earlier SciAccel website. The paper/results/findings structure also references ExplorationBench (https://explorationbench.com/). The Tencent Hy wordmark comes from the Hy-MT2 paper source (https://arxiv.org/abs/2605.22064) and remains its owner's mark. Font licenses are supplied in `dist/assets/fonts/`.

The benchmark v1.1 preprint is available as [arXiv:2611.20882](https://arxiv.org/abs/2611.20882). The website also serves a PDF copy and the reported results.

## License

Original website code is Apache-2.0; see LICENSE and LICENSING.md. Third-party assets retain their own notices. The manuscript and LaTeX template are separate.
