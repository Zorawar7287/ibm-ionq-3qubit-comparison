# IBM vs IonQ: 3-Qubit Parameterized Ansatz Comparison

**Summer Project** – Hardware-level comparative study between IBM Quantum and IonQ systems.

## Key Results

| Metric              | IBM Kingston     | IonQ             | Winner |
|---------------------|------------------|------------------|--------|
| Transpiled Depth    | 28               | **6**            | IonQ |
| Total Gates         | 44               | **12**           | IonQ |
| Hellinger Fidelity  | **0.9966**       | 0.9953           | IBM |
| Wall Time           | ~7.3s            | ~6.8s            | Similar |

**Main Insight**: IonQ’s all-to-all connectivity dramatically reduces circuit complexity.

## Files
- `3-qubit-project.ipynb` – Full notebook with code and plots
- `3-qubit-project.py` – Standalone Python script

Built with Qiskit, IBM Runtime, and qiskit-ionq.

---
*Made for Quantum Development Challenge application.*
