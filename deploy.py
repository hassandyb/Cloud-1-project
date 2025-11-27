import subprocess
import sys
import time
import os
import requests
from dotenv import dotenv_values


config = dotenv_values('.env')

PUBLIC_SSH_KEY_PATH = config["PUBLIC_SSH_KEY_PATH"]
DO_API_TOKEN = config["DO_API_TOKEN"]
HEADERS = {"Authorization": f"Bearer {DO_API_TOKEN}"}

REGION = config["REGION"]
SIZE = config["SIZE"]
IMAGE = config["IMAGE"]

DROPLET_COUNT = int(config["DROPLET_COUNT"])
DROPLET_PREFIX = config["DROPLET_PREFIX"]
INVENTORY_FILE = config["INVENTORY_FILE"]


# Upload your SSH public key
def upload_ssh_key(name, public_key_path):
    with open(public_key_path, "r") as f:
        public_key = f.read().strip()

    payload = {"name": name, "public_key": public_key}

    response = requests.post(
        "https://api.digitalocean.com/v2/account/keys",
        headers=HEADERS,
        json=payload
    )

    if response.status_code == 201:
        print("SSH key uploaded.")
        return response.json()["ssh_key"]["id"]

    # Fallback: check existing keys
    keys = requests.get("https://api.digitalocean.com/v2/account/keys", headers=HEADERS).json()
    for key in keys["ssh_keys"]:
        if key["public_key"] == public_key:
            print("Existing SSH key found.")
            return key["id"]

    raise Exception("SSH key not found or upload failed.")


# Create Droplet
def create_droplet(name, region, size, image, ssh_key_id):
    payload = {
        "name": name,
        "region": region,
        "size": size,
        "image": image,
        "ssh_keys": [ssh_key_id],
        "backups": False,
        "ipv6": False,
        "tags": ["auto-created"]
    }

    response = requests.post(
        "https://api.digitalocean.com/v2/droplets",
        headers=HEADERS,
        json=payload
    )

    if response.status_code != 202:
        print("Response:", response.text)
        raise Exception("Droplet creation failed")

    droplet_id = response.json()["droplet"]["id"]
    print(f"{name} created with ID: {droplet_id}")
    return droplet_id


# Get Droplet IP
def wait_for_ip(droplet_id):
    print(f"Waiting for droplet {droplet_id} IP...")
    while True:
        response = requests.get(
            f"https://api.digitalocean.com/v2/droplets/{droplet_id}",
            headers=HEADERS
        ).json()

        networks = response["droplet"]["networks"]["v4"]
        for net in networks:
            if net["type"] == "public":
                return net["ip_address"]

        time.sleep(5)


# Write inventory.ini
def write_inventory(droplets):
    """
    ex: droplets = [{"name": "Frankfort", "ip": "123.45.67.89"}, ...]
    """
    with open(INVENTORY_FILE, "w") as f:
        f.write("[webservers]\n")
        for d in droplets:
            f.write(
                f"{d['name']} ansible_host={d['ip']} "
                f"ansible_python_interpreter=/usr/bin/python3\n"
            )

    print(f"\nInventory written to {INVENTORY_FILE}")


# Run Ansible Playbook

def run_ansible_playbook():
    try:
        # Derive the private-key path from the public key path (strip trailing .pub)
        private_key = PUBLIC_SSH_KEY_PATH
        if private_key.endswith('.pub'):
            private_key = private_key[:-4]

        # Command to run the ansible-playbook. Add -u and --private-key to avoid
        # interactive prompts.
        command = [
            "ansible-playbook",
            "deploy.yml",
            "-i",
            INVENTORY_FILE,
            "-u",
            "root",
            "--private-key",
            private_key,
        ]
        # Disable host key checking to avoid interactive SSH prompts
        env = os.environ.copy()
        env["ANSIBLE_HOST_KEY_CHECKING"] = config.get("ANSIBLE_HOST_KEY_CHECKING", "False")

        print("Running Ansible playbook with real-time output:")
        print("=" * 50)

        # Use Popen for real-time output streaming
        process = subprocess.Popen(
            command,
            env=env,
            stdout=subprocess.PIPE,
            stderr=subprocess.STDOUT,  # Merge stderr into stdout
            universal_newlines=True,
            bufsize=1  # Line buffered
        )

        # Stream output line by line in real-time
        for line in process.stdout:
            print(line, end='')  # Don't add extra newlines
            sys.stdout.flush()  # Force immediate display

        # Wait for process to complete and get return code
        return_code = process.wait()

        print("=" * 50)
        if return_code == 0:
            print("Ansible playbook executed successfully.")
        else:
            print(f"Ansible playbook failed with return code: {return_code}")
            sys.exit(return_code)

    except Exception as e:
        print(f"Error running Ansible playbook: {e}")
        sys.exit(1)

# MAIN SCRIPT
if __name__ == "__main__":
    ssh_key_id = upload_ssh_key("my_key", PUBLIC_SSH_KEY_PATH)

    droplets = []

    for i in range(1, DROPLET_COUNT + 1):
        droplet_name = f"{DROPLET_PREFIX}-{i}"
        droplet_id = create_droplet(
            name=droplet_name,
            region=REGION,
            size=SIZE,
            image=IMAGE,
            ssh_key_id=ssh_key_id
        )
        ip = wait_for_ip(droplet_id)

        print(f"Droplet {droplet_name} is ready! IP: {ip}\n")
        droplets.append({"name": droplet_name, "ip": ip})

    write_inventory(droplets)

    print("\nAll droplets created successfully!")
    print("Waiting for droplets to initialize before running Ansible...")
    time.sleep(60)  # Brief pause before running Ansible
    run_ansible_playbook()
