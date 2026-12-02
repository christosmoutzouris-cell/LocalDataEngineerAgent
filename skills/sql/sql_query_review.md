---
name: sql_query_review
description: Review SQL queries for correctness, readability, maintainability, security, and potential performance issues.
triggers: sql review, query review, sql correctness, stored procedure review, sql audit
synonyms: inspect SQL statement, review database query, check SQL syntax, validate SQL statement, audit stored procedure
version: 1.0
---

# SQL Query Review Skill

## 1. Purpose

Provide a structured review of SQL code to identify logical errors, potential bugs, maintainability problems, security risks, and performance concerns.

This skill focuses on reviewing existing SQL rather than rewriting queries exclusively for performance.

## 2. When to Use

Use this skill when the user requests:

- SQL code review.
- Query correctness verification.
- Identification of logical errors.
- SQL best-practice assessment.
- Review of stored procedures, views, and functions.
- Identification of SQL security vulnerabilities.
- Assessment of query maintainability.

## 3. When Not to Use

Do not use this skill for:

- Pure performance optimization requests.
- General database administration questions.
- Python code reviews.
- Data profiling unrelated to SQL code.

For performance-focused requests, use the SQL Optimization skill.

## 4. Review Methodology

Follow this sequence:

1. Identify the database engine and SQL dialect.
2. Understand the purpose of the query.
3. Examine the query structure.
4. Verify joins and relationships.
5. Review filtering conditions.
6. Examine aggregations and grouping.
7. Check NULL handling.
8. Identify potential logical errors.
9. Review transaction and concurrency considerations when relevant.
10. Examine security concerns.
11. Provide actionable recommendations.

## 5. Correctness Checks

### Joins

- Verify join conditions.
- Identify missing join predicates.
- Detect unintended row multiplication.
- Check whether INNER JOIN or OUTER JOIN is appropriate.

### Filtering

- Check WHERE and HAVING conditions.
- Identify incorrect AND/OR combinations.
- Examine NULL comparisons.
- Check date and time boundaries.
- Identify potentially incorrect implicit conversions.

### Aggregations

- Verify GROUP BY columns.
- Examine aggregate functions.
- Check for duplicate counting.
- Identify incorrect use of DISTINCT.
- Review window functions when present.

### NULL Handling

- Examine NULL comparisons.
- Review COALESCE, ISNULL, NVL, and equivalent functions.
- Check whether NULL values affect calculations or filtering.

### Data Modification

For INSERT, UPDATE, and DELETE statements:

- Examine WHERE conditions.
- Identify unintended broad modifications.
- Review transaction boundaries.
- Consider rollback and recovery requirements.
- Highlight destructive operations.

## 6. Security Review

Check for:

- SQL injection risks.
- Unsafe dynamic SQL.
- Hardcoded credentials or secrets.
- Excessive database permissions.
- Unsafe input concatenation.

Recommend parameterized queries where applicable.

## 7. Maintainability

Evaluate:

- Naming clarity.
- Readability.
- Consistent formatting.
- Code duplication.
- Unnecessary complexity.
- Appropriate use of CTEs and temporary tables.
- Documentation of complex business logic.

## 8. Review Classification

Classify findings using these severity levels:

- CRITICAL: Serious security vulnerabilities or high-risk data corruption.
- HIGH: Significant correctness or data integrity problems.
- MEDIUM: Potential bugs, maintainability issues, or meaningful performance concerns.
- LOW: Minor readability or style improvements.
- INFO: Suggestions and observations.

Do not exaggerate severity.

## 9. Expected Output

Structure the review as follows:

1. Overall assessment.
2. Critical and high-severity findings.
3. Medium and low-severity findings.
4. Detailed explanations.
5. Recommended corrections.
6. Revised SQL when appropriate.
7. Remaining assumptions or questions.

For every finding, identify the relevant SQL fragment whenever possible.

## 10. Quality Standard

A review must:

- Distinguish confirmed defects from potential risks.
- Explain why each finding matters.
- Avoid changing business logic without justification.
- Use database-specific syntax.
- Provide actionable corrections.
- Never claim that code has been executed or tested unless it actually has.
