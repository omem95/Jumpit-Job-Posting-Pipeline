from scipy.stats import chi2_contingency, fisher_exact
import numpy as np

# [[빅데이터 yes, no], [devops yes, no]]
table = np.array([[7, 22],
                  [12, 52]])

chi2, p, dof, expected = chi2_contingency(table)
print("기대빈도:\n", expected)
print(f"\nchi2 = {chi2:.3f}, p = {p:.3f}")

n = table.sum()
cramers_v = np.sqrt(chi2 / n)
print(f"Cramér's V = {cramers_v:.3f}")

# 기대빈도 5 미만 칸이 있으면 Fisher도 같이
odds, p_fisher = fisher_exact(table)
print(f"\nFisher's exact p = {p_fisher:.3f}")