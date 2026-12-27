# This file contains machine-generated lines (artificial)
import json, os, time
from hash import sha256
from Asymmetric_encription import generate_keys


def public_key_to_address_artificial(public_key):  # artificial
    return f"{public_key[0]}:{public_key[1]}"  # artificial


def address_to_public_key_artificial(address):  # artificial
    e_str, n_str = address.split(":")  # artificial
    return (int(e_str), int(n_str))  # artificial


def load_wallet_artificial(name, folder="wallets"):  # artificial
    path = os.path.join(folder, f"{name}_wallet.json")  # artificial
    with open(path, "r", encoding="utf-8") as f:  # artificial
        return json.load(f)  # artificial

def create_wallet(name, folder="wallets"): 
    if not os.path.exists(folder): 
        os.makedirs(folder) 
    public_key, private_key = generate_keys()  
    address = public_key_to_address_artificial(public_key)  
    wallet_data = {  
        "name": name,  
        "private_key": private_key,  
        "public_key": public_key,  
        "address": address, 
        "created_at": time.time(),  
    }  
    path = os.path.join(folder, f"{name}_wallet.json")  
    with open(path, "w", encoding="utf-8") as f:  
        json.dump(wallet_data, f, indent=4)  
    return wallet_data

def make_faucet_tx(address, amount = 100, note ="faucet"):
    tx = {
        "type": "faucet",
        "inputs": [],
        "outputs": [{"address": address, "amount": amount, "locked": False}],
        "note": note,
        "timestamp": int(time.time())
    }
    tx["id"] = sha256(json.dumps(tx, sort_keys=True).encode("utf-8"))
    return tx
def get_balance(address, utxos):
    available, locked = 0,0
    for u in utxos.values():
        if u["address"] == address:
            if u.get("locked", False):
                locked += u["amount"]
            else:
                available += u["amount"]
    return available, locked