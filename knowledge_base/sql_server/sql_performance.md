# SQL Server Performance Guide

## Indexes

Indexes improve SQL Server query performance by reducing
the amount of data that must be scanned.

Clustered indexes determine the physical organization
of rows in a table.

Nonclustered indexes maintain separate structures that
contain indexed columns and references to the underlying rows.

## Execution Plans

Execution plans describe how SQL Server executes a query.

They help identify expensive operations such as table scans,
index scans, key lookups and inefficient joins.

Actual execution plans contain runtime information.

## Statistics

Statistics help the SQL Server query optimizer estimate
the number of rows returned by query operations.

Outdated statistics can lead to inefficient execution plans.