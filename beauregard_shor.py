import os
import pprint
from fractions import Fraction
from math import gcd, pi

from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister, transpile
from qiskit_aer import AerSimulator
from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2 as Sampler


def c_amod15_low_depth(a: int, power: int):
    """Low-depth SWAP/X controlled modular multiplication gate for mod 15."""
    U = QuantumCircuit(4)
    for _ in range(power % 4):
        if a in (2, 13):
            U.swap(2, 3)
            U.swap(1, 2)
            U.swap(0, 1)
        if a in (7, 8):
            U.swap(0, 1)
            U.swap(1, 2)
            U.swap(2, 3)
        if a in (4, 11):
            U.swap(1, 3)
            U.swap(0, 2)
        if a in (7, 11, 13):
            for q in range(4):
                U.x(q)
    gate = U.to_gate()
    gate.name = f"{a}^{power} mod 15"
    return gate.control()


def build_beauregard_shor_15(a: int = 7, n_bits: int = 8) -> QuantumCircuit:
    """
    Beauregard's 1-qubit iterative QFT Shor circuit for N=15.
    Uses only 5 qubits total (1 reused control qubit + 4 target qubits)
    instead of 12 qubits.
    """
    qr_c = QuantumRegister(1, "c")      # Single reused counting qubit
    qr_t = QuantumRegister(4, "t")      # 4-qubit target register (|y mod 15>)
    cr = ClassicalRegister(n_bits, "m") # Stores all 8 phase bits sequentially
    qc = QuantumCircuit(qr_c, qr_t, cr)

    # Initialize target register to |1>
    qc.x(qr_t[0])

    # Extract phase bits from LSB (k=0) to MSB (k=n_bits-1)
    for k in range(n_bits):
        if k > 0:
            qc.reset(qr_c[0])
        qc.h(qr_c[0])

        # Apply controlled-U^(2^(n_bits - 1 - k))
        power = 2 ** (n_bits - 1 - k)
        qc.append(c_amod15_low_depth(a, power), [qr_c[0]] + list(qr_t))

        # Dynamic classical feed-forward phase corrections from earlier bits m[0..k-1]
        for j in range(k):
            angle = -pi / (2 ** (k - j))
            with qc.if_test((cr[j], 1)):
                qc.p(angle, qr_c[0])

        qc.h(qr_c[0])
        qc.measure(qr_c[0], cr[k])

    return qc


def run_beauregard(use_ibm_qpu: bool = False, shots: int = 2048) -> dict:
    N, a, n_bits = 15, 7, 8
    qc = build_beauregard_shor_15(a=a, n_bits=n_bits)

    if use_ibm_qpu and os.getenv("IBM_QUANTUM_TOKEN"):
        service = QiskitRuntimeService(
            channel="ibm_quantum_platform",
            token=os.getenv("IBM_QUANTUM_TOKEN"),
        )
        backend = service.backend("ibm_kingston")
        isa_qc = transpile(qc, backend=backend, optimization_level=3)
        sampler = Sampler(mode=backend)
        job = sampler.run([isa_qc], shots=shots)
        print(f"Submitted Beauregard 5-qubit job to ibm_kingston! Job ID: {job.job_id()}")
        counts = job.result()[0].data.m.get_counts()
        backend_name = "ibm_kingston"
    else:
        backend = AerSimulator()
        isa_qc = transpile(qc, backend=backend)
        counts = backend.run(isa_qc, shots=shots).result().get_counts()
        backend_name = "AerSimulator (dynamic circuits)"

    found_factors, recovered_period = None, None
    for bitstring, _ in sorted(counts.items(), key=lambda kv: kv[1], reverse=True):
        phase = int(bitstring, 2) / (2 ** n_bits)
        r = Fraction(phase).limit_denominator(N).denominator
        if r > 1 and r % 2 == 0 and pow(a, r, N) == 1:
            x = pow(a, r // 2, N)
            if x not in (1, N - 1):
                p, q = gcd(x - 1, N), gcd(x + 1, N)
                if 1 < p < N and 1 < q < N:
                    found_factors, recovered_period = [p, q], r
                    break

    top_counts = dict(sorted(counts.items(), key=lambda kv: kv[1], reverse=True)[:8])
    return {
        "backend": backend_name,
        "total_qubits_used": qc.num_qubits,
        "qubit_reduction": "12 qubits -> 5 qubits (58% smaller)",
        "transpiled_depth": isa_qc.depth(),
        "top_measurement_counts": top_counts,
        "recovered_period_r": recovered_period,
        "factors": found_factors,
    }


if __name__ == "__main__":
    print("=== Beauregard 1-Qubit Iterative QFT Shor Demo (N=15, a=7) ===")
    pprint.pprint(run_beauregard(use_ibm_qpu=False))
