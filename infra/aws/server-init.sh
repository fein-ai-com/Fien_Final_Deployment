#!/bin/bash
# EC2 user data for the fien.si app servers (Ubuntu 24.04).
# Installs Docker + Compose and the AWS CLI. Deploys are run later by
# infra/aws/deploy.sh through AWS Systems Manager, so no SSH is needed.
set -euxo pipefail
export DEBIAN_FRONTEND=noninteractive

apt-get update -y
apt-get install -y ca-certificates curl gnupg jq unattended-upgrades

# Docker Engine + Compose plugin from Docker's own repository.
install -m 0755 -d /etc/apt/keyrings
curl -fsSL https://download.docker.com/linux/ubuntu/gpg -o /etc/apt/keyrings/docker.asc
chmod a+r /etc/apt/keyrings/docker.asc
echo "deb [arch=$(dpkg --print-architecture) signed-by=/etc/apt/keyrings/docker.asc] https://download.docker.com/linux/ubuntu $(. /etc/os-release && echo "$VERSION_CODENAME") stable" \
  > /etc/apt/sources.list.d/docker.list
apt-get update -y
apt-get install -y docker-ce docker-ce-cli containerd.io docker-buildx-plugin docker-compose-plugin
systemctl enable --now docker

# AWS CLI v2 (ECR login, Secrets Manager).
snap install aws-cli --classic

# Security patches install automatically.
dpkg-reconfigure -f noninteractive unattended-upgrades

# Clean up old images weekly so the disk never fills.
cat > /etc/cron.weekly/docker-prune <<'EOF'
#!/bin/sh
docker image prune -af --filter "until=168h" >/dev/null 2>&1 || true
EOF
chmod +x /etc/cron.weekly/docker-prune

mkdir -p /opt/fien
touch /opt/fien/.server-ready
