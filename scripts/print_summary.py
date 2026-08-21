import json
from pathlib import Path

path = Path(__file__).resolve().parents[1] / "outputs" / "domain_analysis" / "domain_experiments_results.json"
with open(path, "r", encoding="utf-8") as f:
    data = json.load(f)

baseline_wf1 = data["EXP-A (Baseline)"]["metrics"]["official_weighted_f1"]
print("=== EXPERIMENT RESULTS TABLE ===")
for k, v in data.items():
    m = v["metrics"]
    p = m["per_class_f1"]
    diff = m["official_weighted_f1"] - baseline_wf1
    diff_str = f"+{diff:.6f}" if diff >= 0 else f"{diff:.6f}"
    print(f"{k:<25} | W_F1: {m['official_weighted_f1']:.6f} ({diff_str:>9}) | Macro: {m['diagnostic_macro_f1']:.6f} | DoS: {p['DoS']:.4f} | DDoS: {p['DDOS']:.4f} | BF: {p['Brute Force']:.4f} | Inf: {p['Infilteration']:.4f}")

print("\n=== TOP 25 FEATURE IMPORTANCE IN EXP-F ===")
f_imp = data["EXP-F (All Flow Domain)"]["feature_importances"]
for feat, imp in list(f_imp.items())[:25]:
    print(f"  {feat:<28}: {imp*100:6.3f}%")

print("\n=== TOP 15 FEATURE IMPORTANCE IN EXP-G ===")
g_imp = data["EXP-G (+Temporal Aggs)"]["feature_importances"]
for feat, imp in list(g_imp.items())[:15]:
    print(f"  {feat:<28}: {imp*100:6.3f}%")

labels = ["Benign", "Brute Force", "DDOS", "DoS", "Infilteration"]

def print_cm(title, cm):
    print(f"\n--- {title} ---")
    header_title = "True / Pred"
    header = f"{header_title:<15}" + "".join([f"{l:>14}" for l in labels])
    print(header)
    for i, row in enumerate(cm):
        r_str = f"{labels[i]:<15}" + "".join([f"{val:>14,d}" for val in row])
        print(r_str)

print_cm("Confusion Matrix: EXP-A (Baseline)", data["EXP-A (Baseline)"]["metrics"]["confusion_matrix"])
print_cm("Confusion Matrix: EXP-F (All Flow Domain)", data["EXP-F (All Flow Domain)"]["metrics"]["confusion_matrix"])
print_cm("Confusion Matrix: EXP-G (Temporal Aggs)", data["EXP-G (+Temporal Aggs)"]["metrics"]["confusion_matrix"])

print("\n=== CLASS-WISE PRECISION AND RECALL ===")
for exp in ["EXP-A (Baseline)", "EXP-F (All Flow Domain)", "EXP-G (+Temporal Aggs)"]:
    m = data[exp]["metrics"]
    print(f"\n[{exp}]")
    for l in labels:
        prec = m["per_class_precision"][l] * 100
        rec = m["per_class_recall"][l] * 100
        f1 = m["per_class_f1"][l]
        print(f"  {l:<15}: Precision = {prec:6.2f}% | Recall = {rec:6.2f}% | F1 = {f1:.4f}")
