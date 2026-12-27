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


def validate_transaction(tx, utxos, waiting=None, sender=None, block_num=None):
    prefix = f"Block {block_num}" if block_num is not None else "Rejected"
    waiting = waiting or []
    tx_type = tx.get("type")

    if tx_type not in VALID_TYPES:
        print(f"{prefix}: unknown transaction type '{tx_type}'.")
        return False

    outputs = tx.get("outputs", [])
    if not outputs:
        print(f"{prefix}: transaction has no outputs.")
        return False

    # Rule 5: amount must be a positive whole number
    total_out = 0
    for out in outputs:
        amt = out.get("amount")
        if not isinstance(amt, int) or isinstance(amt, bool) or amt <= 0:
            print(f"{prefix}: invalid amount '{amt}' (must be positive whole number).")
            return False
        total_out += amt

    # Verify transaction id matches hash of all fields without signatures
    try:
        expected_id = compute_tx_id(tx)
    except (KeyError, TypeError):
        print(f"{prefix}: transaction is missing required fields.")
        return False
    if tx.get("id") != expected_id:
        print(f"{prefix}: transaction id does not match its contents.")
        return False

    # Rules 1-4 and 6 do not apply to faucet, reward, genesis
    if tx_type in SYSTEM_TYPES:
        if tx.get("inputs"):
            print(f"{prefix}: system transaction '{tx_type}' must not have inputs.")
            return False
        return True

    inputs = tx.get("inputs", [])
    if not inputs:
        print(f"{prefix}: user transaction must have at least one input.")
        return False

    waiting_used = {
        utxo_key(i["tx_id"], i["output_index"])
        for w in waiting
        for i in w.get("inputs", [])
    }

    seen = set()
    total_in = 0
    owner = sender
    payload = signing_payload(tx)

    for inp in inputs:
        k = utxo_key(inp["tx_id"], inp["output_index"])
        u = get_utxo(utxos, inp["tx_id"], inp["output_index"])

        # Rule 1: input must exist and be unspent
        if u is None:
            print(f"{prefix}: double spend or missing input ({k} does not exist or is already spent).")
            return False

        # Rule 2: no double spend in this tx or waiting txs
        if k in seen or k in waiting_used:
            print(f"{prefix}: double spend (output {k} is used twice).")
            return False
        seen.add(k)

        # Rule 3: input belongs to sender
        if owner is None:
            owner = u["address"]
        elif u["address"] != owner:
            print(f"{prefix}: input {k} does not belong to the sender.")
            return False

        # Rule 4: valid signature
        pub = address_to_public_key_artificial(u["address"])
        sig = inp.get("signature")
        if not isinstance(sig, int) or isinstance(sig, bool) or not verify(payload, sig, pub):
            print(f"{prefix}: wrong signature for input {k}.")
            return False

        # Rule 7: transfer or stake cannot spend locked output; unstake must spend locked
        is_locked = bool(u.get("locked", False))
        if tx_type in ("transfer", "stake") and is_locked:
            print(f"{prefix}: {tx_type} cannot spend locked output {k}.")
            return False
        if tx_type == "unstake" and not is_locked:
            print(f"{prefix}: unstake must spend a locked output ({k} is unlocked).")
            return False

        total_in += u["amount"]

    # Rule 6: sum of inputs == sum of outputs
    if total_in != total_out:
        print(f"{prefix}: sum of inputs ({total_in}) != sum of outputs ({total_out}).")
        return False

    # Rule 8: unstake must leave at least 1 locked coin in the whole system
    if tx_type == "unstake":
        locked_now = sum(u["amount"] for u in utxos.values() if u.get("locked", False))
        waiting_locked_spent = 0
        waiting_locked_new = 0
        for w in waiting:
            for wi in w.get("inputs", []):
                wu = get_utxo(utxos, wi["tx_id"], wi["output_index"])
                if wu is not None and wu.get("locked", False):
                    waiting_locked_spent += wu["amount"]
            for wo in w.get("outputs", []):
                if wo.get("locked", False):
                    waiting_locked_new += wo["amount"]
        locked_spent = sum(
            get_utxo(utxos, i["tx_id"], i["output_index"])["amount"]
            for i in inputs
        )
        locked_new = sum(o["amount"] for o in outputs if o.get("locked", False))
        remaining_locked = (
            locked_now - waiting_locked_spent + waiting_locked_new - locked_spent + locked_new
        )
        if remaining_locked <= 0:
            print(f"{prefix}: unstake would leave no locked coins in the whole system.")
            return False

    return True


def apply_tx_to_utxos(tx, utxos):
    for inp in tx.get("inputs", []):
        k = utxo_key(inp["tx_id"], inp["output_index"])
        utxos.pop(k, None)
        utxos.pop((inp["tx_id"], inp["output_index"]), None)
    for idx, out in enumerate(tx.get("outputs", [])):
        utxos[utxo_key(tx["id"], idx)] = {
            "address": out["address"],
            "amount": out["amount"],
            "locked": bool(out.get("locked", False)),
        }
    return utxos
