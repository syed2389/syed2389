import os
import pprint
from fractions import Fraction
from math import gcd

from cryptography.hazmat.primitives import serialization
from google import genai
from google.genai import types
from qiskit import ClassicalRegister, QuantumCircuit, QuantumRegister, transpile
from qiskit.circuit.library import QFTGate
from qiskit_ibm_runtime import QiskitRuntimeService, SamplerV2 as Sampler


def inspect_secp256k1_pem(pem_path: str = r"Z:\public_key.pem") -> dict:
    """Inspects local secp256k1 public_key.pem and returns coordinates & quantum estimates."""
    if not os.path.exists(pem_path):
        pem_path = r"C:\Users\mustafa\public_key.pem"
    with open(pem_path, "rb") as f:
        pub = serialization.load_pem_public_key(f.read())
    nums = pub.public_numbers()
    res = {
        "curve": pub.curve.name,
        "key_bits": pub.key_size,
        "x_hex": hex(nums.x),
        "y_hex": hex(nums.y),
        "shor_ecdlp_logical_qubits_needed": "~2,330 logical qubits",
        "feasible_on_current_qpu": False,
    }
    print("\n[1/2] Public Key Telemetry:")
    pprint.pprint(res)
    return res


def c_amod15_low_depth(a: int, power: int):
    """Low-depth textbook SWAP/X controlled modular multiplication gate for mod 15."""
    U = QuantumCircuit(4)
    # Reduce modulo period 4 since a^4 mod 15 == 1 for all coprime a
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


def build_low_depth_shor_15(a: int = 7, n_count: int = 8) -> QuantumCircuit:
    """Builds a NISQ-friendly 12-qubit Shor period-finding circuit for N=15."""
    qr_c = QuantumRegister(n_count, "c")
    qr_t = QuantumRegister(4, "t")
    cr = ClassicalRegister(n_count, "m")
    qc = QuantumCircuit(qr_c, qr_t, cr)

    qc.x(qr_t[0])  # initialize |1>
    qc.h(qr_c)

    for j in range(n_count):
        qc.append(c_amod15_low_depth(a, 2 ** j), [qr_c[j]] + list(qr_t))

    qc.append(QFTGate(n_count).inverse(), qr_c)
    qc.measure(qr_c, cr)
    return qc


def run_shor_on_ibm_qpu(shots: int = 2048) -> dict:
    """Submits the low-depth N=15, a=7 Shor circuit to a real IBM Quantum processor."""
    N, a, n_count = 15, 7, 8
    qc = build_low_depth_shor_15(a=a, n_count=n_count)

    ibm_token = os.getenv("IBM_QUANTUM_TOKEN")
    ibm_instance = os.getenv("IBM_QUANTUM_INSTANCE")
    if not ibm_token:
        raise RuntimeError("IBM_QUANTUM_TOKEN is not set in PowerShell.")

    try:
        service = QiskitRuntimeService(
            channel="ibm_quantum_platform",
            token=ibm_token,
            instance=ibm_instance if ibm_instance else None,
        )
    except Exception:
        service = QiskitRuntimeService(channel="ibm_quantum_platform", token=ibm_token)

    backend = service.least_busy(
        operational=True, simulator=False, min_num_qubits=qc.num_qubits
    )
    print(f"\n[2/2] Transpiling low-depth Shor circuit for real IBM QPU: {backend.name}...")
    isa_qc = transpile(qc, backend=backend, optimization_level=3)
    print(f"      Transpiled circuit depth: {isa_qc.depth()} (down from 910!)")

    sampler = Sampler(mode=backend)
    job = sampler.run([isa_qc], shots=shots)
    print(f"      Submitted Job ID: {job.job_id()} — waiting for QPU results...")
    counts = job.result()[0].data.m.get_counts()

    found_factors, recovered_period = None, None
    for bitstring, _ in sorted(counts.items(), key=lambda kv: kv[1], reverse=True):
        phase = int(bitstring, 2) / (2 ** n_count)
        r = Fraction(phase).limit_denominator(N).denominator
        if r > 1 and r % 2 == 0 and pow(a, r, N) == 1:
            x = pow(a, r // 2, N)
            if x not in (1, N - 1):
                p, q = gcd(x - 1, N), gcd(x + 1, N)
                if 1 < p < N and 1 < q < N:
                    found_factors, recovered_period = [p, q], r
                    break

    top_counts = dict(sorted(counts.items(), key=lambda kv: kv[1], reverse=True)[:8])
    res = {
        "backend": backend.name,
        "job_id": job.job_id(),
        "N": N,
        "base_a": a,
        "shots": shots,
        "transpiled_depth": isa_qc.depth(),
        "top_8_noisy_bitstrings": top_counts,
        "recovered_period_r": recovered_period,
        "factors": found_factors,
    }
    print("\n[2/2] Raw IBM QPU Telemetry:")
    pprint.pprint(res)
    return res


def run_agent():
    client = genai.Client()
    prompt = (
        "1. Call inspect_secp256k1_pem(). "
        "2. Call run_shor_on_ibm_qpu(shots=2048). "
        "3. Report the exact IBM QPU backend name, Job ID, transpiled depth, top noisy bitstrings, "
        "recovered period, factors, and explain why the 256-bit secp256k1 key remains safe."
    )
    chat = client.chats.create(
        model="gemini-3.5-flash-lite",
        config=types.GenerateContentConfig(
            tools=[inspect_secp256k1_pem, run_shor_on_ibm_qpu],
            temperature=0.2,
        ),
    )
    response = chat.send_message(prompt)
    print("\n=== Gemini + Real IBM Quantum QPU Cryptanalysis Report ===")
    print(response.text)


if __name__ == "__main__":
    run_agent()
