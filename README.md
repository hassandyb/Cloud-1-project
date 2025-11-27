# Cloud-1

This project automates the deployment of a WordPress infrastructure (Inception project) on DigitalOcean using Python and Ansible. It provisions cloud servers, configures Docker containers, and sets up Nginx, WordPress, and MariaDB.

## Prerequisites

- Python 3.x installed on your local machine
- A DigitalOcean account with API access
- SSH key pair generated on your system
- A domain name (optional, for SSL setup)

## Project Structure

```
.
├── deploy.py              # Main deployment script
├── deploy.yml             # Ansible playbook
├── .env                   # ⚠️ Configuration for cloud provider (CREATE THIS)
├── requirement.txt        # Python dependencies
├── ansible.cfg           # Ansible configuration
├── inventory.ini         # Auto-generated server inventory
├── group_vars/
│   └── all.yml           # ⚠️ Ansible variables (CREATE THIS)
├── inception/
│   └── srcs/
│       ├── .env          # ⚠️ Docker environment variables (CREATE THIS)
│       ├── docker-compose.yml
│       └── requirements/ # Docker container configurations
└── roles/                # Ansible roles for deployment
```

## Setup Instructions

### 1. Configure Environment Variables

You need to create and configure **THREE** configuration files with your own data:

---

#### **File 1:** .env (Root Directory)

📁 **Location:** Create this file in the **project root directory** (same level as deploy.py)

**Path:** `/path/to/your/project/.env`

```env
PUBLIC_SSH_KEY_PATH="/path/to/your/.ssh/id_rsa.pub"
DO_API_TOKEN="your_digitalocean_api_token_here"
REGION="fra1"
SIZE="s-1vcpu-1gb"
IMAGE="ubuntu-24-04-x64"
DROPLET_COUNT=1
DROPLET_PREFIX="node"
INVENTORY_FILE="inventory.ini"
ANSIBLE_HOST_KEY_CHECKING="False"
```

**Instructions:**
- Replace `PUBLIC_SSH_KEY_PATH` with the **absolute path** to your public SSH key
  - Example: `/home/yourusername/.ssh/id_rsa.pub`
  - If you don't have one, generate it: `ssh-keygen -t rsa -b 4096`
- Replace `DO_API_TOKEN` with your DigitalOcean API token
  - Get one here: https://cloud.digitalocean.com/account/api/tokens
  - Click "Generate New Token" and save it securely
- Adjust `REGION`, `SIZE`, and `IMAGE` based on your preferences
  - Available regions: `nyc1`, `nyc3`, `ams3`, `sfo3`, `sgp1`, `lon1`, `fra1`, `tor1`, `blr1`
  - Available sizes: `s-1vcpu-1gb`, `s-2vcpu-2gb`, `s-2vcpu-4gb`, etc.

---

#### **File 2:** all.yml

📁 **Location:** Create this file in the **group_vars/** directory

**Path:** `/path/to/your/project/group_vars/all.yml`

```yaml
---
intra_login: your_username
domain_name: "your-domain.com"  
your_email: "your-email@example.com"
```

**Instructions:**
- Replace `your_username` with your desired system username (will be created on the server)
- Replace `your-domain.com` with your actual domain name
  - If you don't have a domain, you can use the server IP address later
- Replace `your-email@example.com` with your email address

---

#### **File 3:** .env

📁 **Location:** Create this file in the **inception/srcs/** directory

**Path:** `/path/to/your/project/inception/srcs/.env`

```env
DOMAIN_NAME=your-domain.com
MARIADB_DATABASE=your_database_name
DB_HOST=mariadb:3306

# WordPress Admin Credentials
WP_ADMIN_LOGIN=your_wp_admin_username
WP_ADMIN_PASSWORD=your_secure_password_here
WP_ADMIN_EMAIL=admin@your-domain.com

# WordPress Site Configuration
WP_URL=https://your-domain.com
WP_TITLE=Your_Site_Title

# WordPress Additional User
WP_USER_LOGIN=your_wp_user
WP_USER_EMAIL=user@your-domain.com
WP_USER_PASSWORD=another_secure_password
WP_USER_ROLE=author

# MariaDB Configuration
MARIADB_USER=your_db_username
MARIADB_PASSWORD=your_db_password
MARIADB_ROOT_PASSWORD=your_root_password
```

**Instructions:**
- Replace `your-domain.com` with your domain (must match File 2)
- Replace `your_database_name` with a database name (e.g., `wordpress_db`)
- Set strong passwords for:
  - `WP_ADMIN_PASSWORD` - WordPress admin password
  - `WP_USER_PASSWORD` - Additional WordPress user password
  - `MARIADB_PASSWORD` - Database user password
  - `MARIADB_ROOT_PASSWORD` - Database root password
- Replace email addresses with your own
- Replace usernames with your preferred values

---

### 2. Set Up Python Virtual Environment

Navigate to the project directory and run:

```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirement.txt
```

**Note:** On Windows, activate the virtual environment with:
```bash
venv\Scripts\activate
```

### 3. Run the Deployment Script

Once your environment is configured, execute the deployment:

```bash
python deploy.py
```

**What happens during deployment:**

1. ✅ Uploads your SSH key to DigitalOcean
2. ✅ Creates the specified number of droplets (servers)
3. ✅ Waits for droplets to receive IP addresses
4. ✅ Generates the inventory.ini file with server details
5. ✅ Waits 60 seconds for servers to initialize
6. ✅ Runs the Ansible playbook to configure everything
7. ✅ Installs Docker and Docker Compose on servers
8. ✅ Configures UFW firewall (ports 22, 80, 443)
9. ✅ Creates your non-root user with sudo privileges
10. ✅ Copies and deploys the Inception project
11. ✅ Builds and starts MariaDB, WordPress, and Nginx containers
12. ✅ Sets up SSL certificates

**Expected deployment time:** 5-10 minutes

---

## Accessing Your Deployment

After successful deployment:

1. **Find your server IP** in the inventory.ini file (auto-generated)

2. **SSH into your server:**
   ```bash
   ssh root@YOUR_SERVER_IP
   ```

3. **Access WordPress:**
   - If you configured a domain: `https://your-domain.com`
   - If using IP only: `https://YOUR_SERVER_IP`
   - Login with the credentials from .env

---


## Quick Start Summary

```bash
# 1. Clone/download the project
cd /path/to/project

# 2. Create configuration files (see Section 1)
touch .env
touch group_vars/all.yml
touch inception/srcs/.env

# 3. Edit files with your credentials (use nano, vim, or any editor)
nano .env
nano group_vars/all.yml
nano inception/srcs/.env

# 4. Set up virtual environment
python3 -m venv venv
source venv/bin/activate
pip install -r requirement.txt

# 5. Deploy!
python deploy.py

# 6. Access your site
# Check inventory.ini for your server IP
# Visit: https://YOUR_SERVER_IP or https://your-domain.com
```

---

## License

This project is provided as-is for educational and deployment purposes.

