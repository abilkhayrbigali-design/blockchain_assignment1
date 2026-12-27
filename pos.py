# This file contains machine-generated lines (bot)
import json  # bot
import os  # bot
import time  # bot

from Asymmetric_encription import generate_keys  # bot
from hash import sha256  # bot
from merkle import merkle_root  # bot
from signature import sign, verify  # bot
from transaction import (  # bot
    apply_tx_to_utxos,  # bot
    create_system_tx,  # bot
    validate_transaction,  # bot
)  # bot
from wallet import (  # bot
    address_to_public_key_artificial,  # bot
    create_wallet,  # bot
    load_wallet_artificial,  # bot
    public_key_to_address_artificial,  # bot
)  # bot

POS_CHAIN_FILE = "pos_chain.json"  # bot
STARTING_VALIDATOR = "Victor_bot"  # bot
GENESIS_STAKE = 50  # bot
BLOCK_REWARD = 10  # bot


def hash_pos_header_bot(index, timestamp, prev_hash, m_root, validator):  # bot
    header_text = f"{index}|{timestamp}|{prev_hash}|{m_root}|{validator}"  # bot
    return sha256(header_text)  # bot


def tx_merkle_root_bot(transactions):  # bot
    return merkle_root([json.dumps(tx, sort_keys=True) for tx in transactions])  # bot


def save_pos_state_bot(state, path=POS_CHAIN_FILE):  # bot
    with open(path, "w", encoding="utf-8") as f:  # bot
        json.dump(state, f, indent=2, ensure_ascii=False)  # bot


def setup_genesis_bot(path=POS_CHAIN_FILE, wallet_folder="wallets"):  # bot
    w_path = os.path.join(wallet_folder, f"{STARTING_VALIDATOR}_wallet.json")  # bot
    if os.path.exists(w_path):  # bot
        w = load_wallet_artificial(STARTING_VALIDATOR, wallet_folder)  # bot
    else:  # bot
        w = create_wallet(STARTING_VALIDATOR, wallet_folder)  # bot
    g_tx = create_system_tx(  # bot
        "genesis",  # bot
        [{"address": w["address"], "amount": GENESIS_STAKE, "locked": True}],  # bot
        note="genesis",  # bot
    )  # bot
    utxos = apply_tx_to_utxos(g_tx, {})  # bot
    ts = int(time.time())  # bot
    m_root = tx_merkle_root_bot([g_tx])  # bot
    b_hash = hash_pos_header_bot(0, ts, "0" * 64, m_root, None)  # bot
    genesis = {  # bot
        "header": {  # bot
            "index": 0,  # bot
            "timestamp": ts,  # bot
            "prev_hash": "0" * 64,  # bot
            "merkle_root": m_root,  # bot
            "validator": None,  # bot
            "validator_name": None,  # bot
            "signature": None,  # bot
        },  # bot
        "hash": b_hash,  # bot
        "transactions": [g_tx],  # bot
    }  # bot
    state = {  # bot
        "blocks": [genesis],  # bot
        "waiting": [],  # bot
        "utxos": utxos,  # bot
        "validators": {w["address"]: STARTING_VALIDATOR},  # bot
    }  # bot
    save_pos_state_bot(state, path)  # bot
    return state  # bot


def load_pos_state_bot(path=POS_CHAIN_FILE, wallet_folder="wallets"):  # bot
    if not os.path.exists(path):  # bot
        return setup_genesis_bot(path, wallet_folder)  # bot
    with open(path, "r", encoding="utf-8") as f:  # bot
        return json.load(f)  # bot


def register_validator_name_bot(address, name, path=POS_CHAIN_FILE, wallet_folder="wallets"):  # bot
    state = load_pos_state_bot(path, wallet_folder)  # bot
    state["validators"][address] = name  # bot
    save_pos_state_bot(state, path)  # bot


def get_stakes_bot(utxos):  # bot
    stakes = {}  # bot
    for u in utxos.values():  # bot
        if u.get("locked", False) and u["amount"] > 0:  # bot
            addr = u["address"]  # bot
            stakes[addr] = stakes.get(addr, 0) + u["amount"]  # bot
    return stakes  # bot


def choose_validator_bot(prev_hash, block_index, stakes):  # bot
    total_stake = sum(stakes.values())  # bot
    if total_stake <= 0:  # bot
        raise ValueError("No locked coins in the system; cannot choose a validator.")  # bot
    seed = int(sha256(f"{prev_hash}{block_index}"), 16)  # bot
    ticket = seed % total_stake  # bot
    running = 0  # bot
    for addr in sorted(stakes):  # bot
        running += stakes[addr]  # bot
        if running > ticket:  # bot
            return addr  # bot
    return sorted(stakes)[-1]  # bot


def add_transaction_bot(tx, sender=None, sender_name=None, path=POS_CHAIN_FILE, wallet_folder="wallets"):  # bot
    state = load_pos_state_bot(path, wallet_folder)  # bot
    if not validate_transaction(tx, state["utxos"], waiting=state["waiting"], sender=sender):  # bot
        return False  # bot
    state["waiting"].append(tx)  # bot
    if sender and sender_name:  # bot
        state["validators"][sender] = sender_name  # bot
    save_pos_state_bot(state, path)  # bot
    return True  # bot


def next_validator_info_bot(path=POS_CHAIN_FILE, wallet_folder="wallets"):  # bot
    state = load_pos_state_bot(path, wallet_folder)  # bot
    stakes = get_stakes_bot(state["utxos"])  # bot
    index = len(state["blocks"])  # bot
    prev_hash = state["blocks"][-1]["hash"]  # bot
    chosen_addr = choose_validator_bot(prev_hash, index, stakes)  # bot
    chosen_name = state["validators"].get(chosen_addr, chosen_addr[:16] + "...")  # bot
    return index, chosen_addr, chosen_name  # bot


def create_block_bot(wallet, path=POS_CHAIN_FILE, wallet_folder="wallets"):  # bot
    state = load_pos_state_bot(path, wallet_folder)  # bot
    stakes = get_stakes_bot(state["utxos"])  # bot
    index = len(state["blocks"])  # bot
    prev_hash = state["blocks"][-1]["hash"]  # bot
    chosen_addr = choose_validator_bot(prev_hash, index, stakes)  # bot
    chosen_name = state["validators"].get(chosen_addr, chosen_addr[:16] + "...")  # bot

    has_key = (  # bot
        wallet is not None  # bot
        and wallet.get("address") == chosen_addr  # bot
        and wallet.get("private_key") is not None  # bot
    )  # bot
    if not has_key:  # bot
        print(f"Cannot create block {index}: it is {chosen_name}'s turn.")  # bot
        return None  # bot

    if wallet.get("name"):  # bot
        chosen_name = wallet["name"]  # bot
        state["validators"][chosen_addr] = chosen_name  # bot

    reward_tx = create_system_tx(  # bot
        "reward",  # bot
        [{"address": chosen_addr, "amount": BLOCK_REWARD, "locked": False}],  # bot
        note="block reward",  # bot
    )  # bot

    working_utxos = dict(state["utxos"])  # bot
    valid_waiting = []  # bot
    for wtx in state["waiting"]:  # bot
        if validate_transaction(wtx, working_utxos, waiting=[]):  # bot
            apply_tx_to_utxos(wtx, working_utxos)  # bot
            valid_waiting.append(wtx)  # bot

    apply_tx_to_utxos(reward_tx, working_utxos)  # bot
    transactions = [reward_tx] + valid_waiting  # bot

    ts = int(time.time())  # bot
    m_root = tx_merkle_root_bot(transactions)  # bot
    block_hash = hash_pos_header_bot(index, ts, prev_hash, m_root, chosen_addr)  # bot
    signature = sign(block_hash, wallet["private_key"])  # bot

    new_block = {  # bot
        "header": {  # bot
            "index": index,  # bot
            "timestamp": ts,  # bot
            "prev_hash": prev_hash,  # bot
            "merkle_root": m_root,  # bot
            "validator": chosen_addr,  # bot
            "validator_name": chosen_name,  # bot
            "signature": signature,  # bot
        },  # bot
        "hash": block_hash,  # bot
        "transactions": transactions,  # bot
    }  # bot

    state["blocks"].append(new_block)  # bot
    state["utxos"] = working_utxos  # bot
    state["waiting"] = []  # bot
    save_pos_state_bot(state, path)  # bot

    print(f"Block {index} created by {chosen_name}")  # bot
    print(f"  Transactions: {len(transactions)}")  # bot
    print(f"  Merkle root:  {m_root}")  # bot
    print(f"  Block hash:   {block_hash}")  # bot
    return new_block  # bot


def verify_pos_chain_bot(path=POS_CHAIN_FILE, wallet_folder="wallets"):  # bot
    state = load_pos_state_bot(path, wallet_folder)  # bot
    blocks = state["blocks"]  # bot
    replayed_utxos = {}  # bot

    for i, block in enumerate(blocks):  # bot
        h = block["header"]  # bot
        txs = block["transactions"]  # bot
        if h["index"] != i:  # bot
            print(f"Block {i}: wrong block index.")  # bot
            return False  # bot
        if tx_merkle_root_bot(txs) != h["merkle_root"]:  # bot
            print(f"Block {i}: Merkle root mismatch.")  # bot
            return False  # bot
        recalc_hash = hash_pos_header_bot(  # bot
            h["index"], h["timestamp"], h["prev_hash"], h["merkle_root"], h["validator"]  # bot
        )  # bot
        if recalc_hash != block["hash"]:  # bot
            print(f"Block {i}: block hash mismatch.")  # bot
            return False  # bot

        if i == 0:  # bot
            if h["prev_hash"] != "0" * 64 or h["validator"] is not None or h["signature"] is not None:  # bot
                print("Block 0: invalid genesis header.")  # bot
                return False  # bot
            if len(txs) != 1 or txs[0].get("type") != "genesis":  # bot
                print("Block 0: genesis block must contain exactly one genesis transaction.")  # bot
                return False  # bot
            if not validate_transaction(txs[0], replayed_utxos):  # bot
                print("Block 0: invalid genesis transaction.")  # bot
                return False  # bot
            apply_tx_to_utxos(txs[0], replayed_utxos)  # bot
        else:  # bot
            if h["prev_hash"] != blocks[i - 1]["hash"]:  # bot
                print(f"Block {i}: previous hash mismatch.")  # bot
                return False  # bot
            stakes = get_stakes_bot(replayed_utxos)  # bot
            expected_validator = choose_validator_bot(h["prev_hash"], i, stakes)  # bot
            if h["validator"] != expected_validator:  # bot
                print(f"Block {i}: wrong validator selected.")  # bot
                return False  # bot
            pub = address_to_public_key_artificial(h["validator"])  # bot
            sig = h.get("signature")  # bot
            if not isinstance(sig, int) or isinstance(sig, bool) or not verify(block["hash"], sig, pub):  # bot
                print(f"Block {i}: invalid validator signature.")  # bot
                return False  # bot
            if not txs or txs[0].get("type") != "reward":  # bot
                print(f"Block {i}: missing reward transaction.")  # bot
                return False  # bot
            reward_outs = txs[0].get("outputs", [])  # bot
            if len(reward_outs) != 1 or reward_outs[0]["address"] != h["validator"] or reward_outs[0]["amount"] != BLOCK_REWARD:  # bot
                print(f"Block {i}: invalid reward transaction.")  # bot
                return False  # bot
            for tx in txs:  # bot
                if not validate_transaction(tx, replayed_utxos):  # bot
                    print(f"Block {i}: invalid transaction {tx.get('id')}.")  # bot
                    return False  # bot
                apply_tx_to_utxos(tx, replayed_utxos)  # bot

    print("PoS blockchain is valid.")  # bot
    return True  # bot


def run_experiment_bot(num_blocks=100, stakes=(50, 30, 20)):  # bot
    names = [STARTING_VALIDATOR] + [f"Validator_{i}" for i in range(2, len(stakes) + 1)]  # bot
    vals = {}  # bot
    stake_map = {}  # bot
    for name, amt in zip(names, stakes):  # bot
        pub, priv = generate_keys()  # bot
        addr = public_key_to_address_artificial(pub)  # bot
        vals[addr] = {"name": name, "public_key": pub, "private_key": priv}  # bot
        stake_map[addr] = amt  # bot

    counts = {addr: 0 for addr in vals}  # bot
    prev_hash = sha256("genesis-experiment")  # bot
    for idx in range(1, num_blocks + 1):  # bot
        chosen = choose_validator_bot(prev_hash, idx, stake_map)  # bot
        r_tx = create_system_tx(  # bot
            "reward",  # bot
            [{"address": chosen, "amount": BLOCK_REWARD, "locked": False}],  # bot
            note="block reward",  # bot
        )  # bot
        ts = int(time.time())  # bot
        m_root = tx_merkle_root_bot([r_tx])  # bot
        b_hash = hash_pos_header_bot(idx, ts, prev_hash, m_root, chosen)  # bot
        sig = sign(b_hash, vals[chosen]["private_key"])  # bot
        if not verify(b_hash, sig, vals[chosen]["public_key"]):  # bot
            raise RuntimeError(f"Block {idx} signature verification failed.")  # bot
        counts[chosen] += 1  # bot
        prev_hash = b_hash  # bot

    total_stake = sum(stake_map.values())  # bot
    print(f"\n=== PoS Experiment ({num_blocks} blocks, stakes {list(stakes)}) ===")  # bot
    for addr in sorted(vals, key=lambda a: -stake_map[a]):  # bot
        s_pct = stake_map[addr] / total_stake * 100  # bot
        b_pct = counts[addr] / num_blocks * 100  # bot
        print(f"{vals[addr]['name']:12s} | stake: {stake_map[addr]:3d} ({s_pct:5.1f}%) | blocks: {counts[addr]:3d} ({b_pct:5.1f}%)")  # bot
    return counts  # bot


if __name__ == "__main__":  # bot
    run_experiment_bot(100, (50, 30, 20))  # bot
