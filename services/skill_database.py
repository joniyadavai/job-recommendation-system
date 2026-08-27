"""
services/skill_database.py
Extensible, dynamic skill database architecture supporting canonical taxonomies,
alias mapping, category classification, and runtime custom skill registration.
"""

import json
import os
from typing import Dict, List, Set, Optional, Tuple


class SkillDatabase:
    """
    Manages canonical skills taxonomy, alias mappings, and categorization.
    Supports extensible datasets (e.g., custom JSON, ESCO/O*NET structures).
    """

    def __init__(self, data_file_path: Optional[str] = None):
        self.canonical_skills: Set[str] = set()
        self.alias_to_canonical: Dict[str, str] = {}
        self.skill_to_category: Dict[str, str] = {}
        self.categories: Dict[str, List[str]] = {}

        if data_file_path and os.path.exists(data_file_path):
            self.load_from_json(data_file_path)
        else:
            default_path = os.path.join(
                os.path.dirname(os.path.dirname(__file__)), "data", "skills_database.json"
            )
            if os.path.exists(default_path):
                self.load_from_json(default_path)
            else:
                self._load_fallback_taxonomies()

    def load_from_json(self, file_path: str) -> None:
        """Loads categories and alias mappings from a JSON database file."""
        try:
            with open(file_path, "r", encoding="utf-8") as f:
                data = json.load(f)

            raw_categories = data.get("categories", {})
            for category_name, skill_list in raw_categories.items():
                if category_name not in self.categories:
                    self.categories[category_name] = []

                for item in skill_list:
                    canonical_name = item.get("name")
                    if not canonical_name:
                        continue

                    self.canonical_skills.add(canonical_name)
                    if canonical_name not in self.categories[category_name]:
                        self.categories[category_name].append(canonical_name)
                    self.skill_to_category[canonical_name] = category_name

                    # Add lowercased canonical name as alias
                    self.alias_to_canonical[canonical_name.lower()] = canonical_name

                    # Add explicit aliases
                    aliases = item.get("aliases", [])
                    for alias in aliases:
                        clean_alias = alias.strip().lower()
                        if clean_alias:
                            self.alias_to_canonical[clean_alias] = canonical_name

        except Exception as e:
            # If load fails, fall back to built-in dictionary
            self._load_fallback_taxonomies()

    def _load_fallback_taxonomies(self) -> None:
        """Fallback built-in dictionary in case JSON is unavailable."""
        builtin_skills = {
            "Python": ["python", "python3", "py"],
            "SQL": ["sql", "mysql", "postgresql", "sqlite"],
            "Pandas": ["pandas"],
            "NumPy": ["numpy"],
            "Machine Learning": ["machine learning", "ml"],
            "Deep Learning": ["deep learning", "dl"],
            "PyTorch": ["pytorch", "torch"],
            "TensorFlow": ["tensorflow", "tf"],
            "Scikit-Learn": ["scikit-learn", "scikit learn", "sklearn"],
            "Docker": ["docker"],
            "Kubernetes": ["kubernetes", "k8s"],
            "AWS": ["aws", "amazon web services"],
            "Git": ["git", "github", "gitlab"],
            "FastAPI": ["fastapi"],
            "React": ["react", "reactjs", "react.js"],
            "JavaScript": ["javascript", "js"],
            "TypeScript": ["typescript", "ts"],
            "Power BI": ["power bi", "powerbi"],
            "Tableau": ["tableau"],
            "Excel": ["excel", "ms excel"]
        }
        for name, aliases in builtin_skills.items():
            self.canonical_skills.add(name)
            self.alias_to_canonical[name.lower()] = name
            for alias in aliases:
                self.alias_to_canonical[alias.lower()] = name

    def register_skill(self, canonical_name: str, aliases: Optional[List[str]] = None, category: str = "Custom") -> None:
        """Dynamically registers a new canonical skill and its aliases at runtime."""
        clean_name = canonical_name.strip()
        if not clean_name:
            return

        self.canonical_skills.add(clean_name)
        self.skill_to_category[clean_name] = category
        if category not in self.categories:
            self.categories[category] = []
        if clean_name not in self.categories[category]:
            self.categories[category].append(clean_name)

        self.alias_to_canonical[clean_name.lower()] = clean_name
        if aliases:
            for alias in aliases:
                a_clean = alias.strip().lower()
                if a_clean:
                    self.alias_to_canonical[a_clean] = clean_name

    def get_canonical(self, alias_or_term: str) -> Optional[str]:
        """Looks up the canonical name for a given alias or term (case-insensitive)."""
        if not alias_or_term:
            return None
        return self.alias_to_canonical.get(alias_or_term.strip().lower())

    def get_all_canonical_skills(self) -> List[str]:
        """Returns sorted list of all unique canonical skills."""
        return sorted(list(self.canonical_skills))

    def get_all_aliases(self) -> List[str]:
        """Returns list of all registered alias strings sorted by length descending."""
        return sorted(list(self.alias_to_canonical.keys()), key=lambda x: len(x), reverse=True)

    def get_category_for_skill(self, skill_name: str) -> str:
        """Returns category name for a given skill or 'General'."""
        canonical = self.get_canonical(skill_name) or skill_name
        return self.skill_to_category.get(canonical, "General")


# Singleton instance for application-wide reuse
_global_skill_db: Optional[SkillDatabase] = None


def get_skill_database() -> SkillDatabase:
    """Returns or lazily initializes global SkillDatabase instance."""
    global _global_skill_db
    if _global_skill_db is None:
        _global_skill_db = SkillDatabase()
    return _global_skill_db
