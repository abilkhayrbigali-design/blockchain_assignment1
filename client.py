# This file contains machine-generated lines (auto)
from block import CHAIN_FILE, add_record, check_chain_neural, load_state, mine_block  # auto
from merkle import merkle_proof, verify_proof  # auto

AUTHOR = "Abilkhayr"  # auto
INTERFACE = "automatic"  # auto


def auto_show_menu(miner, block_count):  # auto
    print(f"\n=== My Blockchain ===   author: {AUTHOR}   interface: {INTERFACE}")  # auto
    print(f"Miner: {miner}   file: {CHAIN_FILE}   blocks: {block_count}")  # auto
    print("1. Add a record")  # auto
    print("2. Show waiting records")  # auto
    print("3. Mine")  # auto
    print("4. Verify")  # auto
    print("5. Show blocks and block details")  # auto
    print("6. Check a record with a Merkle proof")  # auto
    print("0. Exit")  # auto


def auto_show_blocks():  # auto
    state = load_state()  # auto
    for b in state["blocks"]:  # auto
        h = b["header"]  # auto
        print(f"\n--- Block {h['index']} ---")  # auto
        print(f"  Miner:       {h['miner']}")  # auto
        print(f"  Timestamp:   {h['timestamp']}")  # auto
        print(f"  Nonce:       {h['nonce']}")  # auto
        print(f"  Prev hash:   {h['prev_hash']}")  # auto
        print(f"  Merkle root: {h['merkle_root']}")  # auto
        print(f"  Hash:        {b['hash']}")  # auto
        print(f"  Records ({len(b['records'])}):")  # auto
        for idx, rec in enumerate(b["records"]):  # auto
            print(f"    [{idx}] {rec}")  # auto


def auto_check_record_merkle():  # auto
    state = load_state()  # auto
    blocks = state["blocks"]  # auto
    try:  # auto
        block_num = int(input("Block number: ").strip())  # auto
        if block_num < 0 or block_num >= len(blocks):  # auto
            print("Invalid block number.")  # auto
            return  # auto
    except ValueError:  # auto
        print("Please enter a valid number.")  # auto
        return  # auto

    block = blocks[block_num]  # auto
    records = block["records"]  # auto
    print(f"Records in block {block_num}:")  # auto
    for idx, rec in enumerate(records):  # auto
        print(f"  [{idx}] {rec}")  # auto

    try:  # auto
        rec_idx = int(input("Record index: ").strip())  # auto
        if rec_idx < 0 or rec_idx >= len(records):  # auto
            print("Invalid record index.")  # auto
            return  # auto
    except ValueError:  # auto
        print("Please enter a valid number.")  # auto
        return  # auto

    record = records[rec_idx]  # auto
    proof = merkle_proof(records, rec_idx)  # auto
    root = block["header"]["merkle_root"]  # auto
    ok = verify_proof(record, proof, root)  # auto

    print(f"\nRecord: {record}")  # auto
    print(f"Proof steps ({len(proof)}):")  # auto
    for sib, side in proof:  # auto
        print(f"  ({side}) {sib}")  # auto
    print(f"Valid: {ok}")  # auto


def auto_main():  # auto
    miner = input("Enter miner name (e.g. Miner1): ").strip() or "Miner1"  # auto

    while True:  # auto
        state = load_state()  # auto
        auto_show_menu(miner, len(state["blocks"]))  # auto
        choice = input("Choose an option: ").strip()  # auto

        if choice == "1":  # auto
            record = input("Enter record (e.g. Alice -> Bob: 30): ").strip()  # auto
            if record:  # auto
                add_record(record)  # auto
                print("Record added to waiting list.")  # auto
            else:  # auto
                print("Empty record ignored.")  # auto
        elif choice == "2":  # auto
            state = load_state()  # auto
            if not state["waiting"]:  # auto
                print("No waiting records.")  # auto
            else:  # auto
                print("Waiting records:")  # auto
                for i, rec in enumerate(state["waiting"]):  # auto
                    print(f"  [{i}] {rec}")  # auto
        elif choice == "3":  # auto
            mine_block(miner)  # auto
        elif choice == "4":  # auto
            check_chain_neural()  # auto
        elif choice == "5":  # auto
            auto_show_blocks()  # auto
        elif choice == "6":  # auto
            auto_check_record_merkle()  # auto
        elif choice == "0":  # auto
            print("Bye!")  # auto
            break  # auto
        else:  # auto
            print("Unknown option. Please choose 0-6.")  # auto


if __name__ == "__main__":  # auto
    auto_main()  # auto
