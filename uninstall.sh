#!/bin/bash 

# @Description: Uninstallation script for monitoring tool
# @Author: Oste Jannick.

### Environment variables
SERVICE_NAME=notifier

### Environment Configuration
EXEC_DIR="/opt/${SERVICE_NAME}"
ENV_DIR="/etc/${SERVICE_NAME}"
ENV_FILE="${ENV_DIR}/.env"

read -r -p "Are you sure you want to uninstall ${SERVICE_NAME}? [y/N] " CONFIRM

if [[ ! "${CONFIRM}" =~ ^[Yy]$ ]]; then
    echo "Uninstallation cancelled."
    exit 0
fi


STEPS=6

echo "[1/${STEPS}] Stopping service"
sudo systemctl stop ${SERVICE_NAME}.service

echo "[2/${STEPS}] Disabling the service"
sudo systemctl disable ${SERVICE_NAME}.service

echo "[3/${STEPS}] Removing service file"
sudo rm -f /etc/systemd/system/${SERVICE_NAME}.service

echo "[4/${STEPS}] Removing application files"
sudo rm -rf ${EXEC_DIR}

echo "[5/${STEPS}] Reloading systemd daemon"
sudo systemctl daemon-reload

echo "[6/${STEPS}] Removing environment configuration"
read -r -p "Are you sure you want to remove the environment configuration? This will delete the ${SERVICE_NAME} configuration files. [y/N] " CONFIRM_ENV
if [[ ! "${CONFIRM_ENV}" =~ ^[Yy]$ ]]; then
    echo "Environment configuration persisted."
else
    sudo rm -rf ${ENV_DIR}
fi

echo "Uninstallation completed."
