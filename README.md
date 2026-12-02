## Hi there 👋

================================================================================
QUANTUM CRYPTANALYSIS & POST-QUANTUM HYBRID SECURITY RESEARCH
Real Hardware Execution on IBM Quantum (Heron r2) + Agentic AI Orchestration
================================================================================

OVERVIEW
--------
An applied cryptography and quantum computing research project exploring:
1. Elliptic Curve Cryptography (secp256k1) vulnerability assessments against 
   Shor's algorithm and fault-tolerant resource estimation.
2. Live quantum period-finding execution on real IBM Quantum superconducting 
   processors (156-qubit Heron r2 architecture).
3. Qubit-footprint optimization using Beauregard's 1-qubit iterative QFT with 
   mid-circuit measurement, reset, and classical feed-forward.
4. Post-quantum hybrid key exchange (NIST FIPS 203 ML-KEM-768 + AEAD) and 
   circuit cutting across multiple 156-qubit QPUs.
5. Agentic AI tool-calling integration (Google Gemini / Anthropic SDKs + Qiskit 
   Runtime) to automate key inspection, QPU job execution, and noise analysis.

--------------------------------------------------------------------------------
1. REAL IBM QUANTUM HARDWARE EXECUTION (ibm_kingston — Heron r2)
--------------------------------------------------------------------------------
- Backend:              ibm_kingston (156 physical qubits, Heron r2, 0.205% median 2Q error)
- Job ID:               dc878h9h8vic73c8o1m0
- Algorithm:            Shor's Period-Finding Circuit (N = 15, base a = 7, 12 qubits)
- Shots:                2,048 (via Qiskit Runtime SamplerV2)
- Transpiled Depth:     895

Key Hardware Results:
Despite NISQ-era gate noise and readout errors, the four constructive-interference 
phase harmonics dominated the QPU output (52.8% of total shots):
  * 10000000 (phase 1/2):  305 shots
  * 01000000 (phase 1/4):  277 shots
  * 00000000 (phase 0):    257 shots
  * 11000000 (phase 3/4):  243 shots

Classical continued-fraction post-processing cleanly isolated period r = 4 
(7^4 ≡ 1 mod 15) and recovered prime factors: 15 = 3 × 5.

--------------------------------------------------------------------------------
2. CIRCUIT COMPRESSION: BEAUREGARD'S 1-QUBIT ITERATIVE QFT
--------------------------------------------------------------------------------
Implemented dynamic quantum circuits (mid-circuit measurement, qubit reset, and 
classical conditional phase feed-forward via Qiskit `if_test`) to replace the 
standard 2n-qubit counting register with a single reused physical qubit:
- Standard Shor QFT:          12 qubits | Transpiled Depth: 895
- Beauregard Iterative QFT:    5 qubits | Transpiled Depth: 96
- Impact:                     58% reduction in physical qubits & ~9x shallower depth

--------------------------------------------------------------------------------
3. ELLIPTIC CURVE (secp256k1) QUANTUM FEASIBILITY & POST-QUANTUM MIGRATION
--------------------------------------------------------------------------------
- Audited X.509/ASN.1 PEM & DER secp256k1 public keys and quantified the hardware 
  gap between current NISQ processors (156 physical qubits, 0 logical qubits) and 
  the ~2,330 error-corrected logical qubits (millions of physical qubits) required 
  to break 256-bit ECDLP via Shor's algorithm.
- Validated NIST FIPS 203 (ML-KEM-768) post-quantum key encapsulation parameters 
  (1,184B public key, 1,088B ciphertext, 256-bit shared secret) paired with 96-bit 
  nonce / 128-bit tag AEAD encryption.
- Prototyped multi-QPU circuit cutting (`qiskit-addon-cutting`) to partition 
  260-qubit circuits across two 156-qubit Heron r2 processors (`ibm_kingston` + 
  `ibm_fez`).

--------------------------------------------------------------------------------
4. AGENTIC AI + QUANTUM ORCHESTRATION PIPELINE
--------------------------------------------------------------------------------
Built an automated Python tool-calling workflow linking LLM reasoning (`google-genai` 
/ `anthropic`) with `qiskit-ibm-runtime` and `cryptography`:
- Automated PEM/DER key parsing and resource estimation.
- Automated transpilation (`optimization_level=3`), QPU selection, and SamplerV2 
  job submission.
- Automated telemetry interpretation comparing ideal statevector interference 
  against noisy hardware bit-flip distributions.

--------------------------------------------------------------------------------
TECH STACK
--------------------------------------------------------------------------------
Python 3.12 | Qiskit 2.x | Qiskit IBM Runtime (SamplerV2) | Qiskit Aer | 
Qiskit Addon Cutting | Cryptography (X.509/ASN.1/ECDSA/ML-KEM) | Google GenAI SDK

#QuantumComputing #IBMQuantum #Qiskit #Cryptography #PostQuantumCryptography 
#CyberSecurity #ArtificialIntelligence #Python #secp256k1 #MLKEM

--------------------------------------------------------------------------------
5. REPRODUCIBILITY & VIRTUAL ENVIRONMENT (.venv) SETUP
--------------------------------------------------------------------------------
To reproduce this environment locally on Windows / Linux / macOS:

1. Create and activate the Python virtual environment (.venv):
   python -m venv .venv
   # Windows PowerShell:
   .\.venv\Scripts\Activate.ps1
   # Linux / macOS:
   source .venv/bin/activate

2. Install all pinned dependencies:
   pip install -r requirements.txt

3. Set environment variables and execute:
   $env:GEMINI_API_KEY="your-gemini-api-key"
   $env:IBM_QUANTUM_TOKEN="your-ibm-quantum-token"
   python gemini_ibm_shor.py
   python beauregard_shor.py

