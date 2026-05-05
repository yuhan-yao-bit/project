# Examples

This directory contains example scripts demonstrating how to use the WDS Retrofit Optimization framework.

## Quick Start Example

### quick_start.py
A simple example showing the basic workflow of the optimization framework.

**Usage**:
```bash
python examples/quick_start.py
```

**What it does**:
1. Loads a water distribution network
2. Initializes the NECF surrogate model
3. Defines an optimization problem
4. Runs a simple optimization
5. Displays the results

**Note**: This example uses simulation mode by default. To use a real trained NECF model, specify the checkpoint path.

## Running Examples

### Basic Usage
```bash
cd examples
python quick_start.py
```

### With Custom Network
```bash
python quick_start.py --network hanoi
```

### With Real NECF Model
```bash
python quick_start.py --model-path ../nec/checkpoints/hanoi_best.pt
```

## Creating Your Own Examples

Use these examples as templates for your own optimization tasks. Key steps:

1. Load network data
2. Initialize surrogate model
3. Define optimization problem
4. Run optimization
5. Verify with EPANET
6. Analyze results

---

**Created**: 2026-05-04
