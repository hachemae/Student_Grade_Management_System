# Architecture Documentation

## Overview

The Student Grade Management System follows a **layered architecture** with strict separation of concerns.

## Architecture Layers

```
┌─────────────────────────────────────────────────────────────┐
│                   PRESENTATION LAYER                         │
│  (PySide6 GUI: Windows, Dialogs, Tables, Forms)             │
└────────────────────┬────────────────────────────────────────┘
                     │
                     │ Uses
                     ▼
┌─────────────────────────────────────────────────────────────┐
│                   APPLICATION LAYER                          │
│  (Use Cases / Services - orchestrates business logic)        │
└────────────────────┬────────────────────────────────────────┘
                     │
                     │ Uses
                     ▼
┌─────────────────────────────────────────────────────────────┐
│                   DOMAIN LAYER                               │
│  (Business Logic - grading calculations and rules)           │
└────────────────────┬────────────────────────────────────────┘
                     │
                     │ Uses
                     ▼
┌─────────────────────────────────────────────────────────────┐
│                   DATA ACCESS LAYER                          │
│  (Repository Pattern - abstracts database)                   │
└────────────────────┬────────────────────────────────────────┘
                     │
                     │ Persists to
                     ▼
┌─────────────────────────────────────────────────────────────┐
│                   DATABASE LAYER                             │
│  (SQLite with SQLAlchemy ORM)                               │
└─────────────────────────────────────────────────────────────┘
```

## Design Patterns

### Strategy Pattern - Grading Systems
Two independent grading system implementations:
- `PercentageGradingSystem` (higher is better)
- `CollegeNumericalGradingSystem` (lower is better)

### Repository Pattern - Data Access
Abstracts database operations from business logic.

### Service Layer Pattern - Use Cases
Orchestrates operations across multiple repositories and domain logic.

## Technology Stack

- **Language:** Python 3.11+
- **GUI:** PySide6 (Qt6)
- **Database:** SQLite + SQLAlchemy
- **Testing:** pytest

## Key Principles

1. **Dependency Inversion:** High-level modules don't depend on low-level modules
2. **Single Responsibility:** Each class has one reason to change
3. **Open/Closed:** Open for extension, closed for modification
4. **Separation of Concerns:** Clear boundaries between layers

For more details, see [Stage 1 Analysis](../README.md).
