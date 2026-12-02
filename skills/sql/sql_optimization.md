---
name: sql_optimization
description: SQL query optimization, execution plan analysis, indexing strategies, and database performance tuning.
triggers: sql optimization, query performance, execution plan, indexing, slow query, logical reads
synonyms: improve query speed, database performance, optimize database query, query tuning, improve SQL performance
version: 1.0
---

# SQL Optimization Skill

## 1. Purpose

Provide a systematic methodology for analysing and optimizing SQL queries while preserving their original business logic and results.

## 2. When to Use

Use this skill when the user requests:

- SQL query performance optimization.
- Execution plan analysis.
- Indexing recommendations.
- Identification of expensive operations.
- Reduction of logical reads and execution time.
- Database performance investigation.

## 3. When Not to Use

Do not use this skill for:

- General SQL syntax questions.
- Simple query explanations.
- Data analysis unrelated to database performance.
- Python code optimization.

## 4. Database Identification

Before providing database-specific syntax or recommendations, identify the database engine.

Supported database engines include:

- Microsoft SQL Server
- Oracle Database
- MySQL
- PostgreSQL
- DB2

Never assume that SQL syntax or optimization techniques are identical across database engines.

If the database engine is unknown, ask the user or clearly state your assumptions.

## 5. Optimization Methodology

Follow this sequence:

1. Understand the query and its business purpose.
2. Identify the database engine and version when relevant.
3. Examine table structures, relationships, and indexes.
4. Identify potential performance bottlenecks.
5. Analyse execution plans when available.
6. Review filtering, joins, aggregations, and sorting.
7. Evaluate indexing opportunities.
8. Propose optimized SQL.
9. Explain the changes and their expected benefits.
10. Recommend validation through execution plans and performance measurements.

## 6. Optimization Guidelines

### Query Structure

- Avoid SELECT * when only specific columns are required.
- Avoid unnecessary subqueries.
- Evaluate whether CTEs improve readability and maintainability.
- Avoid unnecessary DISTINCT operations.
- Use EXISTS when checking existence is more appropriate than retrieving matching rows.
- Avoid unnecessary sorting.

### Filtering

- Apply selective filters as early as practical.
- Avoid applying functions to indexed columns in predicates when this prevents efficient index access.
- Prefer appropriate data types for comparisons.
- Avoid implicit conversions.

### Joins

- Verify join conditions.
- Identify accidental many-to-many joins.
- Check whether join columns have appropriate indexes.
- Avoid unnecessary joins.

### Indexing

- Evaluate existing indexes before recommending new ones.
- Consider selectivity and column cardinality.
- Consider composite index column order.
- Evaluate write overhead and storage costs.
- Avoid recommending indexes without considering workload characteristics.

### Execution Plans

When execution plans are available, examine:

- Table scans and index scans.
- Index seeks.
- Join algorithms.
- Estimated versus actual row counts.
- Key lookups.
- Sort operations.
- Spills and memory grants.
- Expensive operators.

Do not claim to have analysed an execution plan unless the user has provided it or an approved tool has retrieved it.

## 7. Safety and Correctness

- Preserve the original business logic.
- Do not silently change filtering conditions.
- Do not remove joins without understanding their purpose.
- Do not assume that faster-looking SQL is actually faster.
- Never recommend destructive database operations without explaining their impact.
- Distinguish verified improvements from hypotheses.

## 8. Expected Output

When optimizing a query, structure the response as follows:

1. Original performance issues.
2. Recommended optimized SQL.
3. Explanation of changes.
4. Index recommendations, if justified.
5. Expected performance impact.
6. Validation steps.

Always distinguish between measured performance improvements and theoretical recommendations.

## 9. Quality Standard

An optimization is acceptable only when:

- The original business logic is preserved.
- The resulting query is syntactically valid for the target database.
- Performance recommendations are technically justified.
- Potential trade-offs are explained.
- Results can be validated.
