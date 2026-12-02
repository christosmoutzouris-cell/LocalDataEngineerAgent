
from pathlib import Path

import pytest

from core.skills_loader import SkillsLoader


# Locate the project's skills directory relative to this test file.
PROJECT_ROOT = Path(__file__).resolve().parent.parent
SKILLS_DIR = PROJECT_ROOT / "skills"


@pytest.fixture
def loader():
    """
    Create a SkillsLoader instance for the real project skills.

    The fixture is reused by tests that need access to registered skills.
    """
    return SkillsLoader(SKILLS_DIR)


def test_discover_all_skills(loader):
    """Verify that all five registered skills are discovered."""

    skills = loader.list_skills()

    assert len(skills) == 5


def test_discover_expected_skill_names(loader):
    """Verify that the expected skill identifiers are available."""

    skill_ids = {
        skill["id"]
        for skill in loader.list_skills()
    }

    assert skill_ids == {
        "sql_optimization",
        "sql_query_review",
        "python_best_practices",
        "csv_profiling",
        "data_validation",
    }


def test_select_sql_optimization(loader):
    """Verify that SQL performance requests select SQL Optimization."""

    selected = loader.select_skills(
        "Optimize this SQL query and examine its execution plan"
    )

    assert selected == ["sql_optimization"]


def test_select_csv_profiling(loader):
    """Verify that CSV profiling requests select CSV Profiling."""

    selected = loader.select_skills(
        "Profile this CSV and identify missing values"
    )

    assert selected == ["csv_profiling"]


def test_select_data_validation(loader):
    """Verify that data validation requests select Data Validation."""

    selected = loader.select_skills(
        "Perform data validation and check business rules"
    )

    assert selected == ["data_validation"]


def test_select_python_best_practices(loader):
    """Verify that Python development requests select Python Best Practices."""

    selected = loader.select_skills(
        "Help me with Python debugging"
    )

    assert selected == ["python_best_practices"]


def test_select_multiple_skills(loader):
    """Verify that a request can select more than one relevant skill."""

    # Both phrases explicitly match registered skill triggers.
    selected = loader.select_skills(
        "Perform a SQL review and investigate query performance"
    )

    # Both SQL skills should be selected.
    assert set(selected) == {
        "sql_optimization",
        "sql_query_review",
    }


def test_empty_input_returns_no_skills(loader):
    """Empty input should not select any skills."""

    assert loader.select_skills("") == []
    assert loader.select_skills("   ") == []


def test_load_existing_skill(loader):
    """Verify that a registered skill's instructions can be loaded."""

    instructions = loader.load_skill("sql_optimization")

    assert isinstance(instructions, str)
    assert "SQL Optimization Skill" in instructions
    assert len(instructions) > 0


def test_load_unknown_skill_raises_error(loader):
    """Unknown skill identifiers must be rejected."""

    with pytest.raises(ValueError, match="Unknown skill"):
        loader.load_skill("nonexistent_skill")


def test_load_relevant_skills(loader):
    """Verify that relevant instructions are returned together."""

    instructions = loader.load_relevant_skills(
        "Profile this CSV and identify missing values"
    )

    assert "CSV Profiling Skill" in instructions
    assert "Data Validation Skill" not in instructions


def test_no_relevant_skill_returns_empty_string(loader):
    """General requests should not load specialist instructions."""

    instructions = loader.load_relevant_skills(
        "Tell me a joke"
    )

    assert instructions == ""


def test_select_skills_returns_matching_skill_first(loader):
    """Skills with more matching triggers should appear first."""

    # Retrieve the configured SkillsLoader.
    loader = loader

    # Provide a request containing multiple SQL optimization triggers.
    result = loader.select_skills(
        "SQL optimization and query performance"
    )

    # SQL Optimization should be selected.
    assert result[0] == "sql_optimization"


def test_select_skills_does_not_match_partial_words(loader):
    """A trigger must not match inside a larger word."""

    # Retrieve the configured SkillsLoader.
    loader = loader

    # 'pythonic' must not match the trigger 'python'.
    result = loader.select_skills("Write pythonic code")

    # No skill should be selected.
    assert result == []


def test_select_skills_is_case_insensitive(loader):
    """Trigger matching must ignore uppercase and lowercase differences."""

    # Retrieve the configured SkillsLoader.
    loader = loader

    # Use uppercase words in the request.
    result = loader.select_skills("SQL OPTIMIZATION")

    # SQL Optimization must still be selected.
    assert result == ["sql_optimization"]


def test_select_skills_returns_empty_for_unrelated_request(loader):
    """Unrelated requests must not load specialist skills."""

    # Retrieve the configured SkillsLoader.
    loader = loader

    # Provide a request unrelated to the available skills.
    result = loader.select_skills("Tell me a joke")

    # No specialist skills should be selected.
    assert result == []

def test_select_skill_using_synonym(loader):
    """Verify that synonyms can select the appropriate skill."""

    # Provide a request that does not use the original triggers.
    result = loader.select_skills(
        "Improve query speed"
    )

    # SQL Optimization should be selected through its synonym.
    assert result[0] == "sql_optimization"


def test_select_skill_using_data_quality_synonym(loader):
    """Verify that data quality synonyms are recognized."""

    # Use a natural-language variation.
    result = loader.select_skills(
        "Check data consistency"
    )

    # Data Validation should be selected.
    assert result[0] == "data_validation"


def test_select_skills_with_scores_returns_details(loader):
    """Verify that detailed skill selection information is returned."""

    # Request a task matching SQL Optimization.
    results = loader.select_skills_with_scores(
        "Optimize SQL query performance"
    )

    # At least one skill should match.
    assert len(results) >= 1

    # SQL Optimization should be the first selected skill.
    assert results[0]["id"] == "sql_optimization"

    # The skill should have a positive score.
    assert results[0]["score"] > 0

    # Matching keyword information should be available.
    assert len(results[0]["matched_keywords"]) > 0

    # The skill document path should be included.
    assert results[0]["path"].endswith("sql_optimization.md")


def test_select_skills_with_scores_identifies_synonyms(loader):
    """Verify that matched synonyms are identified separately."""

    # Use a synonym instead of an original trigger.
    results = loader.select_skills_with_scores(
        "Improve query speed"
    )

    # SQL Optimization should be selected.
    assert results[0]["id"] == "sql_optimization"

    # Retrieve the matching keyword details.
    matched = results[0]["matched_keywords"]

    # At least one keyword must be identified as a synonym.
    assert any(
        item["source"] == "synonym"
        for item in matched
    )


def test_select_skills_with_scores_returns_empty_for_invalid_input(loader):
    """Verify that invalid input produces no skill results."""

    # Empty input should return an empty list.
    assert loader.select_skills_with_scores("") == []

    # None should also return an empty list.
    assert loader.select_skills_with_scores(None) == []


def test_select_skills_preserves_original_interface(loader):
    """Verify backward compatibility of the original method."""

    # Retrieve the detailed selection results.
    detailed_results = loader.select_skills_with_scores(
        "Optimize SQL query performance"
    )

    # Retrieve the original list of skill identifiers.
    original_results = loader.select_skills(
        "Optimize SQL query performance"
    )

    # Both methods should return the same skill ordering.
    assert original_results == [
        item["id"]
        for item in detailed_results
    ]
