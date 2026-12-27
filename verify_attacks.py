import json
import os
import shutil
import tempfile

from pos import (
    add_transaction_bot,
    create_block_bot,
    hash_pos_header_bot,
    load_pos_state_bot,
    next_validator_info_bot,
    register_validator_name_bot,
    save_pos_state_bot,
    tx_merkle_root_bot,
    verify_pos_chain_bot,
)
from signature import sign
from transaction import compute_tx_id, create_stake, create_transfer
from wallet import create_wallet, load_wallet_artificial, make_faucet_tx


def build_valid_chain(chain_path, wallet_folder):
    load_pos_state_bot(chain_path, wallet_folder)
    victor = load_wallet_artificial("Victor_bot", wallet_folder)
    alice = create_wallet("Alice", wallet_folder)
    bob = create_wallet("Bob", wallet_folder)
    register_validator_name_bot(alice["address"], "Alice", chain_path, wallet_folder)
    register_validator_name_bot(bob["address"], "Bob", chain_path, wallet_folder)

    # Block 1: faucet 100 to Alice and 100 to Bob (created by Victor_bot)
    assert add_transaction_bot(make_faucet_tx(alice["address"], 100), path=chain_path, wallet_folder=wallet_folder)
    assert add_transaction_bot(make_faucet_tx(bob["address"], 100), path=chain_path, wallet_folder=wallet_folder)
    assert create_block_bot(victor, chain_path, wallet_folder) is not None

    # Block 2: Alice stakes 30 and sends 25 to Bob (created by Victor_bot)
    st = load_pos_state_bot(chain_path, wallet_folder)
    stake_tx = create_stake(alice, 30, st["utxos"], note="alice stake")
    assert add_transaction_bot(stake_tx, sender=alice["address"], sender_name="Alice", path=chain_path, wallet_folder=wallet_folder)
    st = load_pos_state_bot(chain_path, wallet_folder)
    assert create_block_bot(victor, chain_path, wallet_folder) is not None

    # Block 3: Alice sends 25 to Bob (created by whoever stakes select)
    st = load_pos_state_bot(chain_path, wallet_folder)
    transfer_tx = create_transfer(alice, bob["address"], 25, st["utxos"], note="for lunch")
    assert add_transaction_bot(transfer_tx, sender=alice["address"], sender_name="Alice", path=chain_path, wallet_folder=wallet_folder)
    wallets_by_addr = {victor["address"]: victor, alice["address"]: alice}
    _, chosen_addr, _ = next_validator_info_bot(chain_path, wallet_folder)
    assert create_block_bot(wallets_by_addr[chosen_addr], chain_path, wallet_folder) is not None

    # Block 4: another valid block for double-spend & wrong-validator attack tests
    _, chosen_addr, _ = next_validator_info_bot(chain_path, wallet_folder)
    assert create_block_bot(wallets_by_addr[chosen_addr], chain_path, wallet_folder) is not None

    return {"Victor_bot": victor, "Alice": alice, "Bob": bob}


def resign_block(block, validator_wallet):
    h = block["header"]
    h["merkle_root"] = tx_merkle_root_bot(block["transactions"])
    block["hash"] = hash_pos_header_bot(
        h["index"], h["timestamp"], h["prev_hash"], h["merkle_root"], h["validator"]
    )
    h["signature"] = sign(block["hash"], validator_wallet["private_key"])


def demonstrate_four_attacks():
    with tempfile.TemporaryDirectory() as tmp:
        wdir = os.path.join(tmp, "wallets")
        base_chain = os.path.join(tmp, "pos_chain.json")

        print("=== Building valid PoS blockchain ===")
        wallets = build_valid_chain(base_chain, wdir)
        wallets_by_addr = {w["address"]: w for w in wallets.values()}

        print("\n=== Verifying original chain ===")
        assert verify_pos_chain_bot(base_chain, wdir) is True

        # Attack 1: Changed amount (in a copy of the blockchain file)
        copy1 = os.path.join(tmp, "attack_1_changed_amount.json")
        shutil.copyfile(base_chain, copy1)
        st1 = load_pos_state_bot(copy1, wdir)
        # Change Alice's transfer amount from 25 to 999 in Block 3
        st1["blocks"][3]["transactions"][1]["outputs"][0]["amount"] = 999
        save_pos_state_bot(st1, copy1)
        print("\n=== Attack 1: Changed amount ===")
        assert verify_pos_chain_bot(copy1, wdir) is False

        # Attack 2: Double spend (in a copy of the blockchain file)
        copy2 = os.path.join(tmp, "attack_2_double_spend.json")
        shutil.copyfile(base_chain, copy2)
        st2 = load_pos_state_bot(copy2, wdir)
        # Re-insert Block 3's already-spent transfer transaction into Block 4 and re-sign Block 4
        spent_tx = st2["blocks"][3]["transactions"][1]
        st2["blocks"][4]["transactions"].append(spent_tx)
        b4_val = wallets_by_addr[st2["blocks"][4]["header"]["validator"]]
        resign_block(st2["blocks"][4], b4_val)
        save_pos_state_bot(st2, copy2)
        print("\n=== Attack 2: Double spend ===")
        assert verify_pos_chain_bot(copy2, wdir) is False

        # Attack 3: Forged signature (in a copy of the blockchain file)
        copy3 = os.path.join(tmp, "attack_3_forged_signature.json")
        shutil.copyfile(base_chain, copy3)
        st3 = load_pos_state_bot(copy3, wdir)
        # Forge the transaction signature inside Block 3 and re-sign Block 3 header so tx check runs
        st3["blocks"][3]["transactions"][1]["inputs"][0]["signature"] += 12345
        b3_val = wallets_by_addr[st3["blocks"][3]["header"]["validator"]]
        resign_block(st3["blocks"][3], b3_val)
        save_pos_state_bot(st3, copy3)
        print("\n=== Attack 3: Forged signature ===")
        assert verify_pos_chain_bot(copy3, wdir) is False

        # Attack 4: Block created by the wrong validator (in a copy of the blockchain file)
        copy4 = os.path.join(tmp, "attack_4_wrong_validator.json")
        shutil.copyfile(base_chain, copy4)
        st4 = load_pos_state_bot(copy4, wdir)
        # Replace Block 4's chosen validator with the other validator and sign with their real key
        chosen_addr = st4["blocks"][4]["header"]["validator"]
        wrong_wallet = (
            wallets["Alice"] if chosen_addr == wallets["Victor_bot"]["address"] else wallets["Victor_bot"]
        )
        st4["blocks"][4]["header"]["validator"] = wrong_wallet["address"]
        st4["blocks"][4]["header"]["validator_name"] = wrong_wallet["name"]
        st4["blocks"][4]["transactions"][0]["outputs"][0]["address"] = wrong_wallet["address"]
        st4["blocks"][4]["transactions"][0]["id"] = compute_tx_id(st4["blocks"][4]["transactions"][0])
        resign_block(st4["blocks"][4], wrong_wallet)
        save_pos_state_bot(st4, copy4)
        print("\n=== Attack 4: Wrong validator ===")
        assert verify_pos_chain_bot(copy4, wdir) is False

        # Extra checks for Task 6 items 4 & 5: duplicate faucet, bad reward, total coins
        copy5 = os.path.join(tmp, "attack_5_duplicate_faucet.json")
        shutil.copyfile(base_chain, copy5)
        st5 = load_pos_state_bot(copy5, wdir)
        dup_faucet = make_faucet_tx(wallets["Alice"]["address"], 100)
        st5["blocks"][4]["transactions"].append(dup_faucet)
        resign_block(st5["blocks"][4], wallets_by_addr[st5["blocks"][4]["header"]["validator"]])
        save_pos_state_bot(st5, copy5)
        print("\n=== Extra Check: Duplicate faucet ===")
        assert verify_pos_chain_bot(copy5, wdir) is False

        copy6 = os.path.join(tmp, "attack_6_inflated_reward.json")
        shutil.copyfile(base_chain, copy6)
        st6 = load_pos_state_bot(copy6, wdir)
        st6["blocks"][4]["transactions"][0]["outputs"][0]["amount"] = 50
        st6["blocks"][4]["transactions"][0]["id"] = compute_tx_id(st6["blocks"][4]["transactions"][0])
        resign_block(st6["blocks"][4], wallets_by_addr[st6["blocks"][4]["header"]["validator"]])
        save_pos_state_bot(st6, copy6)
        print("\n=== Extra Check: Inflated reward (50 instead of 10) ===")
        assert verify_pos_chain_bot(copy6, wdir) is False

        print("\nAll verification and attack detection checks passed!")


if __name__ == "__main__":
    demonstrate_four_attacks()
