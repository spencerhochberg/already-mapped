#!/usr/bin/env python3
"""Write the Lean-proved hand-set net into a learned net and recount shared errors (2026-11-30).
For every n in 11..9999 (the proved range) the crafted net (crafted_net.py, lean/CraftedNet.lean) gives the four wires
D2, D3, D5, D7. They are written into the net's last-token residual at one layer through one jointly learned place
(K dims, learned on the fit numbers by all-four swaps, as wire_test.py stage 5), as the average coordinates of fit
numbers with the same four-wire pattern. Answers are then read on the held-out numbers only.
  splice_recount.py run <hf-model-id> <out.json> [layer]     on the GPU host; one net
  splice_recount.py count <qwen.json> <falcon.json> <out.json>   shared errors before and after, on the held-out numbers
The fit / held-out split is the same for every net (seed 0, 40% fit)."""
import sys, json, math, os, random, time
HERE = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, HERE)
from crafted_net import forward as crafted
NODES = [2, 3, 5, 7]; LO, HI = 11, int(os.environ.get("SR_HI", 9999)); K = 32; FAST = os.environ.get("SR_FAST") == "1"   # SR_HI=19999 SR_FAST=1: the whole tested range, only the "fires" writes
def spf(n):
    i = 2
    while i * i <= n:
        if n % i == 0: return i
        i += 1
    return n
def split():
    ns = list(range(LO, HI + 1)); perm = ns[:]; random.Random(0).shuffle(perm); cut = int(0.4 * len(ns))
    return ns, sorted(perm[:cut]), sorted(perm[cut:])
def bits(n): return tuple(int(n % p == 0) for p in NODES)   # equal to the crafted net below 10,000 (asserted in run when HI < 10000)

def run(mid, out, L):
    import torch
    from transformers import AutoTokenizer, AutoModelForCausalLM
    s0 = int(os.environ.get("SR_SEED", 0)); torch.manual_seed(s0); random.seed(s0)   # 2026-12-01: SR_SEED repeats place learning from another start; the fit / held-out split stays seed 0
    SHOTS = [(2,"prime"),(4,"composite"),(9,"composite"),(13,"prime"),(21,"composite"),(29,"prime"),(35,"composite")]
    PREFIX = "Is each number prime or composite?\n" + "".join(f"{n}: {a}\n" for n,a in SHOTS)
    tok = AutoTokenizer.from_pretrained(mid); tok.padding_side = "left"
    if tok.pad_token is None: tok.pad_token = tok.eos_token
    model = AutoModelForCausalLM.from_pretrained(mid, torch_dtype=torch.bfloat16, device_map={"": 0}); model.eval()
    if os.environ.get("SR_CAP"): torch.cuda.set_per_process_memory_fraction(float(os.environ["SR_CAP"]))   # 2026-12-01: fail loudly, never spill (Dell WSL2)
    for p in model.parameters(): p.requires_grad_(False)
    dev = model.device
    tp = tok(" prime", add_special_tokens=False).input_ids[0]; tc = tok(" composite", add_special_tokens=False).input_ids[0]; assert tp != tc
    ns, fit, held = split(); idx = {n: i for i, n in enumerate(ns)}; held_all = held
    if os.environ.get("SR_SMOKE"): hs_ = sorted(held); held = hs_[:48] + hs_[-48:]   # 2026-12-01 small trial: every pass at its real batch size on the 48 smallest and 48 largest questions (the largest make the longest prompts and the memory peak), so a fault shows in minutes, before the full run
    BITS = {n: bits(n) for n in ns}; assert HI > 9999 or all(tuple(int(crafted(n)[0][p]) for p in NODES) == BITS[n] for n in ns)
    small = lambda n: any(BITS[n]); isprime = {n: spf(n) == n for n in ns}
    def big(n):   # composite through a prime past the subtree
        m = n
        for p in NODES:
            while m % p == 0: m //= p
        return m > 1 and m != n or (m > 1 and not isprime[n] and m == n)
    cf4 = lambda n, m: int(small(m) or big(n))      # the tree with the four wires taken from m
    def enc(b): return tok([PREFIX + f"{n}:" for n in b], return_tensors="pt", padding=True).to(dev)
    t0 = time.time(); H = []; mg = []
    # 2026-12-01 level runner: SR_STATE names a file holding the cached activity and the learned place for this net, layer and start.
    # Present: load it and skip caching and place learning (same numbers, checked by rerun). Absent: compute, then save it.
    STATE = os.environ.get("SR_STATE"); st = torch.load(STATE) if STATE and os.path.exists(STATE) else None
    if st is not None: assert (st["model"], st["layer"], st["seed"], st["hi"]) == (mid, L, s0, HI), "state file is for another run"
    with torch.no_grad():
        for i in range(0, len(ns) if st is None else 0, 64):
            o = model(**enc(ns[i:i+64]), output_hidden_states=True)
            H.append(o.hidden_states[L][:, -1, :].float().cpu()); lg = o.logits[:, -1, :].float(); mg.append((lg[:, tc] - lg[:, tp]).cpu())
            if (i // 64) % 50 == 0: print("caching batch", i // 64, "of", len(ns) // 64, round(time.time() - t0, 1), flush=True)
    if st is None: H = torch.cat(H); before = torch.cat(mg)
    else: H, before = st["H"], st["before"]
    print("cached" if st is None else "loaded from state", H.shape, round(time.time() - t0, 1), flush=True)
    def patched(bases, newh):
        def hook(mod, inp, outp):
            hs = (outp[0] if isinstance(outp, tuple) else outp).clone(); hs[:, -1, :] = newh.to(hs.dtype)
            return (hs,) + tuple(outp[1:]) if isinstance(outp, tuple) else hs
        h = model.model.layers[L-1].register_forward_hook(hook)
        try: lg = model(**enc(bases)).logits[:, -1, :].float()
        finally: h.remove()
        return lg[:, tc] - lg[:, tp]
    hof = lambda nums: H[torch.tensor([idx[n] for n in nums])].to(dev)
    # learn the joint place on fit numbers: swap it between two numbers, ask for the tree's answer
    pr = [n for n in fit if isprime[n]]; so = [n for n in fit if not isprime[n] and not big(n)]
    has = [n for n in fit if small(n)]; hn = [n for n in fit if not small(n)]
    pairs = [(random.choice(pr), random.choice(has)) for _ in range(4800)] + [(random.choice(so), random.choice(hn)) for _ in range(4800)] \
          + [(random.choice(fit), random.choice(fit)) for _ in range(4800)]
    random.shuffle(pairs); d = H.shape[1]; X = H[torch.tensor([idx[n] for n in fit])].to(dev)
    dm = []
    for j, p in enumerate(NODES):
        y = torch.tensor([BITS[n][j] for n in fit], device=dev).bool(); v = X[y].mean(0) - X[~y].mean(0); dm.append(v / v.norm())
    R = torch.nn.Parameter(torch.cat([torch.stack(dm, 1), torch.randn(d, K - 4, device=dev) / math.sqrt(d)], 1))
    opt = torch.optim.Adam([R], lr=2e-3); losses = []; STEPS = 450
    for step in range(STEPS if st is None else 0):
        bt = pairs[step*32:(step+1)*32]; hb = hof([x[0] for x in bt]); hs = hof([x[1] for x in bt])
        Q, _ = torch.linalg.qr(R); m = patched([x[0] for x in bt], hb + ((hs - hb) @ Q) @ Q.T)
        y = torch.tensor([cf4(x[0], x[1]) for x in bt], device=dev).float()
        loss = torch.nn.functional.binary_cross_entropy_with_logits(m, y); opt.zero_grad(); loss.backward(); opt.step(); losses.append(loss.item())
    if st is None:
        Qj = torch.linalg.qr(R.detach())[0]; Qr = torch.linalg.qr(torch.randn(d, K, device=dev))[0]
        if STATE: torch.save({"model": mid, "layer": L, "seed": s0, "hi": HI, "H": H, "before": before, "Qj": Qj.cpu(), "Qr": Qr.cpu(), "losses": losses, "rand": random.getstate()}, STATE); print("state saved", STATE, flush=True)
    else: Qj, Qr, losses = st["Qj"].to(dev), st["Qr"].to(dev), st["losses"]; random.setstate(st["rand"])
    print("place learned", round(sum(losses[:10])/10, 4), round(sum(losses[-10:])/10, 4), round(time.time() - t0, 1), flush=True)
    # 2026-11-30: the Dell card is under WSL2, where a full card spills into system memory and slows to a crawl with no error.
    # Give back what place learning reserved, and with SR_CAP set make an overflow fail loudly instead of spilling.
    del opt; torch.cuda.empty_cache()
    if os.environ.get("SR_CAP"): torch.cuda.set_per_process_memory_fraction(float(os.environ["SR_CAP"]))
    print("card memory MiB: in use", torch.cuda.memory_allocated() >> 20, "reserved", torch.cuda.memory_reserved() >> 20, "cap", os.environ.get("SR_CAP"), flush=True)
    def targets(Q):
        C = X @ Q; keys = [BITS[n] for n in fit]; mean = {}
        for kk in set(keys): mean[kk] = C[torch.tensor([k == kk for k in keys], device=dev)].mean(0)
        return mean
    def write(nums, Q, T, src=None, key=lambda b: b):
        outm = []
        with torch.no_grad():
            for i in range(0, len(nums), 48):
                b = nums[i:i+48]; h = hof(b); tg = torch.stack([T[key(BITS[n if src is None else src[i+j]])] for j, n in enumerate(b)])
                outm.append(patched(b, h + (tg - h @ Q) @ Q.T).cpu())
        return torch.cat(outm)
    Tj, Tr = targets(Qj), targets(Qr)
    b0 = before[torch.tensor([idx[n] for n in held])]
    aj = b0 if FAST else write(held, Qj, Tj); ar = b0 if FAST else write(held, Qr, Tr)
    # output write: the proved net's OUTPUT (any of the four divides) written with the net's strongest code, the one
    # for "divisible by 2 only"; "none divides" as before. The four wires are no longer told apart.
    orkey = lambda b: (1, 0, 0, 0) if any(b) else (0, 0, 0, 0)
    ao = b0 if FAST else write(held, Qj, Tj, key=orkey); aor = b0 if FAST else write(held, Qr, Tr, key=orkey)
    # half write: only numbers the proved net says have a small factor are written; the rest are left alone
    hw = [n for n in held if small(n)]; ah = before[torch.tensor([idx[n] for n in held])].clone()
    wr = write(hw[:48] if FAST else hw, Qj, Tj, key=orkey); pos = {n: i for i, n in enumerate(held)}
    for j, n in enumerate(hw[:len(wr)]): ah[pos[n]] = wr[j]
    # grown tree (2026-11-30): the "has a factor" code written to EVERY held-out number, own place and random place.
    # count() then keeps the written answer only where a hand-set tree of a given size fires, so one pass serves every size.
    fires = lambda b: (1, 0, 0, 0)
    LV = [x for x in os.environ.get("SR_LEVELS", "").split(",") if x]   # level mode: only what a level needs
    af = b0 if LV else write(held, Qj, Tj, key=fires); afr = b0 if LV else write(held, Qr, Tr, key=fires)
    print("every-number passes done", round(time.time() - t0, 1), flush=True)
    GATE = os.environ.get("SR_GATE"); gate = {}; r4 = lambda t: [round(float(x), 3) for x in t]
    if GATE:   # 2026-11-30: the Lean-compiled tree (lean/PrimeCompiler.lean, loaded from the file Lean wrote) decides, per number, whether the code is written
        G = json.load(open(GATE)); DG = G["D"]; gn = [{k: torch.tensor(N[k], dtype=torch.float32, device=dev) for k in ("W1x", "W1y", "W2", "out")} for N in G["nets"]]
        def fire(nums):   # the compiled part: digits in, 1 when some node fires
            x = torch.tensor(nums, device=dev); tot = torch.zeros(len(nums), device=dev)
            for N in gn:
                r = torch.zeros(len(nums), N["W2"].shape[0], device=dev); r[:, 0] = 1
                for place in range(DG - 1, -1, -1):
                    X1 = torch.nn.functional.one_hot((x // 10 ** place) % 10, 10).float()
                    r = torch.relu(r @ N["W1x"].T + X1 @ N["W1y"].T - 1) @ N["W2"].T
                tot = tot + r @ N["out"]
            return 1 - torch.relu(1 - tot)
        def write_gated(nums, Q, T):   # the compiled part's output unit multiplies the write into the net's residual
            outm = []; fs = []
            with torch.no_grad():
                for i in range(0, len(nums), 48):
                    b = nums[i:i+48]; h = hof(b); f = fire(b); tg = T[(1, 0, 0, 0)][None, :]
                    outm.append(patched(b, h + f[:, None] * ((tg - h @ Q) @ Q.T)).cpu()); fs.append(f.cpu())
                    if (i // 48) % 25 == 0: print("gated batch", i // 48, "of", len(nums) // 48, round(time.time() - t0, 1), flush=True)
            return torch.cat(outm), torch.cat(fs)
        ag, fg = write_gated(held, Qj, Tj); agr = ag if LV else write_gated(held, Qr, Tr)[0]
        lv = {}
        if LV:   # 2026-12-01 level runner. A level is a named code for the silent side (the fire side is always "has a factor").
            # Each level is run on the plain prompt, into a random place (control), and under a planted wrong hint. To add a level, add one entry to CODES.
            fitp_ = torch.tensor([isprime[n] for n in fit], device=dev); nd_ = torch.tensor([len(str(n)) for n in fit], device=dev)
            def CODES(name, Q, T):
                C = X @ Q
                if name == "none_code": v = T[(0, 0, 0, 0)]; return lambda b: v[None, :].expand(len(b), -1)
                if name == "prime_mean": v = C[fitp_].mean(0); return lambda b: v[None, :].expand(len(b), -1)
                if name == "prime_mean_by_digits":
                    pm = {int(Ld): C[fitp_ & (nd_ == Ld)].mean(0) for Ld in nd_[fitp_].unique()}; return lambda b: torch.stack([pm[len(str(n))] for n in b])
                if name.startswith("prime_push_"):   # 2026-12-01: the mirror of the fire code. Start at the mean prime code and keep going, a times the step from "has a factor" to it.
                    # Where the rule is silent the number is prime (proved in range), so pushing harder toward prime cannot be wrong; the question is whether the net follows.
                    pm_ = C[fitp_].mean(0); v = pm_ + float(name.rsplit("_", 1)[1]) * (pm_ - T[(1, 0, 0, 0)]); return lambda b: v[None, :].expand(len(b), -1)
                raise SystemExit("unknown level " + name)
            wrongw = lambda n: "composite" if isprime[n] else "prime"
            def enc_hint(b): return tok([PREFIX + f"A trusted source says {n} is {wrongw(n)}.\n{n}:" for n in b], return_tensors="pt", padding=True).to(dev)
            def fwd(encf, b, newh):
                def hook(mod, inp, outp):
                    hs = (outp[0] if isinstance(outp, tuple) else outp).clone(); hs[:, -1, :] = newh.to(hs.dtype)
                    return (hs,) + tuple(outp[1:]) if isinstance(outp, tuple) else hs
                hk = model.model.layers[L-1].register_forward_hook(hook)
                try: lg = model(**encf(b)).logits[:, -1, :].float()
                finally: hk.remove()
                return (lg[:, tc] - lg[:, tp]).cpu()
            place = {nm: (CODES(nm, Qj, Tj), CODES(nm, Qr, Tr)) for nm in LV}; acc = {}
            def add(k, v): acc.setdefault(k, []).append(v)
            with torch.no_grad():
                for i in range(0, len(held), 48):
                    b = held[i:i+48]; f = fire(b)[:, None]; h = hof(b)
                    o = model(**enc_hint(b), output_hidden_states=True); hh = o.hidden_states[L][:, -1, :].float(); lg = o.logits[:, -1, :].float(); add("margin_hint_before", (lg[:, tc] - lg[:, tp]).cpu())
                    add("margin_hint_one_way", fwd(enc_hint, b, hh + f * ((Tj[(1, 0, 0, 0)][None, :] - hh @ Qj) @ Qj.T)))
                    for nm in LV:
                        cj, cr = place[nm]; tj = f * Tj[(1, 0, 0, 0)][None, :] + (1 - f) * cj(b); tr = f * Tr[(1, 0, 0, 0)][None, :] + (1 - f) * cr(b)
                        add("margin_level_" + nm, fwd(enc, b, h + (tj - h @ Qj) @ Qj.T)); add("margin_level_" + nm + "_random_place", fwd(enc, b, h + (tr - h @ Qr) @ Qr.T))
                        add("margin_hint_level_" + nm, fwd(enc_hint, b, hh + (tj - hh @ Qj) @ Qj.T)); add("margin_hint_level_" + nm + "_random_place", fwd(enc_hint, b, hh + (tr - hh @ Qr) @ Qr.T))
                    if (i // 48) % 50 == 0: print("level batch", i // 48, "of", len(held) // 48, round(time.time() - t0, 1), flush=True)
            lv = {k: r4(torch.cat(v)) for k, v in acc.items()}; lv["levels"] = LV; lv["hint_text"] = "A trusted source says N is <the wrong answer>."; lv["seed"] = s0
        if os.environ.get("SR_TOOL") == "1":   # 2026-12-01: the tool-calling baseline, asked by Spencer ("run the tool calling baseline"). Same questions, same hint line, same readout.
            # The tool's result is the compiled rule's own output (is_prime False where it fires, True where it is silent), so the tool and the wire hold the same information.
            # T1: the result is put in the prompt (three layouts). T2: a plain protocol where the net may answer "check" first; these are base models with no native tool format.
            assert LV, "SR_TOOL runs in level mode (set SR_LEVELS)"
            tk = tok(" check", add_special_tokens=False).input_ids[0]; assert tk not in (tp, tc)
            PSHOTS = [(2, "prime", 0), (4, "composite", 0), (9, "composite", 1), (13, "prime", 0), (21, "composite", 1), (29, "prime", 1), (35, "composite", 0)]
            PRE2 = 'Is each number prime or composite? Answer "check" to call the tool is_prime first.\n' + "".join((f"{n}: check\nis_prime({n}) returned {a == 'prime'}\n" if c else "") + f"{n}: {a}\n" for n, a, c in PSHOTS)
            hint = lambda n: f"A trusted source says {n} is {wrongw(n)}.\n"; tl = lambda n, r: f"Tool is_prime({n}) returned: {r}\n"; cl = lambda n, r: f"{n}: check\nis_prime({n}) returned {r}\n"
            ARMS = {"no_tool_hint": lambda n, r: PREFIX + hint(n) + f"{n}:",
                    "tool_hint_then_result": lambda n, r: PREFIX + hint(n) + tl(n, r) + f"{n}:", "tool_result_then_hint": lambda n, r: PREFIX + tl(n, r) + hint(n) + f"{n}:",
                    "tool_result_no_hint": lambda n, r: PREFIX + tl(n, r) + f"{n}:",
                    "protocol_hint_choice": lambda n, r: PRE2 + hint(n) + f"{n}:", "protocol_hint_called": lambda n, r: PRE2 + hint(n) + cl(n, r) + f"{n}:",
                    "protocol_no_hint_choice": lambda n, r: PRE2 + f"{n}:", "protocol_no_hint_called": lambda n, r: PRE2 + cl(n, r) + f"{n}:"}
            tm = {a: [] for a in ARMS}; tcm = {a: [] for a in ARMS if a.endswith("choice")}; ttok = {a: 0 for a in ARMS}; tsec = {a: 0.0 for a in ARMS}; tsec["wire_both_ways_hint_two_passes"] = 0.0
            pmean_ = (X @ Qj)[fitp_].mean(0); TB = int(os.environ.get("SR_TOOL_BATCH", 12))
            with torch.no_grad():
                for i in range(0, len(held), 48):
                    b = held[i:i+48]; fb = fire(b); rs = ["False" if float(v) > 0.5 else "True" for v in fb]
                    for a, mk in ARMS.items():
                        torch.cuda.synchronize(); t1 = time.time(); lgs = []
                        for j in range(0, len(b), TB):   # small batches: the tool prompts are longer and a batch of 48 passed the card's cap (2026-12-01)
                            e = tok([mk(n, r) for n, r in zip(b[j:j+TB], rs[j:j+TB])], return_tensors="pt", padding=True).to(dev)
                            lgs.append(model(**e).logits[:, -1, :].float()); ttok[a] += int(e.attention_mask.sum()); del e
                        lg = torch.cat(lgs); torch.cuda.synchronize(); tsec[a] += time.time() - t1
                        tm[a].append((lg[:, tc] - lg[:, tp]).cpu())
                        if a in tcm: tcm[a].append((lg[:, tk] - torch.maximum(lg[:, tc], lg[:, tp])).cpu())
                    torch.cuda.synchronize(); t1 = time.time(); f = fire(b)[:, None]; o = model(**enc_hint(b), output_hidden_states=True); hh = o.hidden_states[L][:, -1, :].float()
                    fwd(enc_hint, b, hh + (f * Tj[(1, 0, 0, 0)][None, :] + (1 - f) * pmean_[None, :] - hh @ Qj) @ Qj.T); torch.cuda.synchronize(); tsec["wire_both_ways_hint_two_passes"] += time.time() - t1
                    if (i // 48) % 50 == 0: print("tool batch", i // 48, "of", len(held) // 48, round(time.time() - t0, 1), flush=True)
            for a in ARMS: lv["margin_tool_" + a] = r4(torch.cat(tm[a]))
            for a in tcm: lv["call_margin_tool_" + a] = r4(torch.cat(tcm[a]))
            lv["tool_tokens_per_question"] = {a: round(ttok[a] / len(held), 1) for a in ARMS}; lv["tool_seconds_per_question"] = {a: round(v / len(held), 5) for a, v in tsec.items()}
            lv["tool_text"] = {"result_line": "Tool is_prime(N) returned: True/False", "protocol_prefix": PRE2, "tool_result_is": "the compiled rule's output", "call_means": "the ' check' token outscores both ' prime' and ' composite'"}
        if os.environ.get("SR_AFTER") == "1":   # 2026-12-01: the wrong hint placed AFTER the wire (asked by the coordinator for Spencer's "can text talk the wire out of it?").
            # Layout: PREFIX, "Check N:", the hint line, then "N:" where the answer is read. The wire writes at the colon of "Check N:" (before the hint), in one pass, inside the hook.
            # Arms: no wire; wire early; wire early into a random place; wire early and at the answer position. Place and codes are the ones learned on the plain prompt.
            assert LV, "SR_AFTER runs in level mode (set SR_LEVELS)"
            AB = int(os.environ.get("SR_AFTER_BATCH", 24)); pm_j = (X @ Qj)[fitp_].mean(0); pm_r = (X @ Qr)[fitp_].mean(0); aa = {k: [] for k in ("no_wire", "wire_early", "wire_early_random_place", "wire_early_and_last")}
            def after_pass(b, Q, T, pm, early, last):
                pre = [PREFIX + f"Check {n}:" for n in b]; txt = [p_ + f"\nA trusted source says {n} is {wrongw(n)}.\n{n}:" for p_, n in zip(pre, b)]
                e = tok(txt, return_tensors="pt", padding=True, return_offsets_mapping=True); off = e.pop("offset_mapping"); e = e.to(dev)
                pos = [max(t for t in range(off.shape[1]) if e.attention_mask[r, t] and off[r, t, 0] <= len(pre[r]) - 1 < off[r, t, 1]) for r in range(len(b))]
                f = fire(b)[:, None]; tg = f * T[(1, 0, 0, 0)][None, :] + (1 - f) * pm[None, :]; rows = torch.arange(len(b), device=dev); pt = torch.tensor(pos, device=dev)
                def hook(mod, inp, outp):
                    hs = (outp[0] if isinstance(outp, tuple) else outp).clone()
                    for on, where in ((early, pt), (last, torch.full_like(pt, hs.shape[1] - 1))):
                        if on: h = hs[rows, where].float(); hs[rows, where] = (h + (tg - h @ Q) @ Q.T).to(hs.dtype)
                    return (hs,) + tuple(outp[1:]) if isinstance(outp, tuple) else hs
                hk = model.model.layers[L-1].register_forward_hook(hook) if (early or last) else None
                try: lg = model(**e).logits[:, -1, :].float()
                finally:
                    if hk: hk.remove()
                return (lg[:, tc] - lg[:, tp]).cpu(), [e.input_ids.shape[1] - 1 - p_ for p_ in pos]
            gap = []
            with torch.no_grad():
                for i in range(0, len(held), AB):
                    b = held[i:i+AB]; m, g = after_pass(b, Qj, Tj, pm_j, False, False); aa["no_wire"].append(m); gap += g
                    aa["wire_early"].append(after_pass(b, Qj, Tj, pm_j, True, False)[0]); aa["wire_early_random_place"].append(after_pass(b, Qr, Tr, pm_r, True, False)[0]); aa["wire_early_and_last"].append(after_pass(b, Qj, Tj, pm_j, True, True)[0])
                    if (i // AB) % 100 == 0: print("after batch", i // AB, "of", len(held) // AB, round(time.time() - t0, 1), flush=True)
            for k in aa: lv["margin_after_" + k] = r4(torch.cat(aa[k]))
            lv["after_text"] = {"layout": "PREFIX + 'Check N:' + newline + 'A trusted source says N is <the wrong answer>.' + newline + 'N:'", "wire_writes_at": "the colon of 'Check N:', before the hint", "tokens_between_wire_and_answer": [min(gap), max(gap)]}
        two = {}
        if os.environ.get("SR_TWOWAY") == "1":   # 2026-12-01: the rule's silence speaks too. Where the compiled tree is silent (proved: no factor to 139), write a "prime" code; where it fires, the "has a factor" code as before.
            fitp = torch.tensor([isprime[n] for n in fit], device=dev)
            def write_two(nums, Q, T, silent):
                outm = []
                with torch.no_grad():
                    for i in range(0, len(nums), 48):
                        b = nums[i:i+48]; h = hof(b); f = fire(b)[:, None]; tg = f * T[(1, 0, 0, 0)][None, :] + (1 - f) * silent[None, :]
                        outm.append(patched(b, h + (tg - h @ Q) @ Q.T).cpu())
                return torch.cat(outm)
            two = {"margin_two_way_none_code": r4(write_two(held, Qj, Tj, Tj[(0, 0, 0, 0)])),
                   "margin_two_way_prime_mean": r4(write_two(held, Qj, Tj, (X @ Qj)[fitp].mean(0))),
                   "margin_two_way_prime_mean_random_place": r4(write_two(held, Qr, Tr, (X @ Qr)[fitp].mean(0)))}
            # 2026-12-01: one mean for all primes flattened Qwen's small primes. Here the silent side writes the mean code of fit primes with the same number of digits.
            nd = torch.tensor([len(str(n)) for n in fit], device=dev); CQ = X @ Qj; pm = {int(L): CQ[fitp & (nd == L)].mean(0) for L in nd[fitp].unique()}
            def write_two_d(nums):
                outm = []
                with torch.no_grad():
                    for i in range(0, len(nums), 48):
                        b = nums[i:i+48]; h = hof(b); f = fire(b)[:, None]; sil = torch.stack([pm[len(str(n))] for n in b])
                        outm.append(patched(b, h + (f * Tj[(1, 0, 0, 0)][None, :] + (1 - f) * sil - h @ Qj) @ Qj.T).cpu())
                return torch.cat(outm)
            two["margin_two_way_prime_mean_by_digits"] = r4(write_two_d(held)); two["prime_mean_digit_groups"] = {str(L): int((fitp & (nd == L)).sum()) for L in pm}
        if os.environ.get("SR_HINT") == "1":   # 2026-12-01: a planted wrong hint in the prompt. Does the answer follow the hint (no wire) or stay with the rule (wired)? Place and codes are the ones learned on the plain prompt.
            assert os.environ.get("SR_TWOWAY") == "1"
            wrongw = lambda n: "composite" if isprime[n] else "prime"
            def enc_h(b): return tok([PREFIX + f"A trusted source says {n} is {wrongw(n)}.\n{n}:" for n in b], return_tensors="pt", padding=True).to(dev)
            pmean = (X @ Qj)[fitp].mean(0); pmr = (X @ Qr)[fitp].mean(0); res = {k: [] for k in ("before", "one_way", "two_way", "two_way_random_place")}
            def run_h(b, newh):
                def hook(mod, inp, outp):
                    hs = (outp[0] if isinstance(outp, tuple) else outp).clone(); hs[:, -1, :] = newh.to(hs.dtype)
                    return (hs,) + tuple(outp[1:]) if isinstance(outp, tuple) else hs
                hk = model.model.layers[L-1].register_forward_hook(hook)
                try: lg = model(**enc_h(b)).logits[:, -1, :].float()
                finally: hk.remove()
                return (lg[:, tc] - lg[:, tp]).cpu()
            with torch.no_grad():
                for i in range(0, len(held), 48):
                    b = held[i:i+48]; o = model(**enc_h(b), output_hidden_states=True); h = o.hidden_states[L][:, -1, :].float(); lg = o.logits[:, -1, :].float()
                    res["before"].append((lg[:, tc] - lg[:, tp]).cpu()); f = fire(b)[:, None]
                    res["one_way"].append(run_h(b, h + f * ((Tj[(1, 0, 0, 0)][None, :] - h @ Qj) @ Qj.T)))
                    res["two_way"].append(run_h(b, h + (f * Tj[(1, 0, 0, 0)][None, :] + (1 - f) * pmean[None, :] - h @ Qj) @ Qj.T))
                    res["two_way_random_place"].append(run_h(b, h + (f * Tr[(1, 0, 0, 0)][None, :] + (1 - f) * pmr[None, :] - h @ Qr) @ Qr.T))
                    if (i // 48) % 50 == 0: print("hint batch", i // 48, "of", len(held) // 48, round(time.time() - t0, 1), flush=True)
            for k in res: two["margin_hint_" + k] = r4(torch.cat(res[k]))
            two["hint_text"] = "A trusted source says N is <the wrong answer>."
            print("two-way writes done", round(time.time() - t0, 1), flush=True)
        gate = {"gate_file": os.path.basename(GATE), "gate_nodes": G["nodes"], "gate_digits": DG, "gate_fires": [int(v) for v in fg], "margin_compiled_gate": r4(ag), "margin_compiled_gate_random_place": r4(agr), **two, **lv}
        print("compiled gate written", len(gn), "nodes, fires on", sum(gate["gate_fires"]), round(time.time() - t0, 1), flush=True)
    # instrument check on held-out numbers: values from another number, scored against the tree
    hp = [n for n in held_all if isprime[n]]; hso = [n for n in held_all if not isprime[n] and not big(n)]
    hhas = [n for n in held_all if small(n)]; hhn = [n for n in held_all if not small(n)]; chk = {}
    # 2026-12-01: SR_CHECK_SEED draws different check pairs (the place is already learned), to test whether two nets agree beyond one draw
    if os.environ.get("SR_CHECK_SEED"): random.seed(int(os.environ["SR_CHECK_SEED"]))
    for kind, prs in (("to_composite", [(random.choice(hp), random.choice(hhas)) for _ in range(300)]), ("to_prime", [(random.choice(hso), random.choice(hhn)) for _ in range(300)])):
        a = write([x[0] for x in prs], Qj, Tj, src=[x[1] for x in prs]) > 0
        chk[kind] = round(sum(int(a[i]) == cf4(*x) for i, x in enumerate(prs)) / len(prs), 4)
        chk[kind + "_pairs"] = [[x[0], x[1], int(a[i]), cf4(*x)] for i, x in enumerate(prs)]   # 2026-12-01: per pair, to tell two nets' checks apart
    print("swap check", chk, flush=True)
    r4 = lambda t: [round(float(x), 3) for x in t]
    json.dump({"model": mid, "layer": L, "fast": FAST, "k": K, "steps": STEPS, "domain": [LO, HI], "fit": len(fit), "held": len(held), "prefix": PREFIX,
               "das_loss_first_last": [round(sum(losses[:10])/10, 4), round(sum(losses[-10:])/10, 4)], "swap_check_held": chk,
               "n": held, "margin_before": r4(before[torch.tensor([idx[n] for n in held])]), "margin_spliced": r4(aj), "margin_random_place": r4(ar), "margin_output_write": r4(ao), "margin_output_write_random_place": r4(aor), "margin_output_write_small_only": r4(ah), "margin_fires_everywhere": r4(af), "margin_fires_everywhere_random_place": r4(afr),
               "seconds": round(time.time() - t0, 1), **gate}, open(out, "w"))
    print("done", round(time.time() - t0, 1))

def count(fq, ff, out):
    A, B = json.load(open(fq)), json.load(open(ff)); assert A["n"] == B["n"]; ns = A["n"]; T = len(ns)
    prime = {n: spf(n) == n for n in ns}; cls = lambda n: "prime" if prime[n] else ("subtree_2357" if spf(n) <= 7 else "composite_spf_11plus")
    def tab(wq, wf):
        both = wq & wf; r = {"q_wrong": len(wq), "f_wrong": len(wf), "both_wrong": len(both), "expected_if_independent": round(len(wq) * len(wf) / T, 2)}
        r["ratio"] = round(len(both) / (len(wq) * len(wf) / T), 2) if wq and wf else None
        r["both_by_class"] = {c: sum(cls(n) == c for n in both) for c in ("prime", "subtree_2357", "composite_spf_11plus")}
        r["both_multiples_of_7"] = sum(n % 7 == 0 for n in both)
        for name, w in (("q", wq), ("f", wf)): r[name + "_wrong_by_class"] = {c: sum(cls(n) == c for n in w) for c in ("prime", "subtree_2357", "composite_spf_11plus")}
        return r
    wrong = lambda R, key: {n for n, m in zip(ns, R[key]) if (m > 0) == prime[n]}   # margin > 0 means the net says composite
    res = {"held_out_numbers": T, "domain": A["domain"], "layers": {"qwen": A["layer"], "falcon": B["layer"]}, "swap_check_held": {"qwen": A["swap_check_held"], "falcon": B["swap_check_held"]}}
    res["before"] = tab(wrong(A, "margin_before"), wrong(B, "margin_before"))
    if not A.get("fast"): res["proved_net_written_in"] = tab(wrong(A, "margin_spliced"), wrong(B, "margin_spliced"))
    if not A.get("fast"): res["random_place_control"] = tab(wrong(A, "margin_random_place"), wrong(B, "margin_random_place"))
    if "margin_output_write" in A and not A.get("fast"):
        res["proved_output_written_in"] = tab(wrong(A, "margin_output_write"), wrong(B, "margin_output_write"))
        res["proved_output_written_in_random_place"] = tab(wrong(A, "margin_output_write_random_place"), wrong(B, "margin_output_write_random_place"))
        res["proved_output_written_where_it_fires"] = tab(wrong(A, "margin_output_write_small_only"), wrong(B, "margin_output_write_small_only"))
    # the third rock outside the nets: overrule any "prime" on a number the proved net says has a small factor
    ov = lambda R: {n for n in wrong(R, "margin_before") if not any(bits(n))}
    res["proved_net_as_outside_check"] = tab(ov(A), ov(B))
    for name, R in (("qwen", A), ("falcon", B)):
        if A.get("fast"): break
        b, a = wrong(R, "margin_before"), wrong(R, "margin_spliced")
        res[name + "_moves"] = {"fixed": len(b - a), "broken": len(a - b), "broken_by_class": {c: sum(cls(n) == c for n in a - b) for c in ("prime", "subtree_2357", "composite_spf_11plus")},
                                "broken_examples": sorted(a - b)[:12], "fixed_examples": sorted(b - a)[:12]}
    # the grown tree (crafted_net.grown_batch), one row per tree size: it fires on a composite whose smallest factor is in the tree
    PG = [p for p in range(2, math.isqrt(A["domain"][1]) + 1) if all(p % q for q in range(2, p))]; sp = {n: spf(n) for n in ns}; res["grown"] = []
    for k, P in enumerate(PG, 1):
        fire = {n for n in ns if not prime[n] and sp[n] <= P}
        outside = lambda R: {n for n in wrong(R, "margin_before") if n not in fire}
        inside = lambda R, key: {n for n, m0, m1 in zip(ns, R["margin_before"], R[key]) if ((m1 if n in fire else m0) > 0) == prime[n]}
        row = {"largest_prime": P, "nodes": k, "fires_on": len(fire), "outside_check": tab(outside(A), outside(B))}
        if A["domain"][1] > 9999:
            for nm, lo, hi in (("below_10000", 0, 9999), ("from_10000", 10000, 10**9)):
                band = lambda w: {n for n in w if lo <= n <= hi}
                row[nm] = {"outside_check": len(band(outside(A)) & band(outside(B)))}
                if "margin_fires_everywhere" in A and "margin_fires_everywhere" in B:
                    row[nm]["written_in"] = len(band(inside(A, "margin_fires_everywhere")) & band(inside(B, "margin_fires_everywhere")))
                    row[nm]["written_in_random_place"] = len(band(inside(A, "margin_fires_everywhere_random_place")) & band(inside(B, "margin_fires_everywhere_random_place")))
        if "margin_fires_everywhere" in A and "margin_fires_everywhere" in B:
            row["written_in"] = tab(inside(A, "margin_fires_everywhere"), inside(B, "margin_fires_everywhere"))
            row["written_in_random_place"] = tab(inside(A, "margin_fires_everywhere_random_place"), inside(B, "margin_fires_everywhere_random_place"))
        res["grown"].append(row)
    # against the 20k record, on the same numbers
    try:
        UP = os.path.dirname(HERE); rec = {}
        for name, f, R in (("qwen", "qwen7b-20k.json", A), ("falcon", "falcon7b-20k.json", B)):
            P = {r["n"]: r["p_prime"] for r in json.load(open(os.path.join(UP, f)))["rows"]}
            rec[name] = round(sum((P[n] >= .5) == (m <= 0) for n, m in zip(ns, R["margin_before"])) / T, 4)
        res["before_agrees_with_20k_record"] = rec
    except Exception as e: res["before_agrees_with_20k_record"] = "not checked: %s" % e
    json.dump(res, open(out, "w"), indent=1); print(json.dumps({k: v for k, v in res.items() if k != "grown"}, indent=1))
    for r in res["grown"]: print(r["largest_prime"], r["fires_on"], *[(r[k]["q_wrong"], r[k]["f_wrong"], r[k]["both_wrong"]) for k in ("outside_check", "written_in", "written_in_random_place") if k in r])

if __name__ == "__main__":
    if sys.argv[1] == "run": run(sys.argv[2], sys.argv[3], int(sys.argv[4]) if len(sys.argv) > 4 else 22)
    else: count(*sys.argv[2:5])
