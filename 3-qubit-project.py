from qiskit import QuantumCircuit
from qiskit.circuit import Parameter
from qiskit.transpiler import generate_preset_pass_manager
from qiskit.visualization import plot_histogram
from qiskit.quantum_info import hellinger_fidelity
from qiskit_aer import AerSimulator
import numpy as np
import matplotlib.pyplot as plt
import time
from collections import Counter

print("=== Parameterized 3-Qubit Ansatz Comparison (IBM vs IonQ) ===\n")

# ==================== 1. CIRCUIT ====================
theta = Parameter('θ')
phi = Parameter('φ')

qc = QuantumCircuit(3, name="3Q_Parameterized_Ansatz")
qc.rx(theta, 0)
qc.ry(phi, 1)
qc.rz(theta, 2)
qc.cx(0, 1)
qc.cx(1, 2)
qc.cx(2, 0)          # stresses connectivity
qc.rx(theta, 1)
qc.ry(phi, 2)
qc.measure_all()

# Bind parameters (easy to change)
params = {theta: np.pi/4, phi: np.pi/3}
bound_qc = qc.assign_parameters(params)

print("Original circuit depth:", bound_qc.depth())
print("Parameters used: θ = π/4, φ = π/3\n")

# ==================== IDEAL (Noiseless) ====================
print("=== Running Ideal Simulation ===")
sim = AerSimulator()
ideal_job = sim.run(bound_qc, shots=2048)
ideal_counts = ideal_job.result().get_counts()
print("Ideal counts:", ideal_counts)

# ==================== 2. IBM ====================
print("\n=== Running on IBM ===")
from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2 as Sampler

service = QiskitRuntimeService()
backend_ibm = service.backend("ibm_kingston")   # ← change if needed

start_ibm = time.time()
pm_ibm = generate_preset_pass_manager(optimization_level=3, backend=backend_ibm)
isa_ibm = pm_ibm.run(bound_qc)

print("IBM Transpiled Depth:", isa_ibm.depth())
print("IBM Total Gates:", len(isa_ibm.data))
print("IBM Gate breakdown:", Counter([instr.operation.name for instr in isa_ibm.data]))

sampler = Sampler(mode=backend_ibm)
ibm_job = sampler.run([isa_ibm], shots=2048)
ibm_result = ibm_job.result()
ibm_counts = ibm_result[0].data.meas.get_counts()

end_ibm = time.time()
print("IBM Wall time (incl. queue):", round(end_ibm - start_ibm, 2), "seconds")
print("IBM Counts:", ibm_counts)

# ==================== 3. IonQ ====================
print("\n=== Running on IonQ ===")
from qiskit_ionq import IonQProvider

# ← Replace with your token or use IONQ_API_KEY environment variable
provider = IonQProvider(token='ie9TM8S4QwGMP6PYDMcDIX9hWY3Ct7RS')
backend_ionq = provider.get_backend("ionq_simulator")   # or "ionq_qpu"

start_ionq = time.time()
pm_ionq = generate_preset_pass_manager(optimization_level=1, backend=backend_ionq)
isa_ionq = pm_ionq.run(bound_qc)

print("IonQ Transpiled Depth:", isa_ionq.depth())
print("IonQ Total Gates:", len(isa_ionq.data))
print("IonQ Gate breakdown:", Counter([instr.operation.name for instr in isa_ionq.data]))

ionq_job = backend_ionq.run(isa_ionq, shots=2048)
ionq_counts = ionq_job.get_counts()

end_ionq = time.time()
print("IonQ Wall time (incl. queue):", round(end_ionq - start_ionq, 2), "seconds")
print("IonQ Counts:", ionq_counts)

# ==================== 4. COMPARISON ====================
print("\n" + "="*60)
print("FINAL COMPARISON SUMMARY")
print("="*60)

print(f"\nTranspiled Depth     | IBM: {isa_ibm.depth():>4}   | IonQ: {isa_ionq.depth():>4}")
print(f"Total Gates          | IBM: {len(isa_ibm.data):>4}   | IonQ: {len(isa_ionq.data):>4}")

# Fidelities
ibm_fid = hellinger_fidelity(ibm_counts, ideal_counts)
ionq_fid = hellinger_fidelity(ionq_counts, ideal_counts)

print(f"\nHellinger Fidelity   | IBM: {ibm_fid:.4f} | IonQ: {ionq_fid:.4f}")

# ==================== 5. PLOTS ====================
fig, axes = plt.subplots(1, 3, figsize=(15, 5))

plot_histogram(ideal_counts, ax=axes[0], title="Ideal (Noiseless)")
plot_histogram(ibm_counts,   ax=axes[1], title=f"IBM Kingston\nFidelity: {ibm_fid:.3f}")
plot_histogram(ionq_counts,  ax=axes[2], title=f"IonQ\nFidelity: {ionq_fid:.3f}")

plt.tight_layout()
plt.show()

print("\n✅ Comparison complete! Copy the numbers and plots into your GitHub report.")