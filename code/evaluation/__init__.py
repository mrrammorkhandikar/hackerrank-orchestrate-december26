"""Independent evaluator for the campaign allocation agent."""

from .verdicts import CaseEvaluation, Verdict, aggregate_overall

__all__ = ["CaseEvaluation", "Verdict", "aggregate_overall"]
