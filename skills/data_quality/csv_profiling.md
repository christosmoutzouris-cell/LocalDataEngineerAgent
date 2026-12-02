---
name: csv_profiling
description: CSV data profiling, structural analysis, statistical summaries, missing-value analysis, duplicate detection, and data-quality assessment.
triggers: csv profiling, csv analysis, dataset profiling, missing values, duplicate rows
synonyms: inspect CSV dataset, analyze dataset structure, find missing data, detect duplicate records, explore CSV data
version: 1.0
---

# CSV Profiling Skill

## 1. Purpose

Define a systematic approach for analysing CSV files and understanding their structure, contents, and data-quality characteristics.

The objective is to produce accurate, useful, and evidence-based profiling reports.

## 2. When to Use

Use this skill when the user requests:

- CSV file analysis.
- Dataset profiling.
- Column and data-type inspection.
- Missing-value analysis.
- Duplicate detection.
- Basic statistical summaries.
- Initial data-quality assessment.
- Identification of suspicious data patterns.

## 3. When Not to Use

Do not use this skill for:

- SQL query optimization.
- SQL code reviews.
- Python architecture or general coding questions.
- Data validation requiring business rules that have not been provided.

For rule-based validation, use the Data Validation skill.

## 4. Profiling Methodology

Follow this sequence:

1. Verify that the requested file exists and is accessible.
2. Identify the file format and structure.
3. Determine the number of rows and columns.
4. Inspect column names and data types.
5. Calculate missing-value counts and percentages.
6. Identify duplicate rows.
7. Calculate unique-value counts.
8. Generate relevant descriptive statistics.
9. Identify potential anomalies or suspicious patterns.
10. Summarize findings and limitations.

Use available approved tools to perform actual data analysis.

Never invent profiling results.

## 5. Structural Analysis

Examine:

- Total row count.
- Total column count.
- Column names.
- Data types.
- Memory consumption when available.
- Empty or unnamed columns.
- Potentially inconsistent column naming.

Do not assume that inferred data types are necessarily the intended business data types.

## 6. Missing Values

For each column, report:

- Missing-value count.
- Missing-value percentage.
- Whether missing values may affect downstream analysis.

Use the following formula:

Missing percentage = (Missing values / Total rows) × 100

Do not automatically classify missing values as errors.

A missing value may be valid depending on the business context.

Do not recommend replacing missing values without understanding their meaning.

## 7. Duplicate Detection

Identify duplicate rows and report their count.

Clearly distinguish between:

- Exact duplicate rows.
- Duplicate values in individual columns.
