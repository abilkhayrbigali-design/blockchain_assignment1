# This file contains machine-generated lines ([AI])
import os  # [AI]
import tempfile  # [AI]

from hash import sha256  # [AI]
from merkle import merkle_proof, merkle_root, verify_proof  # [AI]
from block import add_record, check_chain_neural, load_state, mine_block, save_state  # [AI]


def test_hash_artificial():  # [AI]
    assert sha256("") == "e3b0c44298fc1c149afbf4c8996fb92427ae41e4649b934ca495991b7852b855"  # [AI]
    assert sha256("abc") == "ba7816bf8f01cfea414140de5dae2223b00361a396177a9cb410ff61f20015ad"  # [AI]
    h1 = int(sha256("hello"), 16)  # [AI]
    h2 = int(sha256("hellp"), 16)  # [AI]
    changed_bits = bin(h1 ^ h2).count("1")  # [AI]
    print(f"Avalanche effect ('hello' vs 'hellp'): {changed_bits}/256 bits changed")  # [AI]
    assert changed_bits > 80  # [AI]


def test_merkle_artificial():  # [AI]
    assert merkle_root(["a", "b"]) == "62af5c3cb8da3e4f25061e829ebeea5c7513c54949115b1acc225930a90154da"  # [AI]
    assert merkle_root(["a", "b", "c"]) == "0bdf27bf7ec894ca7cadfe491ec1a3ece840f117989e8c5e9bd7086467bf6c38"  # [AI]
    assert merkle_root(["only"]) == sha256("only")  # [AI]
    txs = ["a", "b", "c"]  # [AI]
    root = merkle_root(txs)  # [AI]
    for i, tx in enumerate(txs):  # [AI]
        assert verify_proof(tx, merkle_proof(txs, i), root) is True  # [AI]
    assert verify_proof("fake", merkle_proof(txs, 0), root) is False  # [AI]


def test_mining_and_verify_artificial():  # [AI]
    fd, tmp_path = tempfile.mkstemp(suffix=".json")  # [AI]
    os.close(fd)  # [AI]
    os.remove(tmp_path)  # [AI]
    try:  # [AI]
        add_record("Alice -> Bob: 30", path=tmp_path)  # [AI]
        b = mine_block("Miner1", path=tmp_path)  # [AI]
        assert b["hash"].startswith("00")  # [AI]
        assert b["records"][0] == "reward -> Miner1: 50"  # [AI]
        assert check_chain_neural(path=tmp_path) is True  # [AI]

        state = load_state(tmp_path)  # [AI]
        state["blocks"][1]["records"][1] = "Alice -> Bob: 999"  # [AI]
        save_state(state, tmp_path)  # [AI]
        assert check_chain_neural(path=tmp_path) is False  # [AI]
    finally:  # [AI]
        if os.path.exists(tmp_path):  # [AI]
            os.remove(tmp_path)  # [AI]


if __name__ == "__main__":  # [AI]
    test_hash_artificial()  # [AI]
    test_merkle_artificial()  # [AI]
    test_mining_and_verify_artificial()  # [AI]
    print("All tests passed!")  # [AI]
