
import re
from pathlib import Path


class SkillsLoader:
    """
    Discovers, validates, and loads skills from the project's skills directory.

    A skill is a Markdown file containing:
    - Metadata (name, description, triggers, version).
    - Instructions that guide the AI agent.

    This class only loads instructions. It does not execute code.
    """

    def __init__(self, skills_dir: Path):
        # Convert the supplied directory to an absolute, normalized path.
        # This makes subsequent path checks more reliable.
        self.skills_dir = Path(skills_dir).resolve()

        # The registry is the central index containing the available skills.
        self.registry_file = self.skills_dir / "SKILL.md"

        # Ensure that the skills directory actually exists.
        if not self.skills_dir.is_dir():
            raise FileNotFoundError(
                f"Skills directory not found: {self.skills_dir}"
            )

        # Ensure that the central registry exists.
        if not self.registry_file.is_file():
            raise FileNotFoundError(
                f"Skills registry not found: {self.registry_file}"
            )

        # Discover and validate all registered skills during initialization.
        # The resulting dictionary is kept in memory for subsequent requests.
        self.skills = self._discover_skills()

    @staticmethod
    def _parse_frontmatter(content: str) -> tuple[dict, str]:
        """
        Separate Markdown metadata from the actual skill instructions.

        Example:

        ---
        name: sql_optimization
        description: SQL query optimization
        triggers: sql, optimization
        version: 1.0
        ---

        # SQL Optimization Skill

        Instructions...

        Returns:
            A tuple containing:
            1. Metadata dictionary.
            2. Markdown instructions.
        """

        # Match the metadata between the opening and closing --- markers.
        # The remaining content is treated as the skill instructions.
        # Remove leading whitespace and a possible UTF-8 BOM.
        # This allows skill files to start with blank lines.
        content = content.lstrip("\ufeff \t\r\n")
        
        # Extract the metadata section and the Markdown instructions.
        match = re.match(
            r"\A---\s*\n(.*?)\n---\s*\n?(.*)\Z",
            content,
            re.DOTALL,
        )

        # Reject files that do not follow the expected metadata structure.
        if not match:
            raise ValueError("Invalid skill front matter.")

        metadata = {}

        # Read metadata one line at a time.
        for line in match.group(1).splitlines():

            # Ignore empty lines.
            if not line.strip():
                continue

            # Every metadata entry must contain a colon.
            if ":" not in line:
                raise ValueError(
                    f"Invalid metadata line: {line}"
                )

            # Split only at the first colon.
            # This allows descriptions to contain additional colons.
            key, value = line.split(":", 1)

            key = key.strip()
            value = value.strip()

            # Both the metadata field name and its value are required.
            if not key or not value:
                raise ValueError(
                    f"Invalid metadata entry: {line}"
                )

            # Prevent duplicate metadata fields from silently overwriting
            # previously read values.
            if key in metadata:
                raise ValueError(
                    f"Duplicate metadata field: {key}"
                )

            metadata[key] = value

        # Return metadata separately from the Markdown instructions.
        return metadata, match.group(2).strip()


    def load_skills_by_ids(self, skill_ids: list[str]) -> str:
        """
        Load skill instructions using previously selected skill IDs.
    
        This avoids repeating the skill-selection process.
        """
    
        # Reject invalid input.
        if not isinstance(skill_ids, list):
            raise ValueError("Skill IDs must be provided as a list.")
    
        # Store the instructions of the selected skills.
        instruction_blocks = []
    
        # Process each selected skill identifier.
        for skill_id in skill_ids:
    
            # Verify that the requested skill exists.
            if skill_id not in self.skills:
                raise ValueError(f"Unknown skill ID: {skill_id}")
    
            # Retrieve the skill metadata.
            skill = self.skills[skill_id]
    
            # Add the skill name and instructions to the context.
            instruction_blocks.append(
                f"## Skill: {skill['name']}\n\n"
                f"{skill['instructions']}"
            )
    
        # Return all selected skill instructions as one string.
        return "\n\n".join(instruction_blocks)


    def _discover_skills(self) -> dict:
        """
        Read the central registry and discover all registered skill files.

        Each discovered skill is validated before being added to the
        in-memory skills dictionary.
        """
  
        # Read the registry using UTF-8 to support international characters.
        registry = self.registry_file.read_text(encoding="utf-8")

        # This dictionary will contain all validated skills.
        skills = {}

        # Find skill entries in SKILL.md.
        # Each entry must contain Name, File, Description, and Use when.
        entries = re.findall(
            r"(?ms)^- Name:\s*(.+?)\s*\n"
            r"\s*- File:\s*(.+?)\s*\n"
            r"\s*- Description:\s*(.+?)\s*\n"
            r"\s*- Use when:\s*(.+?)(?=\n\s*\n|\Z)",
            registry,
        )

        # An empty registry or an incorrectly formatted registry
        # should not silently produce an agent with no skills.
        if not entries:
            raise ValueError(
                "No valid skill entries found in SKILL.md."
            )

        # Process every registered skill.
        for name, relative_path, description, use_when in entries:

            # Resolve the registered relative path to an absolute path.
            skill_path = (
                self.skills_dir / relative_path.strip()
            ).resolve()

            # Require skills to be stored inside a category directory,
            # such as sql/, python/, or data_quality/.
            if skill_path.parent == self.skills_dir:
                raise ValueError(
                    f"Skill must be inside a category directory: {relative_path}"
                )

            # Security check: prevent paths from escaping the skills folder.
            # For example, ../AGENTS.md must never be accepted as a skill.
            if self.skills_dir not in skill_path.parents:
                raise ValueError(
                    f"Skill path outside skills directory: {relative_path}"
                )

            # Verify that the registered file exists.
            if not skill_path.is_file():
                raise FileNotFoundError(
                    f"Skill file not found: {skill_path}"
                )

            # Read the skill document.
            content = skill_path.read_text(encoding="utf-8")

            # Separate metadata from the actual instructions.
            metadata, instructions = self._parse_frontmatter(content)
            
                    # Convert comma-separated synonyms into a normalized list.
        
            synonyms = [
                synonym.strip().lower()
                for synonym in metadata.get("synonyms", "").split(",")
                if synonym.strip()
            ]

            # Every skill must provide these four metadata fields.
            required_fields = {
                "name",
                "description",
                "triggers",
                "version",
            }

            # Calculate which required fields are missing.
            missing_fields = required_fields - metadata.keys()

            # Reject incomplete skill definitions.
            if missing_fields:
                raise ValueError(
                    f"Missing metadata in {relative_path}: "
                    f"{', '.join(sorted(missing_fields))}"
                )

            # Use the metadata name as the unique internal skill identifier.
            skill_id = metadata["name"]

            # Prevent two different files from registering the same skill ID.
            if skill_id in skills:
                raise ValueError(
                    f"Duplicate skill name: {skill_id}"
                )

            # Convert the comma-separated trigger string into a list.
            # Lowercase normalization makes matching case-insensitive.
            triggers = [
                trigger.strip().lower()
                for trigger in metadata["triggers"].split(",")
                if trigger.strip()
            ]

            # A skill without triggers cannot participate in keyword selection.
            if not triggers:
                raise ValueError(
                    f"Skill has no triggers: {skill_id}"
                )

            # Store all information required to use this skill.
            skills[skill_id] = {
                "name": name.strip(),
                "description": description.strip(),
                "use_when": use_when.strip(),
                "path": skill_path,
                "triggers": triggers,
                "synonyms": synonyms,
                "instructions": instructions,
                "version": metadata["version"],
            }

        # Return the complete collection of discovered skills.
        return skills

    def list_skills(self) -> list[dict]:
        """
        Return skill metadata without returning the full instructions.

        This is useful for displaying available skills or debugging discovery.
        """

        return [
            {
                "id": skill_id,
                "name": skill["name"],
                "description": skill["description"],
                "triggers": skill["triggers"],
                "version": skill["version"],
            }
            for skill_id, skill in self.skills.items()
        ]

    def load_skill(self, skill_id: str) -> str:
        """
        Load the full instructions of one specific skill.

        Only skills already discovered through the registry can be loaded.
        """

        # Reject unknown skill identifiers.
        if skill_id not in self.skills:
            raise ValueError(f"Unknown skill: {skill_id}")

        # Return the Markdown instructions without the metadata.
        return self.skills[skill_id]["instructions"]


    def select_skills_with_scores(self, user_input: str) -> list[dict]:
        """
        Select relevant skills and return detailed matching information.

        Returns:
            A list containing:
            - id: Skill identifier.
            - name: Human-readable skill name.
            - score: Total matching score.
            - matched_keywords: Matched triggers and synonyms.
            - path: Skill document location.
        """

        # Reject invalid or empty input.
        if not isinstance(user_input, str) or not user_input.strip():
            return []

        # Normalize the user request for case-insensitive matching.
        text = user_input.lower()

        # Store detailed results for every matching skill.
        results = []

        # Examine every discovered skill.
        for skill_id, skill in self.skills.items():

            # Initialize the current skill's score.
            score = 0

            # Store details about the keywords that matched.
            matched_keywords = []

            # Examine original triggers and synonyms separately.
            keyword_groups = [
                ("trigger", skill["triggers"]),
                ("synonym", skill["synonyms"]),
            ]

            # Process both keyword groups.
            for source, keywords in keyword_groups:

                # Examine every keyword in the current group.
                for keyword in keywords:

                    # Normalize the keyword.
                    normalized_keyword = keyword.lower().strip()

                    # Escape special regular-expression characters.
                    escaped_keyword = re.escape(normalized_keyword)

                    # Require complete word or phrase boundaries.
                    pattern = rf"(?<!\w){escaped_keyword}(?!\w)"

                    # Find every occurrence in the user request.
                    matches = re.findall(pattern, text)

                    # Ignore keywords that were not found.
                    if not matches:
                        continue

                    # Calculate the score for this keyword.
                    keyword_score = len(matches) * 3

                    # Add the keyword score to the skill's total.
                    score += keyword_score

                    # Record why this keyword contributed to the score.
                    matched_keywords.append({
                        "keyword": normalized_keyword,
                        "source": source,
                        "occurrences": len(matches),
                        "score": keyword_score,
                    })

            # Include only skills with at least one matching keyword.
            if score > 0:

                # Store the complete selection result.
                results.append({
                    "id": skill_id,
                    "name": skill["name"],
                    "score": score,
                    "matched_keywords": matched_keywords,
                    "path": str(skill["path"]),
                })

        # Sort skills by descending score.
        # Stable sorting preserves discovery order when scores are equal.
        results.sort(
            key=lambda item: item["score"],
            reverse=True,
        )

        # Return the ranked results with their matching details.
        return results


    def select_skills(self, user_input: str) -> list[str]:
        """
        Select relevant skills using scored keyword matching.

        This method preserves the original public interface.
        """

        # Retrieve the detailed skill selection results.
        results = self.select_skills_with_scores(user_input)

        # Return only skill identifiers for backward compatibility.
        return [
            result["id"]
            for result in results
        ]

    
    # def select_skills(self, user_input: str) -> list[str]:
    #     """
    #     Select relevant skills using scored keyword matching.
    
    #     Each matched trigger contributes to the skill's score.
    #     Skills are returned in descending score order.
    #     """
    
    #     # Reject invalid or empty user input.
    #     if not isinstance(user_input, str) or not user_input.strip():
    #         return []
    
    #     # Normalize the input to lowercase for case-insensitive matching.
    #     text = user_input.lower()
    
    #     # Store the score of every skill that matches the request.
    #     skill_scores = {}
    
    #     # Examine all available skills.
    #     for skill_id, skill in self.skills.items():
    
    #         # Start each skill with a score of zero.
    #         score = 0
    
    #         # Combine triggers and synonyms into one matching collection.
    #         keywords = skill["triggers"] + skill["synonyms"]
            
    #         # Examine every trigger and synonym.
    #         for trigger in keywords:
    
    #             # Normalize the trigger.
    #             normalized_trigger = trigger.lower().strip()
    
    #             # Escape special regex characters in the trigger.
    #             escaped_trigger = re.escape(normalized_trigger)
    
    #             # Match the complete phrase, not part of a larger word.
    #             pattern = rf"(?<!\w){escaped_trigger}(?!\w)"
    
    #             # Count how many times the trigger appears in the input.
    #             matches = re.findall(pattern, text)
    
    #             # Give three points for every exact phrase match.
    #             score += len(matches) * 3
    
    #         # Keep only skills with at least one matching trigger.
    #         if score > 0:
    #             skill_scores[skill_id] = score
    
    #     # Sort skills by descending score.
    #     # Python's stable sorting preserves discovery order for ties.
    #     ranked_skills = sorted(
    #         skill_scores.items(),
    #         key=lambda item: item[1],
    #         reverse=True,
    #     )
    
    #     # Return only skill identifiers, keeping the public interface unchanged.
    #     return [
    #         skill_id
    #         for skill_id, score in ranked_skills
    #     ]
    


    def load_relevant_skills(self, user_input: str) -> str:
        """
        Select relevant skills and load their instructions.
        """
    
        # Select skills using the existing matching mechanism.
        selected_skill_ids = self.select_skills(user_input)
    
        # Load instructions using the selected identifiers.
        return self.load_skills_by_ids(selected_skill_ids)

