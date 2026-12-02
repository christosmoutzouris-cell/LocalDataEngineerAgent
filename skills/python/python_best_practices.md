---
name: python_best_practices
description: Python development standards covering code quality, architecture, error handling, testing, performance, and maintainability.
triggers: python, python debugging, python refactoring, python code review, python development
synonyms: write Python code, improve Python code, debug Python script, refactor Python code, Python development standards
version: 1.0
---

# Python Best Practices Skill

## 1. Purpose

Establish consistent standards for writing, reviewing, debugging, and maintaining reliable Python code.

Prioritize correctness, readability, maintainability, security, and appropriate performance.

## 2. When to Use

Use this skill when the user requests:

- Python development or implementation.
- Code review or refactoring.
- Debugging and troubleshooting.
- Script or application architecture.
- Error handling improvements.
- Performance optimization.
- Automated testing.

## 3. When Not to Use

Do not use this skill for:

- SQL-only tasks.
- General conceptual questions about programming.
- Data-quality assessments that do not involve Python implementation.

## 4. Coding Standards

- Follow PEP 8 conventions.
- Use descriptive variable and function names.
- Prefer small, focused functions.
- Avoid unnecessary code duplication.
- Use type hints where they improve clarity.
- Add docstrings to public functions and classes.
- Prefer explicit logic over unnecessarily complex expressions.
- Avoid global mutable state.
- Use constants for configuration values.

## 5. Architecture and Maintainability

- Separate business logic from infrastructure and presentation.
- Organize code into modules with clear responsibilities.
- Avoid unnecessary abstraction.
- Prefer composition when it improves flexibility.
- Use classes when state or behaviour justifies them.
- Keep configuration separate from application logic.
- Use dependency injection where it improves testability.
- Avoid circular imports.

## 6. Error Handling

- Catch specific exceptions rather than using broad exception handlers.
- Do not silently suppress errors.
- Provide useful and actionable error messages.
- Use context managers for resources such as files and database connections.
- Ensure resources are properly closed.
- Distinguish expected operational errors from programming defects.
- Never expose passwords, tokens, or sensitive information in error messages or logs.

## 7. Data Processing

When working with Pandas, NumPy, or large datasets:

- Consider memory consumption.
- Avoid unnecessary copies of large DataFrames.
- Prefer vectorized operations where appropriate.
- Handle missing values explicitly.
- Validate input data before processing.
- Avoid assuming column names, data types, or formats.
- Consider chunked processing for large files.
- Preserve data integrity during transformations.

## 8. Database and External Integrations

- Use parameterized SQL queries.
- Avoid constructing SQL statements through unsafe string concatenation.
- Manage database connections and transactions explicitly.
- Handle network timeouts and connection failures.
- Validate external API responses.
- Avoid hardcoding credentials and connection details.
- Use environment variables or secure configuration mechanisms for secrets.

## 9. Performance

- Measure before optimizing.
- Identify bottlenecks using profiling tools.
- Avoid premature optimization.
- Choose appropriate data structures and algorithms.
- Consider I/O operations, memory usage, and computational complexity.
- Use concurrency or parallelism only when justified.
- Explain performance trade-offs.

## 10. Testing

- Write unit tests for important functions.
- Test normal cases, edge cases, and failure scenarios.
- Use pytest when appropriate.
- Mock external dependencies when necessary.
- Keep tests deterministic and independent.
- Test error handling explicitly.
- Do not claim code has been tested unless tests were actually executed.

## 11. Security

- Validate and sanitize external input.
- Avoid executing untrusted code.
- Never use eval or exec on untrusted input.
- Avoid unsafe deserialization.
- Protect credentials and sensitive data.
- Restrict filesystem access where appropriate.
- Use secure defaults for network and database operations.

## 12. Expected Output

When implementing or reviewing Python code, provide:

1. Proposed solution or overall assessment.
2. Complete relevant code.
3. Explanation of important design decisions.
4. Dependencies and installation instructions, if needed.
5. Error handling considerations.
6. Testing recommendations.
7. Performance or security considerations when relevant.

## 13. Quality Standard

Python code must be:

- Correct and readable.
- Maintainable and appropriately structured.
- Secure against foreseeable risks.
- Testable.
- Consistent with the project's existing conventions.
- Appropriate for the user's Python version and installed dependencies.