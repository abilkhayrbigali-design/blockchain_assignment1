import json
import os
import time

from hash import sha256
from merkle import merkle_root

CHAIN_FILE = "chain.json"


def hash_header(index, timestamp, prev_hash, m_root, miner, nonce):

    header = f"{index}|{timestamp}|{prev_hash}|{m_root}|{miner}|{nonce}"
    return sha256(header)


def make_block(index, records, prev_hash, miner, nonce=0, timestamp=None):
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
    }


def save_state(state, path=CHAIN_FILE):
    with open(path, "w", encoding="utf-8") as f:
        json.dump(state, f, indent=2, ensure_ascii=False)


def load_state(path=CHAIN_FILE):
    if not os.path.exists(path):
        genesis = make_block(
            index=0,
            records=["Genesis block"],
            prev_hash="0" * 64,
            miner="genesis",
            nonce=0,
        )
        state = {"blocks": [genesis], "waiting": []}
        save_state(state, path)
        return state

    with open(path, "r", encoding="utf-8") as f:
        return json.load(f)


def add_record(record, path=CHAIN_FILE):

    state = load_state(path)
    state["waiting"].append(record)
    save_state(state, path)


def mine_block(miner, path=CHAIN_FILE):
    state = load_state(path)
    reward = f"reward -> {miner}: 50"
    records = [reward] + state["waiting"]

    # 2. Готовим поля заголовка
    index = len(state["blocks"])
    timestamp = int(time.time())
    prev_hash = state["blocks"][-1]["hash"]
    m_root = merkle_root(records)

    nonce = 0
    while True:
        block_hash = hash_header(index, timestamp, prev_hash, m_root, miner, nonce)
        if block_hash.startswith("00"):
            break
        nonce += 1

    new_block = make_block(
        index=index,
        records=records,
        prev_hash=prev_hash,
        miner=miner,
        nonce=nonce,
        timestamp=timestamp,
    )
    state["blocks"].append(new_block)
    state["waiting"] = []
    save_state(state, path)

    print("Block number:", index)
    print("Records count:", len(records))
    print("Merkle root:", m_root)
    print("Nonce found:", nonce)
    print("Block hash:", block_hash)

    return new_block
def merkle_check(block):
    merkle_expected = merkle_root(block["records"])
    if merkle_expected != block["header"]["merkle_root"]:
        print("Merkle root mismatch!")
        return False
    return True

def verify_chain (path=CHAIN_FILE):
    state = load_state(path)
    blocks = state["blocks"]

    for i in range(1, len(blocks)):
        current_block = blocks[i]
        prev_block = blocks[i - 1]

        # Проверяем хэш предыдущего блока
        if current_block["header"]["prev_hash"] != prev_block["hash"]:
            print(f"Block {i} has invalid previous hash!")
            return False

        # Проверяем Merkle root
        if not merkle_check(current_block):
            print(f"Block {i} has invalid Merkle root!")
            return False

    print("Blockchain is valid.")
    return True


if __name__ == "__main__":

    block = mine_block("albina")
    state = load_state()
    print("Новый блок создан:", block)

    print("Ожидающих записей:", state["waiting"])
    