# This file contains machine-generated lines (assistant)
import json  # assistant
import os  # assistant

from merkle import merkle_proof, verify_proof  # assistant
from pos import (  # assistant
    POS_CHAIN_FILE,  # assistant
    STARTING_VALIDATOR,  # assistant
    add_transaction_bot,  # assistant
    create_block_bot,  # assistant
    get_stakes_bot,  # assistant
    load_pos_state_bot,  # assistant
    next_validator_info_bot,  # assistant
    register_validator_name_bot,  # assistant
    run_experiment_bot,  # assistant
    verify_pos_chain_bot,  # assistant
)  # assistant
from transaction import create_stake, create_transfer, create_unstake  # assistant
from verify_attacks import demonstrate_four_attacks  # assistant
from wallet import (  # assistant
    create_wallet,  # assistant
    get_balance,  # assistant
    load_wallet_artificial,  # assistant
    make_faucet_tx,  # assistant
)  # assistant

AUTHOR = "Abilkhayr"  # assistant
VIEW_LABEL = "View: virtual assistant"  # assistant
WALLET_FOLDER = "wallets"  # assistant


def va_short_addr(addr):  # assistant
    if not addr:  # assistant
        return "None"  # assistant
    body = addr.split(":")[-1]  # assistant
    if len(body) <= 10:  # assistant
        return body  # assistant
    return f"{body[:4]}...{body[-4:]}"  # assistant


def va_name_for(addr, state):  # assistant
    if not addr:  # assistant
        return "None"  # assistant
    return state.get("validators", {}).get(addr, va_short_addr(addr))  # assistant


def va_load_wallet(name, chain_file=POS_CHAIN_FILE, wallet_folder=WALLET_FOLDER):  # assistant
    path = os.path.join(wallet_folder, f"{name}_wallet.json")  # assistant
    if os.path.exists(path):  # assistant
        wallet = load_wallet_artificial(name, wallet_folder)  # assistant
    else:  # assistant
        print(f"Creating new wallet '{name}'...")  # assistant
        wallet = create_wallet(name, wallet_folder)  # assistant
    register_validator_name_bot(wallet["address"], wallet["name"], chain_file, wallet_folder)  # assistant
    return wallet  # assistant


def va_create_account(name, chain_file=POS_CHAIN_FILE, wallet_folder=WALLET_FOLDER):  # assistant
    path = os.path.join(wallet_folder, f"{name}_wallet.json")  # assistant
    existed = os.path.exists(path)  # assistant
    wallet = va_load_wallet(name, chain_file, wallet_folder)  # assistant
    if name == STARTING_VALIDATOR:  # assistant
        print(f"{STARTING_VALIDATOR} is the starting validator and receives no faucet coins.")  # assistant
    elif not existed:  # assistant
        tx = make_faucet_tx(wallet["address"], amount=100, note=f"faucet for {name}")  # assistant
        if add_transaction_bot(tx, path=chain_file, wallet_folder=wallet_folder):  # assistant
            print(f"Account '{name}' created ({va_short_addr(wallet['address'])}). Faucet (+100) added to waiting list.")  # assistant
    else:  # assistant
        print(f"Loaded existing account '{name}' ({va_short_addr(wallet['address'])}).")  # assistant
    print(VIEW_LABEL)  # assistant
    return wallet  # assistant


def va_show_menu(wallet, state, chain_file=POS_CHAIN_FILE, wallet_folder=WALLET_FOLDER):  # assistant
    available, locked = get_balance(wallet["address"], state["utxos"])  # assistant
    next_idx, _addr, next_name = next_validator_info_bot(chain_file, wallet_folder)  # assistant
    print(f"\n=== My PoS Blockchain ===   author: {AUTHOR}")  # assistant
    print(f"Active account: {wallet['name']} ({va_short_addr(wallet['address'])})   Available: {available}   Locked: {locked}")  # assistant
    print(f"File: {chain_file}   Blocks: {len(state['blocks'])}   Waiting: {len(state['waiting'])}   Next validator (#{next_idx}): {next_name}")  # assistant
    print("1. Create / switch account")  # assistant
    print("2. Show accounts and balances")  # assistant
    print("3. Send coins")  # assistant
    print("4. Stake coins")  # assistant
    print("5. Unstake coins")  # assistant
    print("6. Show waiting transactions & stakes")  # assistant
    print("7. Create block")  # assistant
    print("8. Verify blockchain")  # assistant
    print("9. Show blocks / block details")  # assistant
    print("10. Search transaction by ID")  # assistant
    print("11. Check a transaction with a Merkle proof")  # assistant
    print("12. Run 100-block PoS experiment")  # assistant
    print("13. Run 4 verification attacks demo")  # assistant
    print("0. Exit")  # assistant
    print(VIEW_LABEL)  # assistant


def va_collect_all_outputs(state):  # assistant
    all_out = {}  # assistant
    for blk in state["blocks"]:  # assistant
        for tx in blk["transactions"]:  # assistant
            for idx, out in enumerate(tx.get("outputs", [])):  # assistant
                all_out[(tx["id"], idx)] = out  # assistant
    return all_out  # assistant


def va_show_account_transactions(target_addr, state):  # assistant
    name = va_name_for(target_addr, state)  # assistant
    available, locked = get_balance(target_addr, state["utxos"])  # assistant
    print(f"\nAccount: {name} ({va_short_addr(target_addr)}) Available: {available} Locked: {locked}")  # assistant
    print(f"{'Block':<8} {'Type':<10} {'From / To':<18} {'Amount':>8}")  # assistant

    all_out = va_collect_all_outputs(state)  # assistant
    entries = [(str(blk["header"]["index"]), tx) for blk in state["blocks"] for tx in blk["transactions"]]  # assistant
    entries += [("waiting", tx) for tx in state["waiting"]]  # assistant

    found = False  # assistant
    for blk_label, tx in entries:  # assistant
        t_type = tx.get("type")  # assistant
        outputs = tx.get("outputs", [])  # assistant
        inputs = tx.get("inputs", [])  # assistant
        if t_type == "genesis":  # assistant
            for out in outputs:  # assistant
                if out["address"] == target_addr:  # assistant
                    print(f"{blk_label:<8} {'genesis':<10} {'locked':<18} {'+' + str(out['amount']):>8}")  # assistant
                    found = True  # assistant
        elif t_type == "faucet":  # assistant
            for out in outputs:  # assistant
                if out["address"] == target_addr:  # assistant
                    print(f"{blk_label:<8} {'faucet':<10} {'':<18} {'+' + str(out['amount']):>8}")  # assistant
                    found = True  # assistant
        elif t_type == "reward":  # assistant
            for out in outputs:  # assistant
                if out["address"] == target_addr:  # assistant
                    print(f"{blk_label:<8} {'reward':<10} {'validator':<18} {'+' + str(out['amount']):>8}")  # assistant
                    found = True  # assistant
        elif inputs:  # assistant
            first_ref = (inputs[0]["tx_id"], inputs[0]["output_index"])  # assistant
            sender_addr = all_out.get(first_ref, {}).get("address")  # assistant
            if t_type == "stake" and sender_addr == target_addr:  # assistant
                amt = sum(o["amount"] for o in outputs if o.get("locked", False))  # assistant
                print(f"{blk_label:<8} {'stake':<10} {'locked':<18} {str(amt):>8}")  # assistant
                found = True  # assistant
            elif t_type == "unstake" and sender_addr == target_addr:  # assistant
                amt = sum(o["amount"] for o in outputs if not o.get("locked", False))  # assistant
                print(f"{blk_label:<8} {'unstake':<10} {'unlocked':<18} {'+' + str(amt):>8}")  # assistant
                found = True  # assistant
            elif t_type == "transfer":  # assistant
                if sender_addr == target_addr:  # assistant
                    non_change = [o for o in outputs if o["address"] != target_addr]  # assistant
                    for out in (non_change or outputs[:1]):  # assistant
                        to_name = va_name_for(out["address"], state)  # assistant
                        print(f"{blk_label:<8} {'transfer':<10} {'to ' + to_name:<18} {'-' + str(out['amount']):>8}")  # assistant
                        found = True  # assistant
                else:  # assistant
                    recv_amt = sum(o["amount"] for o in outputs if o["address"] == target_addr)  # assistant
                    if recv_amt > 0:  # assistant
                        from_name = va_name_for(sender_addr, state)  # assistant
                        print(f"{blk_label:<8} {'transfer':<10} {'from ' + from_name:<18} {'+' + str(recv_amt):>8}")  # assistant
                        found = True  # assistant

    if not found:  # assistant
        print("(no transactions yet)")  # assistant
    print(VIEW_LABEL)  # assistant


def va_show_accounts(chain_file=POS_CHAIN_FILE, wallet_folder=WALLET_FOLDER, inspect_name=None):  # assistant
    state = load_pos_state_bot(chain_file, wallet_folder)  # assistant
    addresses = set(state.get("validators", {}).keys())  # assistant
    for u in state["utxos"].values():  # assistant
        addresses.add(u["address"])  # assistant

    print("\n=== Accounts and Balances ===")  # assistant
    print(f"{'Account':<15} {'Address':<14} {'Available':>10} {'Locked':>10}")  # assistant
    sorted_addrs = sorted(addresses, key=lambda a: va_name_for(a, state).lower())  # assistant
    for addr in sorted_addrs:  # assistant
        name = va_name_for(addr, state)  # assistant
        avail, locked = get_balance(addr, state["utxos"])  # assistant
        print(f"{name:<15} {va_short_addr(addr):<14} {avail:>10} {locked:>10}")  # assistant
    print(VIEW_LABEL)  # assistant

    if inspect_name is None:  # assistant
        inspect_name = input("\nEnter account name to view transactions (or Enter to skip): ").strip()  # assistant
    if inspect_name:  # assistant
        matches = [a for a in sorted_addrs if va_name_for(a, state).lower() == inspect_name.lower()]  # assistant
        if matches:  # assistant
            va_show_account_transactions(matches[0], state)  # assistant
        else:  # assistant
            print(f"Account '{inspect_name}' not found.")  # assistant
            print(VIEW_LABEL)  # assistant


def va_show_block_details(block, state):  # assistant
    h = block["header"]  # assistant
    v_name = h.get("validator_name") or (va_name_for(h["validator"], state) if h["validator"] else "None (Genesis)")  # assistant
    print(f"\n=== Block {h['index']} Details ===")  # assistant
    print(f"  Number:        {h['index']}")  # assistant
    print(f"  Time:          {h['timestamp']}")  # assistant
    print(f"  Hash:          {block['hash']}")  # assistant
    print(f"  Previous hash: {h['prev_hash']}")  # assistant
    print(f"  Merkle root:   {h['merkle_root']}")  # assistant
    print(f"  Validator:     {v_name} ({va_short_addr(h['validator'])})")  # assistant
    print(f"  Signature:     {str(h['signature'])[:32] + '...' if h['signature'] else 'None'}")  # assistant
    print(f"  Transactions ({len(block['transactions'])}):")  # assistant
    for idx, tx in enumerate(block["transactions"]):  # assistant
        outs_str = ", ".join(  # assistant
            f"{va_name_for(o['address'], state)}:{o['amount']}{'(locked)' if o.get('locked') else ''}"  # assistant
            for o in tx.get("outputs", [])  # assistant
        )  # assistant
        print(f"    [{idx}] {tx['type']} | id={tx['id']} | outputs=[{outs_str}] | note={tx['note']}")  # assistant
    print(VIEW_LABEL)  # assistant


def va_show_blocks(chain_file=POS_CHAIN_FILE, wallet_folder=WALLET_FOLDER, block_num=None):  # assistant
    state = load_pos_state_bot(chain_file, wallet_folder)  # assistant
    blocks = state["blocks"]  # assistant
    print("\n=== Blocks ===")  # assistant
    for b in blocks:  # assistant
        h = b["header"]  # assistant
        v_name = h.get("validator_name") or (va_name_for(h["validator"], state) if h["validator"] else "None (Genesis)")  # assistant
        print(f"  Block {h['index']:<3} | validator={v_name:<12} | txs={len(b['transactions']):<2} | hash={b['hash'][:16]}...")  # assistant
    print(VIEW_LABEL)  # assistant

    if block_num is None:  # assistant
        raw = input("\nEnter block number for full details (or Enter to skip): ").strip()  # assistant
        if not raw:  # assistant
            return  # assistant
        try:  # assistant
            block_num = int(raw)  # assistant
        except ValueError:  # assistant
            print("Invalid block number.")  # assistant
            print(VIEW_LABEL)  # assistant
            return  # assistant

    if 0 <= block_num < len(blocks):  # assistant
        va_show_block_details(blocks[block_num], state)  # assistant
    else:  # assistant
        print("Block number out of range.")  # assistant
        print(VIEW_LABEL)  # assistant


def va_search_transaction(tx_query, chain_file=POS_CHAIN_FILE, wallet_folder=WALLET_FOLDER):  # assistant
    state = load_pos_state_bot(chain_file, wallet_folder)  # assistant
    matches = []  # assistant
    for blk in state["blocks"]:  # assistant
        for tx in blk["transactions"]:  # assistant
            if tx["id"] == tx_query or tx["id"].startswith(tx_query):  # assistant
                matches.append((tx, blk["header"]["index"], "confirmed"))  # assistant
    for tx in state["waiting"]:  # assistant
        if tx["id"] == tx_query or tx["id"].startswith(tx_query):  # assistant
            matches.append((tx, None, "waiting"))  # assistant

    if not matches:  # assistant
        print(f"Transaction '{tx_query}' not found.")  # assistant
        print(VIEW_LABEL)  # assistant
        return None  # assistant

    tx, blk_num, status = matches[0]  # assistant
    print(f"\n=== Transaction Search Result ===")  # assistant
    print(f"  ID:           {tx['id']}")  # assistant
    print(f"  Type:         {tx['type']}")  # assistant
    print(f"  Status:       {status}")  # assistant
    print(f"  Block number: {blk_num if blk_num is not None else 'None (waiting)'}")  # assistant
    print(f"  Note:         {tx['note']}")  # assistant
    print(f"  Timestamp:    {tx['timestamp']}")  # assistant
    print(f"  Inputs ({len(tx.get('inputs', []))}):")  # assistant
    for inp in tx.get("inputs", []):  # assistant
        print(f"    - tx_id={inp['tx_id'][:16]}... output_index={inp['output_index']}")  # assistant
    print(f"  Outputs ({len(tx.get('outputs', []))}):")  # assistant
    for idx, out in enumerate(tx.get("outputs", [])):  # assistant
        lock_str = "locked" if out.get("locked") else "unlocked"  # assistant
        print(f"    - [{idx}] {va_name_for(out['address'], state)} ({va_short_addr(out['address'])}): {out['amount']} ({lock_str})")  # assistant
    print(VIEW_LABEL)  # assistant
    return tx, blk_num, status  # assistant


def va_show_waiting(state):  # assistant
    stakes = get_stakes_bot(state["utxos"])  # assistant
    print("\n=== Current Stakes ===")  # assistant
    for addr in sorted(stakes):  # assistant
        print(f"  {va_name_for(addr, state)}: {stakes[addr]} locked")  # assistant
    print(f"\n=== Waiting Transactions ({len(state['waiting'])}) ===")  # assistant
    for i, tx in enumerate(state["waiting"]):  # assistant
        print(f"  [{i}] {tx['type']} | id={tx['id'][:16]}... | note={tx['note']}")  # assistant
    print(VIEW_LABEL)  # assistant


def va_check_tx_merkle(chain_file=POS_CHAIN_FILE, wallet_folder=WALLET_FOLDER):  # assistant
    state = load_pos_state_bot(chain_file, wallet_folder)  # assistant
    blocks = state["blocks"]  # assistant
    try:  # assistant
        block_num = int(input("Block number: ").strip())  # assistant
        if block_num < 0 or block_num >= len(blocks):  # assistant
            print("Invalid block number.")  # assistant
            print(VIEW_LABEL)  # assistant
            return  # assistant
    except ValueError:  # assistant
        print("Please enter a valid number.")  # assistant
        print(VIEW_LABEL)  # assistant
        return  # assistant

    block = blocks[block_num]  # assistant
    txs = block["transactions"]  # assistant
    records = [json.dumps(tx, sort_keys=True) for tx in txs]  # assistant
    print(f"Transactions in block {block_num}:")  # assistant
    for idx, tx in enumerate(txs):  # assistant
        print(f"  [{idx}] {tx['type']} ({tx['id'][:16]}...) note={tx['note']}")  # assistant

    try:  # assistant
        tx_idx = int(input("Transaction index: ").strip())  # assistant
        if tx_idx < 0 or tx_idx >= len(txs):  # assistant
            print("Invalid transaction index.")  # assistant
            print(VIEW_LABEL)  # assistant
            return  # assistant
    except ValueError:  # assistant
        print("Please enter a valid number.")  # assistant
        print(VIEW_LABEL)  # assistant
        return  # assistant

    proof = merkle_proof(records, tx_idx)  # assistant
    root = block["header"]["merkle_root"]  # assistant
    ok = verify_proof(records[tx_idx], proof, root)  # assistant
    print(f"\nProof steps ({len(proof)}):")  # assistant
    for sib, side in proof:  # assistant
        print(f"  ({side}) {sib}")  # assistant
    print(f"Valid: {ok}")  # assistant
    print(VIEW_LABEL)  # assistant


def va_main(chain_file=POS_CHAIN_FILE, wallet_folder=WALLET_FOLDER):  # assistant
    load_pos_state_bot(chain_file, wallet_folder)  # assistant
    name = input(f"Enter account name (default: {STARTING_VALIDATOR}): ").strip() or STARTING_VALIDATOR  # assistant
    wallet = va_create_account(name, chain_file, wallet_folder)  # assistant

    while True:  # assistant
        state = load_pos_state_bot(chain_file, wallet_folder)  # assistant
        va_show_menu(wallet, state, chain_file, wallet_folder)  # assistant
        choice = input("Choose an option: ").strip()  # assistant

        if choice == "1":  # assistant
            new_name = input("Enter account name: ").strip()  # assistant
            if new_name:  # assistant
                wallet = va_create_account(new_name, chain_file, wallet_folder)  # assistant
        elif choice == "2":  # assistant
            va_show_accounts(chain_file, wallet_folder)  # assistant
        elif choice == "3":  # assistant
            recv_name = input("Receiver account name: ").strip()  # assistant
            recv_path = os.path.join(wallet_folder, f"{recv_name}_wallet.json")  # assistant
            if not os.path.exists(recv_path):  # assistant
                print(f"Account '{recv_name}' not found.")  # assistant
                print(VIEW_LABEL)  # assistant
                continue  # assistant
            recv_wallet = load_wallet_artificial(recv_name, wallet_folder)  # assistant
            try:  # assistant
                amt = int(input("Amount to send: ").strip())  # assistant
            except ValueError:  # assistant
                print("Invalid amount.")  # assistant
                print(VIEW_LABEL)  # assistant
                continue  # assistant
            note = input("Note: ").strip() or "machine-made"  # assistant
            tx = create_transfer(wallet, recv_wallet["address"], amt, state["utxos"], note=note, waiting=state["waiting"])  # assistant
            if add_transaction_bot(tx, sender=wallet["address"], sender_name=wallet["name"], path=chain_file, wallet_folder=wallet_folder):  # assistant
                print(f"Transfer added to waiting list (id: {tx['id'][:16]}...).")  # assistant
            print(VIEW_LABEL)  # assistant
        elif choice == "4":  # assistant
            try:  # assistant
                amt = int(input("Amount to stake: ").strip())  # assistant
            except ValueError:  # assistant
                print("Invalid amount.")  # assistant
                print(VIEW_LABEL)  # assistant
                continue  # assistant
            tx = create_stake(wallet, amt, state["utxos"], waiting=state["waiting"])  # assistant
            if add_transaction_bot(tx, sender=wallet["address"], sender_name=wallet["name"], path=chain_file, wallet_folder=wallet_folder):  # assistant
                print(f"Stake transaction added to waiting list (id: {tx['id'][:16]}...).")  # assistant
            print(VIEW_LABEL)  # assistant
        elif choice == "5":  # assistant
            try:  # assistant
                amt = int(input("Amount to unstake: ").strip())  # assistant
            except ValueError:  # assistant
                print("Invalid amount.")  # assistant
                print(VIEW_LABEL)  # assistant
                continue  # assistant
            tx = create_unstake(wallet, amt, state["utxos"], waiting=state["waiting"])  # assistant
            if add_transaction_bot(tx, sender=wallet["address"], sender_name=wallet["name"], path=chain_file, wallet_folder=wallet_folder):  # assistant
                print(f"Unstake transaction added to waiting list (id: {tx['id'][:16]}...).")  # assistant
            print(VIEW_LABEL)  # assistant
        elif choice == "6":  # assistant
            va_show_waiting(state)  # assistant
        elif choice == "7":  # assistant
            create_block_bot(wallet, path=chain_file, wallet_folder=wallet_folder)  # assistant
            print(VIEW_LABEL)  # assistant
        elif choice == "8":  # assistant
            verify_pos_chain_bot(path=chain_file, wallet_folder=wallet_folder)  # assistant
            print(VIEW_LABEL)  # assistant
        elif choice == "9":  # assistant
            va_show_blocks(chain_file, wallet_folder)  # assistant
        elif choice == "10":  # assistant
            tx_id = input("Enter transaction ID (full or prefix): ").strip()  # assistant
            if tx_id:  # assistant
                va_search_transaction(tx_id, chain_file, wallet_folder)  # assistant
        elif choice == "11":  # assistant
            va_check_tx_merkle(chain_file, wallet_folder)  # assistant
        elif choice == "12":  # assistant
            run_experiment_bot(100, (50, 30, 20))  # assistant
            print(VIEW_LABEL)  # assistant
        elif choice == "13":  # assistant
            demonstrate_four_attacks()  # assistant
            print(VIEW_LABEL)  # assistant
        elif choice == "0":  # assistant
            print("Bye!")  # assistant
            print(VIEW_LABEL)  # assistant
            break  # assistant
        else:  # assistant
            print("Unknown option. Please choose 0-13.")  # assistant
            print(VIEW_LABEL)  # assistant


if __name__ == "__main__":  # assistant
    va_main()  # assistant
