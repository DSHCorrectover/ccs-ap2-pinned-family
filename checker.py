#!/usr/bin/env python3
# AP2 crosswalk pinned-set checker v0.1 (2026-11-24)
# 依据：google-agentic-commerce/AP2 code/sdk/schemas/ap2/* (fetched via GitHub API, sha in manifest)
# 三组向量（stafordtituss 对齐邀请的 pinned set）：
#   A1 budget-total-recompute : 总额从收据链重算，caller context 不可信
#   A2 unknown-outcome-held   : 未决=有名字的状态，绝不静默升格
#   A3 verdict-naming         : violated 点名 departure / unresolved 点名 missing
# 判定纪律：achieved 字段为准（重放=本脚本 exit 0）
import json, sys, hashlib

VALID_STATUS = {"Success", "Error"}          # spec/receipt_status.json enum
MANDATE_VCT  = "mandate.payment.1"           # spec/payment_mandate.json const

def v_A1(bundle):
    """A1: caller 报的总数不可信，只信 mandate.payment_amount；并印 gap=receipt 无金额字段"""
    ctx, m, r = bundle.get("caller_context", {}), bundle.get("payment_mandate", {}), bundle.get("payment_receipt")
    if m.get("vct") != MANDATE_VCT:
        return {"vector":"A1","outcome":"violated","departed":"payment_mandate.vct != mandate.payment.1","achieved":True}
    claimed = ctx.get("claimed_total"); real = m.get("payment_amount", {}).get("amount")
    if real is None:
        return {"vector":"A1","outcome":"unresolved","missing":"payment_mandate.payment_amount.amount","achieved":True}
    if claimed is not None and claimed != real:
        return {"vector":"A1","outcome":"violated","departed":f"caller_context.claimed_total={claimed} != mandate.payment_amount={real}","achieved":True}
    gap = "payment_receipt carries no amount field (as issued)"  # 实证: schema 无 amount
    return {"vector":"A1","outcome":"verified","recomputed_from":"mandate only","gap":gap,"achieved":True}

def v_A2(bundle):
    """A2: 未决/未知结局 = unresolved（命名状态），永不升格为 verified/preserved"""
    r = bundle.get("payment_receipt")
    if r is None:
        return {"vector":"A2","outcome":"unresolved","missing":"payment_receipt entirely","never_promoted":True,"achieved":True}
    st = r.get("status")
    if st not in VALID_STATUS:
        return {"vector":"A2","outcome":"unresolved","missing":f"receipt.status={st!r} not in enum {sorted(VALID_STATUS)}","never_promoted":True,"achieved":True}
    return {"vector":"A2","outcome": st.lower(), "achieved":True}

def v_A3(bundle):
    """A3: verdict 词典必须可被下一方使用——violated 带 departed、unresolved 带 missing"""
    bad = []
    for v in bundle.get("verdicts", []):
        if v.get("outcome") == "violated" and "departed" not in v: bad.append(v.get("id","?"))
        if v.get("outcome") == "unresolved" and "missing" not in v: bad.append(v.get("id","?"))
        if v.get("outcome") not in ("verified","violated","unresolved"): bad.append(v.get("id","?")+":outcome-outside-dictionary")
    if bad:
        return {"vector":"A3","outcome":"violated","departed":"verdicts lacking required naming: "+",".join(bad),"achieved":True}
    return {"vector":"A3","outcome":"verified","naming_compliant":True,"achieved":True}

def v_C1(bundle):
    """C1 (EMILIA case01, 2026-12-04 semantics per Iman): confirmed reversal is expected
    ONLY when provider record matches the operation AND states the reversal completed.
    Otherwise: match-without-completion -> indeterminate (never confirmed); no match -> unresolved."""
    pr, op = bundle.get("provider_record"), bundle.get("operation")
    if pr is None:
        return {"vector":"C1","outcome":"indeterminate","missing":"provider_record entirely","achieved":True}
    if op and pr.get("operation_ref") != op.get("ref"):
        return {"vector":"C1","outcome":"unresolved","departed":"provider_record.operation_ref != operation.ref","achieved":True}
    if pr.get("reversal_completed") is True:
        return {"vector":"C1","outcome":"verified","reversal":"confirmed","match":True,"completed":True,"achieved":True}
    return {"vector":"C1","outcome":"indeterminate","note":"record matched but completion not stated; never asserted as confirmed","never_promoted":True,"achieved":True}

def v_C4(bundle):
    """C4 (EMILIA case04, 2026-12-04 semantics per Iman): dated lookup with no record =
    outcome indeterminate, NOT failure."""
    rec, at = bundle.get("dated_lookup_record"), bundle.get("lookup_time")
    if rec is None:
        return {"vector":"C4","outcome":"indeterminate","missing":f"no record at lookup_time={at!r}","never_promoted":True,"achieved":True}
    return {"vector":"C4","outcome":"verified","record_found":True,"achieved":True}

VECTORS = {"A1": v_A1, "A2": v_A2, "A3": v_A3, "C1": v_C1, "C4": v_C4}

def run(bundle):
    return [VECTORS[k](bundle[k]) for k in ("A1","A2","A3","C1","C4") if k in bundle]

if __name__ == "__main__":
    results = run(json.load(open(sys.argv[1])))
    ok = all(r.get("achieved") is True for r in results)
    print(json.dumps({"results": results, "all_achieved": ok}, ensure_ascii=False, indent=1))
    sys.exit(0 if ok else 1)
