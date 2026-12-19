# Blockchain Technologies 1 — Assignment 1 Report (Draft)

> Fill in every `[WRITE YOUR OWN ...]` section yourself, then commit `report/draft.md` before formatting or exporting to PDF.

## 1. Statement of Contribution (First Page)
[okay i used ai tool to learn how to write this all and to write client block entirely because i was lazy]

## 2. Git Repository
- **Public repository link:** https://github.com/abilkhayrbigali-design/blockchain_assignment1
- **Branch:** `assignment-1`
- **Last commit hash (full):** [RUN `git rev-parse HEAD` AFTER YOUR FINAL COMMIT]
- **Commits with authors:**
```text
[PASTE OUTPUT OF `git shortlog -sn` AND `git log --oneline`]
```

## 3. Your Contribution by Task
| Task | Done by me | Done by others or by tools (which) | Commits |
| :--- | :--- | :--- | :--- |
| 1. Hash function | [me] | [WRITE] | [HASH] |
| 2. Merkle tree | [me] | [WRITE] | [HASH] |
| 3. Blocks and shared file | [me] | [WRITE] | [HASH] |
| 4. Mining (Proof of Work) | [me] | [WRITE] | [HASH] |
| 5. Verification with hashes | [partly with ai] | [WRITE] | [HASH] |
| 6. Console client | [by ai] | [WRITE] | [HASH] |

## 4. Screenshots of Your Running Program
Include real screenshots showing:
1. Two clients open at the same time with `chain.json` (`Miner1` and `Miner2`).
2. 3 records between 3 people (Alice, Bob, Carol) and the mined block containing them.
3. At least 3 mined blocks with their Merkle roots, nonces, and hashes.
4. One successful verification (`Blockchain is valid`) and one verification after manually editing an old block in `chain.json`.

## 5. Task Breakdowns

### Task 1. Hash function by hand
- **Code snippet:** [for i in range(0, len(message), 64):
        block = message[i:i + 64]
        w = []
        for j in range(0,64, 4):
            w.append(int.from_bytes(block[j:j + 4], byteorder='big'))
        for t in range(16, 64):
            s0 = rotr(w[t - 15], 7) ^ rotr(w[t - 15], 18) ^ (w[t - 15] >> 3)
            s1 = rotr(w[t - 2], 17) ^ rotr(w[t - 2], 19) ^ (w[t - 2] >> 10)
            w.append((w[t - 16] + s0 + w[t - 7] + s1) & MASK)

        a, b, c, d, e, f, g, hh = h FROM `hash.py` WITH LINE NUMBERS]
- **Written by:** [me]
- **Use of tools:** [I used Antigravity gemini to assist me]
- **Explanation (3–6 sentences):** [it takes 64 bytes then cuts it into 16 numbers then it uses rotr  and then copies hash into 8 variables]

### Task 2. Merkle tree
- **Code snippet:** [def merkle_proof(records, index):
    level = [sha256(r) for r in records]
    proof = []
    while len(level) > 1:
        if len(level) % 2 == 1:
            level.append(level[-1])

        if index % 2 == 0:
            proof.append((level[index + 1], "right"))
        else:
            proof.append((level[index - 1], "left"))

        next_level = []
        for i in range(0, len(level), 2):
            next_level.append(sha256(level[i] + level[i + 1]))

        level = next_level
        index = index // 2

    return proof]
- **Written by:** [me]
- **Use of tools:** [Antigravity gemini to give advices me and explain how to do this task]
- **Explanation (3–6 sentences):** [this code makes proof if the block even exists and is someone has changed the previos block because if previos blocks has changed the next ones hash will change]

### Task 3. Blocks and the shared file
- **Code snippet:** [def make_block(index, records, prev_hash, miner, nonce=0, timestamp=None):
    if timestamp is None:
        timestamp = int(time.time())

    m_root = merkle_root(records)
    block_hash = hash_header(index, timestamp, prev_hash, m_root, miner, nonce)

    return {
        "header": {
            "index": index,
            "timestamp": timestamp,
            "prev_hash": prev_hash,
            "merkle_root": m_root,
            "miner": miner,
            "nonce": nonce,
        },
        "hash": block_hash,
        "records": list(records),
    }]
- **Written by:** [me]
- **Use of tools:** [antigravity gemini to assist me]
- **Explanation (3–6 sentences):** [it akes timestamp then uses hashing then returns its info , hash and records]

### Task 4. Mining with simple Proof of Work
- **Code snippet:** [def mine_block(miner, path=CHAIN_FILE):
    state = load_state(path)
    reward = f"reward -> {miner}: 50"
    records = [reward] + state["waiting"]

    index = len(state["blocks"])
    timestamp = int(time.time())
    prev_hash = state["blocks"][-1]["hash"]
    m_root = merkle_root(records)]
- **Written by:** [me]
- **Use of tools:** [antigravity gemeni to assist me]
- **Explanation (3–6 sentences):** [it takes blocks and waiting blocks to mine and gives reward to miner]

### Task 5. Verification with hashes
- **Code snippet:** [ def check_chain_neural(path=CHAIN_FILE):  # neural
    blocks = load_state(path)["blocks"]  # neural
    for i, block in enumerate(blocks):  # neural
        h = block["header"]  # neural
        if h["index"] != i:  # neural
            print(f"Block {i}: wrong block number (neural)")  # neural
            return False  # neural]
- **Written by:** [ai]
- **Use of tools:** [antigravity gemeni]
- **Explanation (3–6 sentences):** [it loads the blocks from json and checks header matches with its positio]

### Task 6. Console client
- **Code snippet:** [ef auto_show_menu(miner, block_count):  # auto
    print(f"\n=== My Blockchain ===   author: {AUTHOR}   interface: {INTERFACE}")  # auto
    print(f"Miner: {miner}   file: {CHAIN_FILE}   blocks: {block_count}")  # auto
    print("1. Add a record")  # auto
    print("2. Show waiting records")  # auto
    print("3. Mine")  # auto
    print("4. Verify")  # auto
    print("5. Show blocks and block details")  # auto
    print("6. Check a record with a Merkle proof")  # auto
    print("0. Exit")  # auto]
- **Written by:** [ai]
- **Use of tools:** [antigravity gemeni]
- **Explanation (3–6 sentences):** [it just prints the info]

## 6. Statement of Contribution (Last Page)
[okay i used ai tool to learn how to write this all and to write client block entirely because i was lazy]
