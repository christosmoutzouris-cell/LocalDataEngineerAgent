---
name: data_validation
description: Data validation, integrity checks, business-rule enforcement, anomaly detection, and data-quality assessment.
triggers: data validation, data integrity, business rules, schema validation
synonyms: check data consistency, validate dataset, detect invalid data, verify data integrity, check business rules
version: 1.0
---

# Data Validation Skill

## 1. Purpose

Define a systematic methodology for validating datasets against structural requirements, technical constraints, and explicitly defined business rules.

The objective is to identify invalid, inconsistent, incomplete, or suspicious data without modifying the source data unexpectedly.

## 2. When to Use

Use this skill when the user requests:

- Dataset validation.
- Data integrity checks.
- Business-rule validation.
- Detection of invalid records.
- Referential integrity checks.
- Schema compliance checks.
- Identification of inconsistent values.
- Data-quality reporting.
- Validation before database loading or ETL processing.

## 3. When Not to Use

Do not use this skill for:

- General CSV profiling without validation requirements.
- SQL query optimization.
- General Python programming questions.
- Data correction without explicit instructions.

For exploratory CSV analysis, use the CSV Profiling skill.

## 4. Validation Methodology

Follow this sequence:

1. Understand the dataset and its intended purpose.
2. Identify the source schema and expected data types.
3. Collect the applicable validation rules.
4. Identify mandatory and optional fields.
5. Validate data types and formats.
6. Check required fields and nullability.
7. Validate uniqueness constraints.
8. Check domain and range constraints.
9. Verify relationships and referential integrity.
10. Evaluate business rules.
11. Record validation failures.
12. Produce a structured validation report.

Do not invent business rules. Ask for clarification when required rules are missing.

## 5. Structural Validation

Check:

- Required columns exist.
- Unexpected columns are identified.
- Column names follow expected conventions.
- Data types match the expected schema.
- Required fields are populated.
- Values follow expected formats.

Distinguish between schema violations and optional structural differences.

## 6. Field-Level Validation

Apply appropriate checks to individual columns.

### Required Fields

- Identify missing values.
- Identify empty strings.
- Identify whitespace-only values.
- Verify mandatory fields are populated.

### Numeric Fields

- Validate numeric formats.
- Check minimum and maximum values.
- Identify values outside permitted ranges.
- Check integer requirements where applicable.

### Text Fields

- Validate permitted characters.
- Check minimum and maximum lengths.
- Identify inconsistent formatting.
- Validate values against allowed lists when provided.

### Date Fields

- Validate date formats.
- Identify invalid dates.
- Check permitted date ranges.
- Verify chronological relationships where required.

### Unique Fields

- Identify duplicate values.
- Validate uniqueness constraints.
- Distinguish technical uniqueness from business-key uniqueness.

## 