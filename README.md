# Blockchain Technologies 1 — Assignment 1

> **Warning (Learning project only):** This code is simplified and has not been audited. Never use it for real data or real money.

## Files Containing Machine-Generated Lines
- `block.py` (contains `check_chain_neural`, marked `# neural`)
- `client.py` (console interface, marked `# auto`)
- `test_blockchain_generated.py` (automated tests, marked `# [AI]`)

## Hash Algorithm & Known Limits
- **Hash function:** SHA-256 implemented from scratch in `hash.py` (no cryptographic libraries).
- **Known limits:**
  - Transactions are plain text records with no digital signatures or balance checks.
  - Proof of Work difficulty is fixed at two leading hex zeros (`00`).
  - No networking or concurrency locking between clients writing to `chain.json` at the exact same instant.

## Project Structure
- `hash.py` — standalone SHA-256 implementation (written by hand).
- `merkle.py` — Merkle tree root, proof generation, and proof verification (imports `hash.py`).
- `block.py` — block structure, Genesis block, JSON persistence (`chain.json`), Proof of Work mining, and chain verification.
- `client.py` — console client (Task 6).
- `test_blockchain_generated.py` — unit tests for SHA-256, avalanche effect, Merkle tree, mining, and verification (`_generated` suffix indicates AI-generated module).
- `PROMPTS.md` — log of prompts used with AI tools.

## How to Run
Run the console client (you can open two terminal windows at once to simulate two miners sharing `chain.json`):
```bash
python3 client.py
```

Run the test suite:
```bash
python3 test_blockchain_generated.py
```
