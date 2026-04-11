"""
A/B Testing Analysis Module.

Provides frequentist (chi-square, Welch's t-test) and Bayesian methods
for evaluating conversion-rate and revenue experiments.
"""

import numpy as np
import pandas as pd
from scipy import stats
from typing import Dict, Any, Tuple


class ABTestAnalyzer:
    """Analyze A/B test results using multiple statistical approaches."""

    def __init__(self, alpha: float = 0.05):
        """
        Initialize the analyzer.

        Parameters
        ----------
        alpha : float
            Significance level for hypothesis tests (default 0.05).
        """
        self.alpha = alpha

    def chi_square_test(
        self,
        conversions_a: int,
        visitors_a: int,
        conversions_b: int,
        visitors_b: int,
    ) -> Dict[str, Any]:
        """
        Chi-square test for difference in conversion rates.

        Parameters
        ----------
        conversions_a : int
            Number of conversions in variant A (control).
        visitors_a : int
            Number of visitors in variant A.
        conversions_b : int
            Number of conversions in variant B (treatment).
        visitors_b : int
            Number of visitors in variant B.

        Returns
        -------
        dict
            Keys: chi2_stat, p_value, significant, rate_a, rate_b, lift.
        """
        # Observed contingency table
        observed = np.array([
            [conversions_a, visitors_a - conversions_a],
            [conversions_b, visitors_b - conversions_b],
        ])

        chi2, p_value, dof, expected = stats.chi2_contingency(observed, correction=True)

        rate_a = conversions_a / visitors_a
        rate_b = conversions_b / visitors_b
        lift = (rate_b - rate_a) / rate_a if rate_a > 0 else float("inf")

        return {
            "chi2_stat": round(chi2, 4),
            "p_value": round(p_value, 6),
            "significant": p_value < self.alpha,
            "rate_a": round(rate_a, 4),
            "rate_b": round(rate_b, 4),
            "lift": round(lift, 4),
        }

    def t_test_revenue(
        self,
        group_a: np.ndarray,
        group_b: np.ndarray,
    ) -> Dict[str, Any]:
        """
        Welch's t-test for difference in mean revenue between two groups.

        Parameters
        ----------
        group_a : array-like
            Revenue values for control group.
        group_b : array-like
            Revenue values for treatment group.

        Returns
        -------
        dict
            Keys: t_stat, p_value, significant, mean_a, mean_b, lift.
        """
        group_a = np.asarray(group_a, dtype=float)
        group_b = np.asarray(group_b, dtype=float)

        t_stat, p_value = stats.ttest_ind(group_a, group_b, equal_var=False)

        mean_a = group_a.mean()
        mean_b = group_b.mean()
        lift = (mean_b - mean_a) / mean_a if mean_a > 0 else float("inf")

        return {
            "t_stat": round(float(t_stat), 4),
            "p_value": round(float(p_value), 6),
            "significant": p_value < self.alpha,
            "mean_a": round(float(mean_a), 2),
            "mean_b": round(float(mean_b), 2),
            "lift": round(float(lift), 4),
        }

    def bayesian_ab(
        self,
        conversions_a: int,
        visitors_a: int,
        conversions_b: int,
        visitors_b: int,
        n_samples: int = 10000,
        seed: int = 999,
    ) -> Dict[str, Any]:
        """
        Bayesian A/B test using a Beta-Binomial model.

        Uses a uniform Beta(1,1) prior and draws posterior samples to
        estimate the probability that variant B beats variant A.

        Parameters
        ----------
        conversions_a, visitors_a : int
            Results for variant A.
        conversions_b, visitors_b : int
            Results for variant B.
        n_samples : int
            Number of Monte Carlo samples (default 10,000).
        seed : int
            Random seed for reproducibility.

        Returns
        -------
        dict
            Keys: prob_b_better, expected_lift, ci_95_lower, ci_95_upper.
        """
        rng = np.random.default_rng(seed)

        # Posterior: Beta(1 + conversions, 1 + non-conversions)
        alpha_a = 1 + conversions_a
        beta_a = 1 + (visitors_a - conversions_a)
        alpha_b = 1 + conversions_b
        beta_b = 1 + (visitors_b - conversions_b)

        samples_a = rng.beta(alpha_a, beta_a, size=n_samples)
        samples_b = rng.beta(alpha_b, beta_b, size=n_samples)

        prob_b_better = float(np.mean(samples_b > samples_a))

        lift_samples = (samples_b - samples_a) / samples_a
        expected_lift = float(np.mean(lift_samples))
        ci_lower = float(np.percentile(lift_samples, 2.5))
        ci_upper = float(np.percentile(lift_samples, 97.5))

        return {
            "prob_b_better": round(prob_b_better, 4),
            "expected_lift": round(expected_lift, 4),
            "ci_95_lower": round(ci_lower, 4),
            "ci_95_upper": round(ci_upper, 4),
        }

    def analyze_all_tests(self, df: pd.DataFrame) -> pd.DataFrame:
        """
        Run chi-square and Bayesian analysis on every test in the dataframe.

        Parameters
        ----------
        df : pd.DataFrame
            Must contain columns: test_id, store_id, test_name,
            variant_a_conversions, variant_a_visitors,
            variant_b_conversions, variant_b_visitors.

        Returns
        -------
        pd.DataFrame
            Original columns plus chi2_stat, p_value, significant,
            rate_a, rate_b, lift, prob_b_better, expected_lift.
        """
        results = []
        for _, row in df.iterrows():
            chi = self.chi_square_test(
                int(row["variant_a_conversions"]),
                int(row["variant_a_visitors"]),
                int(row["variant_b_conversions"]),
                int(row["variant_b_visitors"]),
            )
            bayes = self.bayesian_ab(
                int(row["variant_a_conversions"]),
                int(row["variant_a_visitors"]),
                int(row["variant_b_conversions"]),
                int(row["variant_b_visitors"]),
            )
            results.append({
                "test_id": row["test_id"],
                "store_id": row["store_id"],
                "test_name": row["test_name"],
                "rate_a": chi["rate_a"],
                "rate_b": chi["rate_b"],
                "lift": chi["lift"],
                "chi2_stat": chi["chi2_stat"],
                "p_value": chi["p_value"],
                "significant": chi["significant"],
                "prob_b_better": bayes["prob_b_better"],
                "expected_lift": bayes["expected_lift"],
            })

        return pd.DataFrame(results)
