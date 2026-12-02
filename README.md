# Quantum Cryptanalysis & Post-Quantum Hybrid Security

[![Python 3.12](https://shields.io)](https://python.org)
[![Qiskit 2.x](https://shields.io)](https://ibm.com)
[![IBM Quantum](https://shields.io)](https://ibm.com)

An applied quantum computing and cryptography repository demonstrating **Shor's period-finding algorithm on real IBM Quantum hardware (`ibm_kingston`)**, **Beauregard's 1-qubit iterative QFT circuit compression**, **`secp256k1` fault-tolerant resource estimation**, and **agentic AI orchestration** via Google Gemini.

---

## 1. Real IBM Quantum QPU Telemetry (`ibm_kingston`)

Executed via `QiskitRuntimeService` (`SamplerV2`) on IBM's 156-qubit **Heron r2** superconducting processor:

| Parameter | Value |
| :--- | :--- |
| **Backend** | `ibm_kingston` (156 physical qubits, Heron r2, 0.205% median 2Q error) |
| **Job ID** | `dc878h9h8vic73c8o1m0` |
| **Target & Base** | $N = 15$, $a = 7$ (12 qubits) |
| **Shots** | `2,048` |
| **Transpiled Depth** | `895` |
| **Recovered Period ($r$)** | `4` ($7^4 \equiv 1 \pmod{15}$) |
| **Factored Result** | **`15 = 3 × 5`** |

### Top Measured Bitstrings on `ibm_kingston`
Despite NISQ hardware decoherence and readout errors, the four ideal phase harmonics captured **52.8% (1,082 / 2,048)** of all shots:

| Bitstring | Phase ($s / 2^8$) | Fraction | Counts (out of 2,048) |
| :--- | :---: | :---: | :---: |
| `10000000` | $128 / 256$ | $1/2$ | **305** |
| `01000000` | $64 / 256$ | $1/4$ | **277** |
| `00000000` | $0 / 256$ | $0$ | **257** |
| `11000000` | $192 / 256$ | $3/4$ | **243** |

---

## 2. Circuit Compression: Beauregard's 1-Qubit Iterative QFT

Using dynamic circuits (mid-circuit measurement, `reset`, and classical conditional phase feed-forward via Qiskit `if_test`), the $2n$-qubit counting register is replaced by a single reused physical qubit:

| Architecture | Script | Total Qubits | Transpiled Depth | Reduction |
| :--- | :--- | :---: | :---: | :--- |
| **Standard Shor QFT** | `gemini_ibm_shor.py` | 12 | 895 | Baseline |
| **Beauregard Iterative QFT** | `beauregard_shor.py` | **5** | **96** | **58% fewer qubits, ~9× shallower** |

---

## 3. Why 256-Bit `secp256k1` Keys Remain Safe Today

* **Audited Key:** 256-bit `secp256k1` uncompressed public key (`public_key.pem` / `public_key.der`).
* **Resource Gap:** Breaking 256-bit ECDLP via Shor's algorithm requires **~2,330 fault-tolerant logical qubits** (millions of physical qubits with surface-code error correction) and $\sim 1.26 \times 10^{11}$ Toffoli gates—far beyond today's 156-qubit NISQ processors.

---

## 4. Repository Contents

* `gemini_ibm_shor.py` — Agentic AI + IBM Quantum (`SamplerV2`) Shor period-finding & `secp256k1` auditor.
* `beauregard_shor.py` — 5-qubit dynamic circuit implementation of Beauregard's 1-qubit iterative QFT.
* `dc878h9h8vic73c8o1m0_results.json` — Raw QPU telemetry and all 2,048 measurement counts from `ibm_kingston`.
* `dc878h9h8vic73c8o1m0_report.md` & `README.txt` — Detailed execution logs and LinkedIn summary.
* `public_key.pem` & `public_key.der` — Sample 256-bit `secp256k1` X.509/ASN.1 public key files.
* `requirements.txt` — Pinned Python `.venv` dependencies.

---

## 5. Quickstart (`.venv` Setup)

```powershell
# 1. Create and activate virtual environment
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Install pinned dependencies
pip install -r requirements.txt

# 3. Set API keys and run
\$env:GEMINI_API_KEY="your-gemini-api-key"
\$env:IBM_QUANTUM_TOKEN="your-ibm-quantum-token"
python gemini_ibm_shor.py
python beauregard_shor.py
```
