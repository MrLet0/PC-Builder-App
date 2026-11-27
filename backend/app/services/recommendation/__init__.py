"""Модуль подбора, оценки и сравнения сборок ПК."""

from app.services.recommendation.generator import BuildGenerator
from app.services.recommendation.analysis import analyze_build, build_comparison

__all__ = ["BuildGenerator", "analyze_build", "build_comparison"]
