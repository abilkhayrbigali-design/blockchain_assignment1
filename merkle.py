from hash import sha256

def next_row(level):
    new_level = []
    for i in range(0, len(level), 2):
        new_level.append(sha256(level[i] + level[i + 1]))
    return new_level

def merkle_root(records):
    if not records:
        return ""

    level = [sha256(r) for r in records]
    while len(level) > 1:
        if len(level) % 2 == 1:
            level.append(level[-1])

        next_level = next_row(level)
        level = next_level

    return level[0]
def merkle_proof(records, index):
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

    return proof

def verify_proof(record, proof, expected_root):
    current = sha256(record)

    for sibling, side in proof:
        if side == "left":
            current = sha256(sibling + current)
        else:
            current = sha256(current + sibling)

    return current == expected_root

if __name__ == "__main__":
    assert merkle_root(["only"]) == sha256("only")
    assert verify_proof("only", merkle_proof(["only"], 0), merkle_root(["only"]))

    # 3 records (odd number)
    txs = ["a", "b","c" ]
    root = merkle_root(txs)
    print("Merkle root:", root)

    
    