#!/bin/bash 

# @Description: Installation script for monitoring tool
# @Author: Oste Jannick.


## Environment variables
SERVICE_NAME=notifier

## Environment Configuration
ROOT_DIR="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"

EXEC_DIR="/opt/${SERVICE_NAME}"
EXEC_FILE="${EXEC_DIR}/app/app.py"

ENV_DIR="/etc/${SERVICE_NAME}"
ENV_FILE="${ENV_DIR}/.env"

SERVICE_FILE="/etc/systemd/system/${SERVICE_NAME}.service"

read -r -p "Are you sure you want to install ${SERVICE_NAME}? [y/N] " CONFIRM

if [[ ! "${CONFIRM}" =~ ^[Yy]$ ]]; then
    echo "Installation cancelled."
    exit 0
fi

STEPS=6

# Create application root directory
echo "[1/${STEPS}] Creating application root directory" 
echo "Creating ${EXEC_DIR} directory"
sudo mkdir -p ${EXEC_DIR}
echo "Setting ownership of ${EXEC_DIR} to $(id -un):$(id -gn)"
sudo chown "$(id -un):$(id -gn)" ${EXEC_DIR}


# Transfer application files
echo "[2/${STEPS}] Transferring application files" 
sudo cp -r ./app ${EXEC_DIR}


# Create virtual environment and install dependencies
# echo "[3/${STEPS}] Creating application environment"
# echo "Creating virtual environment in ${EXEC_DIR}/.venv"
# python3 -m venv ${EXEC_DIR}/.venv


# Install dependencies
echo "[4/${STEPS}] Installing dependencies"
${EXEC_DIR}/.venv/bin/pip install -r ${ROOT_DIR}/requirements.txt


# Configuring environment
echo "[5/${STEPS}] Setting up systemd environment configuration"
if [[ ! -d "${ENV_DIR}" ]]; then
    echo "Creating ${ENV_DIR} directory"
    sudo mkdir -p "${ENV_DIR}"
else
    echo "${ENV_DIR} directory already exists."
fi

if [[ ! -f "${ENV_FILE}" ]]; then
    echo "Creating ${ENV_FILE} file"
    sudo install -m 600 \
        "${ROOT_DIR}/service/${SERVICE_NAME}.env.example" \
        "${ENV_FILE}"

    echo "IMPORTANT: Edit ${ENV_FILE} and configure your application settings."
    sudo chmod 600 "${ENV_FILE}"
else
    echo "Existing environment file preserved."
fi



# Setting up systemd service
echo "[6/${STEPS}] Installing and enabling systemd service"
sudo install -m 644 \
    "${ROOT_DIR}/service/${SERVICE_NAME}.service" \
    "${SERVICE_FILE}"

sudo systemctl daemon-reload
sudo systemctl enable --now "${SERVICE_NAME}"

echo "Installation completed."