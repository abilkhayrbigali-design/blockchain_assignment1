# This file contains machine-generated lines (generated)
import json
import time

from hash import sha256
from signature import sign, verify
from wallet import address_to_public_key_artificial

VALID_TYPES = {"faucet", "reward", "transfer", "stake", "unstake", "genesis"}
SYSTEM_TYPES = {"faucet", "reward", "genesis"}


def utxo_key(tx_id, output_index):
    return f"{tx_id}:{output_index}"


def get_utxo(utxos, tx_id, output_index):
    key = utxo_key(tx_id, output_index)
    if key in utxos:
        return utxos[key]
    return utxos.get((tx_id, output_index))


def signing_payload(tx):
    refs = [
        {"tx_id": inp["tx_id"], "output_index": inp["output_index"]}
        for inp in tx["inputs"]
    ]
    data = {
        "type": tx["type"],
        "inputs": refs,
        "outputs": tx["outputs"],
        "note": tx["note"],
    }
    return json.dumps(data, sort_keys=True)


def compute_tx_id(tx):
    refs = [
        {"tx_id": inp["tx_id"], "output_index": inp["output_index"]}
        for inp in tx["inputs"]
    ]
    data = {
        "type": tx["type"],
        "inputs": refs,
        "outputs": tx["outputs"],
        "note": tx["note"],
        "timestamp": tx["timestamp"],
    }
    return sha256(json.dumps(data, sort_keys=True))


def create_system_tx(tx_type, outputs, note="", timestamp=None):
    if tx_type not in SYSTEM_TYPES:
        raise ValueError(f"Not a system transaction type: {tx_type}")
    tx = {
        "type": tx_type,
        "inputs": [],
        "outputs": [
            {
                "address": out["address"],
                "amount": out["amount"],
                "locked": bool(out.get("locked", False)),
            }
            for out in outputs
        ],
        "note": note,
        "timestamp": int(time.time()) if timestamp is None else timestamp,
    }
    tx["id"] = compute_tx_id(tx)
    return tx


def create_transaction(tx_type, input_refs, outputs, private_key, note="", timestamp=None):
    if tx_type not in {"transfer", "stake", "unstake"}:
        raise ValueError(f"Unsupported user transaction type: {tx_type}")
    tx = {
        "type": tx_type,
        "inputs": [
            {"tx_id": ref["tx_id"], "output_index": ref["output_index"]}
            for ref in input_refs
        ],
        "outputs": [
            {
                "address": out["address"],
                "amount": out["amount"],
                "locked": bool(out.get("locked", False)),
            }
            for out in outputs
        ],
        "note": note,
        "timestamp": int(time.time()) if timestamp is None else timestamp,
    }
    sig = sign(signing_payload(tx), private_key)
    for inp in tx["inputs"]:
        inp["signature"] = sig
    tx["id"] = compute_tx_id(tx)
    return tx


def _select_utxos(address, amount, utxos, locked=False, waiting=None):
    waiting_refs = {
        (inp["tx_id"], inp["output_index"])
        for wtx in (waiting or [])
        for inp in wtx.get("inputs", [])
    }
    selected = []
    total = 0
    for key, u in utxos.items():
        tx_id, idx = key.split(":") if isinstance(key, str) else key
        idx = int(idx)
        if u["address"] != address or bool(u.get("locked", False)) != locked:
            continue
        if (tx_id, idx) in waiting_refs:
            continue
        selected.append({"tx_id": tx_id, "output_index": idx})
        total += u["amount"]
        if total >= amount:
            return selected, total
    return selected, total


def create_transfer(sender_wallet, receiver_address, amount, utxos, note="", waiting=None):
    refs, total = _select_utxos(
        sender_wallet["address"], amount, utxos, locked=False, waiting=waiting
    )
    outputs = [{"address": receiver_address, "amount": amount, "locked": False}]
    if total > amount:
        outputs.append(
            {"address": sender_wallet["address"], "amount": total - amount, "locked": False}
        )
    return create_transaction("transfer", refs, outputs, sender_wallet["private_key"], note=note)


def create_stake(sender_wallet, amount, utxos, note="stake", waiting=None):
    refs, total = _select_utxos(
        sender_wallet["address"], amount, utxos, locked=False, waiting=waiting
    )
    outputs = [{"address": sender_wallet["address"], "amount": amount, "locked": True}]
    if total > amount:
        outputs.append(
            {"address": sender_wallet["address"], "amount": total - amount, "locked": False}
        )
    return create_transaction("stake", refs, outputs, sender_wallet["private_key"], note=note)


def create_unstake(sender_wallet, amount, utxos, note="unstake", waiting=None):
    refs, total = _select_utxos(
        sender_wallet["address"], amount, utxos, locked=True, waiting=waiting
    )
    outputs = [{"address": sender_wallet["address"], "amount": amount, "locked": False}]
    if total > amount:
        outputs.append(
            {"address": sender_wallet["address"], "amount": total - amount, "locked": True}
        )
    return create_transaction("unstake", refs, outputs, sender_wallet["private_key"], note=note)


def gen_validate_transaction(tx, utxos, waiting=None, sender=None):  # generated
    gen_waiting = waiting or []  # generated
    gen_tx_type = tx.get("type")  # generated

    if gen_tx_type not in VALID_TYPES:  # generated
        print(f"Rejected: unknown transaction type '{gen_tx_type}'.")  # generated
        return False  # generated

    gen_outputs = tx.get("outputs", [])  # generated
    if not gen_outputs:  # generated
        print("Rejected: transaction has no outputs.")  # generated
        return False  # generated

    # Rule 5: amount must be a positive whole number
    gen_total_out = 0  # generated
    for gen_out in gen_outputs:  # generated
        gen_amt = gen_out.get("amount")  # generated
        if not isinstance(gen_amt, int) or isinstance(gen_amt, bool) or gen_amt <= 0:  # generated
            print(f"Rejected: invalid amount '{gen_amt}' (must be positive whole number).")  # generated
            return False  # generated
        gen_total_out += gen_amt  # generated

    # Rules 1-4 and 6 do not apply to faucet, reward, genesis
    if gen_tx_type in SYSTEM_TYPES:  # generated
        return True  # generated

    gen_inputs = tx.get("inputs", [])  # generated
    if not gen_inputs:  # generated
        print("Rejected: user transaction must have at least one input.")  # generated
        return False  # generated

    gen_waiting_used = {  # generated
        utxo_key(gen_i["tx_id"], gen_i["output_index"])  # generated
        for gen_w in gen_waiting  # generated
        for gen_i in gen_w.get("inputs", [])  # generated
    }  # generated

    gen_seen = set()  # generated
    gen_total_in = 0  # generated
    gen_owner = sender  # generated
    gen_payload = signing_payload(tx)  # generated

    for gen_inp in gen_inputs:  # generated
        gen_k = utxo_key(gen_inp["tx_id"], gen_inp["output_index"])  # generated
        gen_u = get_utxo(utxos, gen_inp["tx_id"], gen_inp["output_index"])  # generated

        # Rule 1: input must exist and be unspent
        if gen_u is None:  # generated
            print(f"Rejected: input {gen_k} does not exist or is already spent.")  # generated
            return False  # generated

        # Rule 2: no double spend in this tx or waiting txs
        if gen_k in gen_seen or gen_k in gen_waiting_used:  # generated
            print(f"Rejected: output {gen_k} is used twice.")  # generated
            return False  # generated
        gen_seen.add(gen_k)  # generated

        # Rule 3: input belongs to sender
        if gen_owner is None:  # generated
            gen_owner = gen_u["address"]  # generated
        elif gen_u["address"] != gen_owner:  # generated
            print(f"Rejected: input {gen_k} does not belong to the sender.")  # generated
            return False  # generated

        # Rule 4: valid signature
        gen_pub = address_to_public_key_artificial(gen_u["address"])  # generated
        if "signature" not in gen_inp or not verify(gen_payload, gen_inp["signature"], gen_pub):  # generated
            print(f"Rejected: wrong signature for input {gen_k}.")  # generated
            return False  # generated

        # Rule 7: transfer or stake cannot spend locked output; unstake must spend locked
        gen_is_locked = bool(gen_u.get("locked", False))  # generated
        if gen_tx_type in ("transfer", "stake") and gen_is_locked:  # generated
            print(f"Rejected: {gen_tx_type} cannot spend locked output {gen_k}.")  # generated
            return False  # generated
        if gen_tx_type == "unstake" and not gen_is_locked:  # generated
            print(f"Rejected: unstake must spend a locked output ({gen_k} is unlocked).")  # generated
            return False  # generated

        gen_total_in += gen_u["amount"]  # generated

    # Rule 6: sum of inputs == sum of outputs
    if gen_total_in != gen_total_out:  # generated
        print(f"Rejected: sum of inputs ({gen_total_in}) != sum of outputs ({gen_total_out}).")  # generated
        return False  # generated

    # Rule 8: unstake must leave at least 1 locked coin in the whole system
    if gen_tx_type == "unstake":  # generated
        gen_locked_now = sum(u["amount"] for u in utxos.values() if u.get("locked", False))  # generated
        gen_locked_spent = sum(  # generated
            get_utxo(utxos, i["tx_id"], i["output_index"])["amount"]  # generated
            for i in gen_inputs  # generated
        )  # generated
        gen_locked_new = sum(o["amount"] for o in gen_outputs if o.get("locked", False))  # generated
        if gen_locked_now - gen_locked_spent + gen_locked_new <= 0:  # generated
            print("Rejected: unstake would leave no locked coins in the whole system.")  # generated
            return False  # generated

    return True  # generated


validate_transaction = gen_validate_transaction  # generated


def gen_apply_tx_to_utxos(tx, utxos):  # generated
    for gen_inp in tx.get("inputs", []):  # generated
        gen_k = utxo_key(gen_inp["tx_id"], gen_inp["output_index"])  # generated
        utxos.pop(gen_k, None)  # generated
        utxos.pop((gen_inp["tx_id"], gen_inp["output_index"]), None)  # generated
    for gen_idx, gen_out in enumerate(tx.get("outputs", [])):  # generated
        utxos[utxo_key(tx["id"], gen_idx)] = {  # generated
            "address": gen_out["address"],  # generated
            "amount": gen_out["amount"],  # generated
            "locked": bool(gen_out.get("locked", False)),  # generated
        }  # generated
    return utxos  # generated
