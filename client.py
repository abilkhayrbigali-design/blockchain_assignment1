# This file contains machine-generated lines (auto)
import json  # auto
import os  # auto

from merkle import merkle_proof, verify_proof  # auto
from pos import (  # auto
    POS_CHAIN_FILE,  # auto
    STARTING_VALIDATOR,  # auto
    add_transaction_bot,  # auto
    create_block_bot,  # auto
    get_stakes_bot,  # auto
    load_pos_state_bot,  # auto
    next_validator_info_bot,  # auto
    register_validator_name_bot,  # auto
    run_experiment_bot,  # auto
    verify_pos_chain_bot,  # auto
)  # auto
from transaction import create_stake, create_transfer, create_unstake  # auto
from wallet import (  # auto
    create_wallet,  # auto
    get_balance,  # auto
    load_wallet_artificial,  # auto
    make_faucet_tx,  # auto
)  # auto

AUTHOR = "Abilkhayr"  # auto
INTERFACE = "automatic"  # auto
WALLET_FOLDER = "wallets"  # auto


def auto_load_or_create_wallet(name):  # auto
    path = os.path.join(WALLET_FOLDER, f"{name}_wallet.json")  # auto
    if os.path.exists(path):  # auto
        wallet = load_wallet_artificial(name, WALLET_FOLDER)  # auto
    else:  # auto
        print(f"Creating new wallet '{name}'...")  # auto
        wallet = create_wallet(name, WALLET_FOLDER)  # auto
    register_validator_name_bot(wallet["address"], wallet["name"], POS_CHAIN_FILE, WALLET_FOLDER)  # auto
    return wallet  # auto


def auto_show_menu(wallet, state):  # auto
    available, locked = get_balance(wallet["address"], state["utxos"])  # auto
    next_idx, _addr, next_name = next_validator_info_bot(POS_CHAIN_FILE, WALLET_FOLDER)  # auto
    print(f"\n=== My PoS Blockchain ===   author: {AUTHOR}   interface: {INTERFACE}")  # auto
    print(f"Wallet: {wallet['name']}   available: {available}   locked: {locked}")  # auto
    print(f"File: {POS_CHAIN_FILE}   blocks: {len(state['blocks'])}   next validator (#{next_idx}): {next_name}")  # auto
    print("1. Switch / create wallet")  # auto
    print("2. Request faucet coins")  # auto
    print("3. Send transfer")  # auto
    print("4. Stake coins")  # auto
    print("5. Unstake coins")  # auto
    print("6. Show waiting transactions & stakes")  # auto
    print("7. Create block")  # auto
    print("8. Verify blockchain")  # auto
    print("9. Show blocks and block details")  # auto
    print("10. Check a transaction with a Merkle proof")  # auto
    print("11. Run 100-block PoS experiment")  # auto
    print("0. Exit")  # auto


def auto_show_blocks():  # auto
    state = load_pos_state_bot(POS_CHAIN_FILE, WALLET_FOLDER)  # auto
    for b in state["blocks"]:  # auto
        h = b["header"]  # auto
        v_name = h.get("validator_name") or (state["validators"].get(h["validator"], "None") if h["validator"] else "None (Genesis)")  # auto
        print(f"\n--- Block {h['index']} ---")  # auto
        print(f"  Validator:   {v_name}")  # auto
        print(f"  Timestamp:   {h['timestamp']}")  # auto
        print(f"  Prev hash:   {h['prev_hash']}")  # auto
        print(f"  Merkle root: {h['merkle_root']}")  # auto
        print(f"  Signature:   {str(h['signature'])[:32] + '...' if h['signature'] else 'None'}")  # auto
        print(f"  Hash:        {b['hash']}")  # auto
        print(f"  Transactions ({len(b['transactions'])}):")  # auto
        for idx, tx in enumerate(b["transactions"]):  # auto
            print(f"    [{idx}] {tx['type']} | id={tx['id'][:16]}... | outputs={len(tx['outputs'])} | note={tx['note']}")  # auto


def auto_check_tx_merkle():  # auto
    state = load_pos_state_bot(POS_CHAIN_FILE, WALLET_FOLDER)  # auto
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
    txs = block["transactions"]  # auto
    records = [json.dumps(tx, sort_keys=True) for tx in txs]  # auto
    print(f"Transactions in block {block_num}:")  # auto
    for idx, tx in enumerate(txs):  # auto
        print(f"  [{idx}] {tx['type']} ({tx['id'][:16]}...) note={tx['note']}")  # auto

    try:  # auto
        tx_idx = int(input("Transaction index: ").strip())  # auto
        if tx_idx < 0 or tx_idx >= len(txs):  # auto
            print("Invalid transaction index.")  # auto
            return  # auto
    except ValueError:  # auto
        print("Please enter a valid number.")  # auto
        return  # auto

    proof = merkle_proof(records, tx_idx)  # auto
    root = block["header"]["merkle_root"]  # auto
    ok = verify_proof(records[tx_idx], proof, root)  # auto
    print(f"\nProof steps ({len(proof)}):")  # auto
    for sib, side in proof:  # auto
        print(f"  ({side}) {sib}")  # auto
    print(f"Valid: {ok}")  # auto


def auto_main():  # auto
    load_pos_state_bot(POS_CHAIN_FILE, WALLET_FOLDER)  # auto
    name = input(f"Enter wallet name (default: {STARTING_VALIDATOR}): ").strip() or STARTING_VALIDATOR  # auto
    wallet = auto_load_or_create_wallet(name)  # auto

    while True:  # auto
        state = load_pos_state_bot(POS_CHAIN_FILE, WALLET_FOLDER)  # auto
        auto_show_menu(wallet, state)  # auto
        choice = input("Choose an option: ").strip()  # auto

        if choice == "1":  # auto
            new_name = input("Enter wallet name: ").strip()  # auto
            if new_name:  # auto
                wallet = auto_load_or_create_wallet(new_name)  # auto
        elif choice == "2":  # auto
            if wallet["name"] == STARTING_VALIDATOR:  # auto
                print(f"{STARTING_VALIDATOR} receives no faucet coins.")  # auto
                continue  # auto
            try:  # auto
                amt = int(input("Faucet amount (default 100): ").strip() or "100")  # auto
            except ValueError:  # auto
                print("Invalid amount.")  # auto
                continue  # auto
            tx = make_faucet_tx(wallet["address"], amount=amt)  # auto
            if add_transaction_bot(tx, path=POS_CHAIN_FILE, wallet_folder=WALLET_FOLDER):  # auto
                print("Faucet transaction added to waiting list.")  # auto
        elif choice == "3":  # auto
            recv_name = input("Receiver wallet name: ").strip()  # auto
            recv_path = os.path.join(WALLET_FOLDER, f"{recv_name}_wallet.json")  # auto
            if not os.path.exists(recv_path):  # auto
                print(f"Wallet '{recv_name}' not found.")  # auto
                continue  # auto
            recv_wallet = load_wallet_artificial(recv_name, WALLET_FOLDER)  # auto
            try:  # auto
                amt = int(input("Amount to send: ").strip())  # auto
            except ValueError:  # auto
                print("Invalid amount.")  # auto
                continue  # auto
            note = input("Note: ").strip() or "transfer"  # auto
            tx = create_transfer(wallet, recv_wallet["address"], amt, state["utxos"], note=note, waiting=state["waiting"])  # auto
            if add_transaction_bot(tx, sender=wallet["address"], sender_name=wallet["name"], path=POS_CHAIN_FILE, wallet_folder=WALLET_FOLDER):  # auto
                print("Transfer added to waiting list.")  # auto
        elif choice == "4":  # auto
            try:  # auto
                amt = int(input("Amount to stake: ").strip())  # auto
            except ValueError:  # auto
                print("Invalid amount.")  # auto
                continue  # auto
            tx = create_stake(wallet, amt, state["utxos"], waiting=state["waiting"])  # auto
            if add_transaction_bot(tx, sender=wallet["address"], sender_name=wallet["name"], path=POS_CHAIN_FILE, wallet_folder=WALLET_FOLDER):  # auto
                print("Stake transaction added to waiting list.")  # auto
        elif choice == "5":  # auto
            try:  # auto
                amt = int(input("Amount to unstake: ").strip())  # auto
            except ValueError:  # auto
                print("Invalid amount.")  # auto
                continue  # auto
            tx = create_unstake(wallet, amt, state["utxos"], waiting=state["waiting"])  # auto
            if add_transaction_bot(tx, sender=wallet["address"], sender_name=wallet["name"], path=POS_CHAIN_FILE, wallet_folder=WALLET_FOLDER):  # auto
                print("Unstake transaction added to waiting list.")  # auto
        elif choice == "6":  # auto
            stakes = get_stakes_bot(state["utxos"])  # auto
            print("\nCurrent stakes:")  # auto
            for addr in sorted(stakes):  # auto
                v_name = state["validators"].get(addr, addr[:16] + "...")  # auto
                print(f"  {v_name}: {stakes[addr]} locked")  # auto
            print(f"\nWaiting transactions ({len(state['waiting'])}):")  # auto
            for i, tx in enumerate(state["waiting"]):  # auto
                print(f"  [{i}] {tx['type']} | id={tx['id'][:16]}... | note={tx['note']}")  # auto
        elif choice == "7":  # auto
            create_block_bot(wallet, path=POS_CHAIN_FILE, wallet_folder=WALLET_FOLDER)  # auto
        elif choice == "8":  # auto
            verify_pos_chain_bot(path=POS_CHAIN_FILE, wallet_folder=WALLET_FOLDER)  # auto
        elif choice == "9":  # auto
            auto_show_blocks()  # auto
        elif choice == "10":  # auto
            auto_check_tx_merkle()  # auto
        elif choice == "11":  # auto
            run_experiment_bot(100, (50, 30, 20))  # auto
        elif choice == "0":  # auto
            print("Bye!")  # auto
            break  # auto
        else:  # auto
            print("Unknown option. Please choose 0-11.")  # auto


if __name__ == "__main__":  # auto
    auto_main()  # auto
