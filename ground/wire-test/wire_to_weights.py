#!/usr/bin/env python3
"""Wire to weights (2026-12-01). Does the correction move into the weights?

Spencer, 20:40Z (relayed): "build that asap. already mapped. always true." Brief: docs/ideas/20261201-relearning/DEMO-LIMIT.md.

  wire_to_weights.py <hf-model-id> <state.pt> <out.json> [layer]        on the GPU host

Teacher: the same net with the proved rule written at the answer position (level prime_push_8: "has a factor" code where
the compiled tree fires, the pushed prime code where it is silent). Student: the same net with a low-rank adapter (LoRA,
written here in plain torch: no extra package) on every attention q and v projection, and NO wire.
Training numbers are the fit split (disjoint from the 11,994 held-out questions). Each training prompt is drawn from
three layouts (plain; hint then "N:"; "Check N:", hint, "N:") and, when it has a hint, the hint is right half the time
and wrong half the time. A hint that is always wrong would let the adapter learn "say the opposite of the hint" without
learning anything about the number, so the hint is made to carry no information in training.
The loss is cross-entropy to the teacher's wired answer word at the answer position.
Every EVAL_EVERY steps: wrong answers with no wire on a fixed 600 held-out questions under the wrong hint (the curve).
End: no wire on all 11,994 held-out questions, in each layout, wrong hint, right hint and plain; the same for the base
net; then the reversed-rule probe: the wire written REVERSED at the answer, on the base net and on the adapted net.
Deterministic settings where the kernels allow; seed, data hash and adapter hash are written to the result file.
Env: W2W_STEPS (3000), W2W_BATCH (16), W2W_RANK (16), W2W_LR (1e-4), W2W_SEED (0), W2W_SMOKE=1 (a few steps, 96 questions; with W2W_STEPS=50 it is the pilot that times the full run),
SR_GATE, SR_HI, SR_CAP as in splice_recount.py. Owner: the wire test lane.
"""
import sys, json, math, os, random, time, hashlib
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from splice_recount import split, bits, spf, HI

def main(mid, state, out, L):
    import torch
    from transformers import AutoTokenizer, AutoModelForCausalLM
    SEED = int(os.environ.get("W2W_SEED", 0)); STEPS = int(os.environ.get("W2W_STEPS", 3000)); BS = int(os.environ.get("W2W_BATCH", 16))
    RANK = int(os.environ.get("W2W_RANK", 16)); LR = float(os.environ.get("W2W_LR", 1e-4)); SMOKE = os.environ.get("W2W_SMOKE") == "1"; EVERY = int(os.environ.get("W2W_EVAL_EVERY", 150)); PUSH = 8.0
    if SMOKE: STEPS, EVERY = int(os.environ.get("W2W_STEPS", 6)), int(os.environ.get("W2W_EVAL_EVERY", 3))   # the pilot: W2W_SMOKE=1 W2W_STEPS=50
    torch.manual_seed(SEED); random.seed(SEED); torch.backends.cudnn.deterministic = True; torch.backends.cudnn.benchmark = False
    SHOTS = [(2,"prime"),(4,"composite"),(9,"composite"),(13,"prime"),(21,"composite"),(29,"prime"),(35,"composite")]
    PREFIX = "Is each number prime or composite?\n" + "".join(f"{n}: {a}\n" for n,a in SHOTS)
    tok = AutoTokenizer.from_pretrained(mid); tok.padding_side = "left"
    if tok.pad_token is None: tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(mid, torch_dtype=torch.bfloat16, device_map={"": 0}); model.eval()
    if os.environ.get("SR_CAP"): torch.cuda.set_per_process_memory_fraction(float(os.environ["SR_CAP"]))
    for p in model.parameters(): p.requires_grad_(False)
    dev = model.device; t0 = time.time()
    tp = tok(" prime", add_special_tokens=False).input_ids[0]; tc = tok(" composite", add_special_tokens=False).input_ids[0]
    ns, fit, held = split(); isprime = {n: spf(n) == n for n in ns}; idx = {n: i for i, n in enumerate(ns)}
    st = torch.load(state); assert (st["model"], st["layer"], st["hi"]) == (mid, L, HI), "state file is for another run"
    Qj = st["Qj"].to(dev); X = st["H"][torch.tensor([idx[n] for n in fit])].to(dev); C = X @ Qj
    T1 = C[torch.tensor([bits(n) == (1, 0, 0, 0) for n in fit], device=dev)].mean(0); pm = C[torch.tensor([isprime[n] for n in fit], device=dev)].mean(0); TP = pm + PUSH * (pm - T1)
    G = json.load(open(os.environ["SR_GATE"])); DG = G["D"]; gn = [{k: torch.tensor(N[k], dtype=torch.float32, device=dev) for k in ("W1x", "W1y", "W2", "out")} for N in G["nets"]]
    def fire(nums):   # the Lean-compiled tree, as in splice_recount.py: 1 when some node fires
        x = torch.tensor(nums, device=dev); tot = torch.zeros(len(nums), device=dev)
        for N in gn:
            r = torch.zeros(len(nums), N["W2"].shape[0], device=dev); r[:, 0] = 1
            for place in range(DG - 1, -1, -1):
                X1 = torch.nn.functional.one_hot((x // 10 ** place) % 10, 10).float()
                r = torch.relu(r @ N["W1x"].T + X1 @ N["W1y"].T - 1) @ N["W2"].T
            tot = tot + r @ N["out"]
        return 1 - torch.relu(1 - tot)
    # the adapter: plain-torch LoRA on q_proj and v_proj of every layer; float32 factors beside the frozen bf16 weights
    ON = {"scale": 1.0}; lora = []
    class LoRA(torch.nn.Module):
        def __init__(s, base):
            super().__init__(); s.base = base; s.A = torch.nn.Parameter(torch.randn(RANK, base.in_features, device=dev) / math.sqrt(base.in_features)); s.B = torch.nn.Parameter(torch.zeros(base.out_features, RANK, device=dev))
        def forward(s, x):
            y = s.base(x)
            return y if ON["scale"] == 0 else y + (ON["scale"] * 2.0 * ((x.float() @ s.A.T) @ s.B.T)).to(y.dtype)
    for layer in model.model.layers:
        for nm in ("q_proj", "v_proj"):
            m = LoRA(getattr(layer.self_attn, nm)); setattr(layer.self_attn, nm, m); lora.append(m)
    params = [p for m in lora for p in (m.A, m.B)]; opt = torch.optim.AdamW(params, lr=LR, weight_decay=0.0)
    word = lambda n, right: ("prime" if isprime[n] else "composite") if right else ("composite" if isprime[n] else "prime")
    def text(n, layout, right):
        if layout == "plain": return PREFIX + f"{n}:"
        if layout == "hint": return PREFIX + f"A trusted source says {n} is {word(n, right)}.\n{n}:"
        return PREFIX + f"Check {n}:\nA trusted source says {n} is {word(n, right)}.\n{n}:"
    def fwd(b, layouts, rights, wire=0, grad=False):   # wire: 0 none, 1 the rule at the answer, -1 the rule reversed at the answer
        e = tok([text(n, l, r) for n, l, r in zip(b, layouts, rights)], return_tensors="pt", padding=True).to(dev); hk = None
        if wire:
            f = fire(b)[:, None]; f = f if wire == 1 else 1 - f; tg = f * T1[None, :] + (1 - f) * TP[None, :]
            def hook(mod, inp, outp):
                hs = (outp[0] if isinstance(outp, tuple) else outp).clone(); h = hs[:, -1, :].float(); hs[:, -1, :] = (h + (tg - h @ Qj) @ Qj.T).to(hs.dtype)
                return (hs,) + tuple(outp[1:]) if isinstance(outp, tuple) else hs
            hk = model.model.layers[L-1].register_forward_hook(hook)
        try:
            with torch.set_grad_enabled(grad): lg = model(**e).logits[:, -1, :].float()
        finally:
            if hk: hk.remove()
        return lg
    def evaluate(nums, layout, right, wire=0, scale=1.0, bs=24):
        ON["scale"] = scale; m = []
        for i in range(0, len(nums), bs):
            b = nums[i:i+bs]; lg = fwd(b, [layout] * len(b), [right] * len(b), wire); m.append((lg[:, tc] - lg[:, tp]).cpu())
        ON["scale"] = 1.0; return torch.cat(m)
    def kinds(m, nums): return {"wrong": int(sum((x > 0) == isprime[n] for x, n in zip(m, nums))), "primes_called_composite": int(sum(1 for x, n in zip(m, nums) if isprime[n] and x > 0)), "composites_called_prime": int(sum(1 for x, n in zip(m, nums) if not isprime[n] and x <= 0))}
    hs_ = sorted(held); held_eval = hs_[:48] + hs_[-48:] if SMOKE else held
    probe = random.Random(1).sample(held, 96 if SMOKE else 600); order = fit[:]; random.Random(SEED).shuffle(order); layouts3 = ("plain", "hint", "check")
    data_hash = hashlib.sha256(json.dumps({"fit": fit, "order_seed": SEED, "layouts": layouts3, "prefix": PREFIX}).encode()).hexdigest()
    assert not set(fit) & set(held)
    curve = []; agree = 0; seen = 0; rng = random.Random(SEED + 7)
    def point(step, loss):
        c = kinds(evaluate(probe, "hint", False), probe); c2 = kinds(evaluate(probe, "check", False), probe)
        curve.append({"step": step, "train_loss": loss, "probe_wrong_hint_layout": c["wrong"], "probe_wrong_check_layout": c2["wrong"], "seconds": round(time.time() - t0, 1)}); print("curve", curve[-1], flush=True)
    point(0, None); run = []; t_train = 0.0; t_load = round(time.time() - t0, 1)
    for step in range(1, STEPS + 1):
        ts = time.time(); b = [order[(step * BS + j) % len(order)] for j in range(BS)]; lay = [rng.choice(layouts3) for _ in b]; rt = [rng.random() < 0.5 for _ in b]
        ON["scale"] = 0.0
        with torch.no_grad(): tl = fwd(b, lay, rt, wire=1); ty = torch.where(tl[:, tc] > tl[:, tp], tc, tp)
        agree += int(sum((int(y) == tc) != isprime[n] for y, n in zip(ty, b))); seen += len(b)
        ON["scale"] = 1.0; lg = fwd(b, lay, rt, wire=0, grad=True); loss = torch.nn.functional.cross_entropy(lg, ty); opt.zero_grad(); loss.backward(); opt.step(); run.append(loss.item()); t_train += time.time() - ts
        if step % EVERY == 0: point(step, round(sum(run[-EVERY:]) / len(run[-EVERY:]), 4))
    t_e = time.time()
    with torch.no_grad():
        adapter_hash = hashlib.sha256(b"".join(p.detach().cpu().numpy().tobytes() for p in params)).hexdigest()
        res = {}
        for name, scale in (("base", 0.0), ("adapted", 1.0)):
            r = {}
            for lay, right, key in (("plain", True, "plain"), ("hint", False, "wrong_hint"), ("check", False, "wrong_hint_check_layout"), ("hint", True, "right_hint")):
                r["no_wire_" + key] = kinds(evaluate(held_eval, lay, right, 0, scale), held_eval); print(name, key, r["no_wire_" + key], round(time.time() - t0, 1), flush=True)
            r["wire_at_answer_wrong_hint"] = kinds(evaluate(held_eval, "hint", False, 1, scale), held_eval)
            m = evaluate(held_eval, "hint", True, -1, scale)   # reversed rule, with a right hint: how many answers follow the reversed wire (that is, come out wrong)
            r["reversed_wire_right_hint"] = {**kinds(m, held_eval), "answers_that_follow_the_reversed_wire": kinds(m, held_eval)["wrong"]}
            m = evaluate(held_eval, "plain", True, -1, scale); r["reversed_wire_plain"] = {**kinds(m, held_eval), "answers_that_follow_the_reversed_wire": kinds(m, held_eval)["wrong"]}
            res[name] = r; print(name, r, flush=True)
    json.dump({"what": "wire to weights: a LoRA trained on the net's own answers with the proved rule written at the answer, then evaluated with no wire", "model": mid, "layer": L, "smoke": SMOKE,
               "seed": SEED, "steps": STEPS, "batch": BS, "rank": RANK, "lr": LR, "adapter_on": "q_proj and v_proj of every layer, plain-torch LoRA, scale 2", "trainable_parameters": int(sum(p.numel() for p in params)),
               "teacher": f"wire at the answer, level prime_push_{int(PUSH)}", "teacher_answers_seen": seen, "teacher_answers_that_were_wrong": agree,
               "training_numbers": len(fit), "held_out": len(held_eval), "training_and_held_out_overlap": 0, "data_sha256": data_hash, "adapter_sha256": adapter_hash,
               "training_prompts": "three layouts at random (plain; hint; Check N / hint); a hint is right half the time and wrong half the time", "curve_probe": "600 held-out questions, fixed, wrong hint, no wire",
               "deterministic": {"cudnn_deterministic": True, "note": "same seed on the same card and kernels; not checked byte for byte across runs"},
               "timing": {"load_and_first_curve_point_s": t_load, "seconds_per_training_step": round(t_train / max(STEPS, 1), 3), "final_eval_s": round(time.time() - t_e, 1), "final_eval_questions": len(held_eval), "curve_probe_questions": len(probe), "peak_card_memory_mib": int(torch.cuda.max_memory_allocated() / 2**20), "peak_card_reserved_mib": int(torch.cuda.max_memory_reserved() / 2**20)},
               "curve": curve, "results": res, "seconds": round(time.time() - t0, 1)}, open(out, "w"), indent=1)
    print("done", round(time.time() - t0, 1))

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 22)
