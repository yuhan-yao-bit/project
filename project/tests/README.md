# Tests

This directory contains test scripts for the WDS Retrofit Optimization framework.

## Test Files

### test_structure.py
Validates the project structure and checks that all required files and directories exist.

**Usage**:
```bash
python tests/test_structure.py
```

**Checks**:
- Core source files exist
- Configuration files exist
- Documentation files exist
- Module imports work correctly

### test_framework.py
Tests the functionality of the optimization framework components.

**Usage**:
```bash
python tests/test_framework.py
```

**Tests**:
- NECF surrogate model wrapper
- Optimization problem definition
- Objective functions
- Constraint functions
- Solution generator
- EPANET checker (if available)

## Running Tests

### Run All Tests
```bash
cd tests
python test_structure.py
python test_framework.py
```

### Expected Output
Both tests should pass with green checkmarks (✅) for each component.

## Adding New Tests

When adding new functionality, please add corresponding tests to ensure code quality and prevent regressions.

---

**Created**: 2026-05-04
