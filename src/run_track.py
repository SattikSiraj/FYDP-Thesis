"""Run one track of experiment peer-mtl-v3 (plan locked 3f861ee19d65).

    python src/run_track.py esm8m          # Track A
    python src/run_track.py esm35m         # Track B

Resumable: a condition whose runs/<name>.json already exists is skipped, so the
script can be stopped and restarted without losing work.
"""

import hashlib
import json
import sys
import time
import traceback
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
NB = ROOT / "notebooks" / "01_preliminary_esm2_8m_35m_lora.ipynb"
RUNS = ROOT / "runs"
CENTERS = ["beta_lactamase", "fold", "sub", "bin"]
AUX_SETS = [(), ("cont",), ("ssp",), ("cont", "ssp")]
SEEDS = [0, 1, 2]


def load_notebook_defs():
    """Execute the notebook's definition cells (everything before the smoke test)."""
    nb = json.loads(NB.read_text(encoding="utf-8"))
    ns = {"__name__": "__main__"}
    n = 0
    for cell in nb["cells"]:
        if cell["cell_type"] != "code":
            continue
        n += 1
        if n > 10:                      # cells 1-10 are definitions
            break
        exec(compile("".join(cell["source"]), f"nbcell{n}", "exec"), ns)
    return ns


def main(encoder):
    ns = load_notebook_defs()
    Cfg, train = ns["Cfg"], ns["train"]
    RUNS.mkdir(exist_ok=True)

    todo = [(c, a, s) for c in CENTERS for a in AUX_SETS for s in SEEDS]
    print(f"track {encoder}: {len(todo)} runs", flush=True)
    t_start = time.time()

    for i, (center, aux, seed) in enumerate(todo, 1):
        cfg = Cfg(center=center, aux=aux, encoder=encoder, seed=seed)
        out = RUNS / f"{cfg.name}.json"
        if out.exists():
            print(f"[{i}/{len(todo)}] skip {cfg.name}", flush=True)
            continue

        print(f"[{i}/{len(todo)}] {cfg.name}  "
              f"(elapsed {(time.time() - t_start) / 3600:.1f} h)", flush=True)
        try:
            res, model = train(cfg, verbose=True)
        except Exception:
            traceback.print_exc()
            (RUNS / f"{cfg.name}.FAILED.txt").write_text(traceback.format_exc())
            continue

        # import_runs.py format: run_id, condition, seed, status, metrics
        metrics = {f"center/{k}": v for k, v in
                   (("val_metric", res["best_val"]), ("test_metric", res["test"]))}
        if res.get("aux_cont_prec_at_L5") is not None:
            metrics["aux/cont_prec_at_L5"] = res["aux_cont_prec_at_L5"]
        payload = dict(
            run_id=cfg.name,
            condition=f"{encoder}-{'-'.join(aux) if aux else 'single'}",
            seed=seed, status="finished", metrics=metrics,
            config_sha256=hashlib.sha256(
                json.dumps(dict(center=center, aux=list(aux), encoder=encoder, seed=seed,
                                lam=cfg.lam, batch=cfg.batch_size, lr=cfg.lr,
                                epochs=cfg.epochs), sort_keys=True).encode()).hexdigest(),
            detail=res)
        out.write_text(json.dumps(payload, indent=2))

        del model
        import torch
        if torch.cuda.is_available():
            torch.cuda.empty_cache()

    print(f"track {encoder} done in {(time.time() - t_start) / 3600:.1f} h", flush=True)


if __name__ == "__main__":
    if len(sys.argv) != 2 or sys.argv[1] not in ("esm8m", "esm35m"):
        raise SystemExit("usage: run_track.py {esm8m|esm35m}")
    main(sys.argv[1])
