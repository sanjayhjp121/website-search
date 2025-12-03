#!/bin/bash
set -e

# Upgrade pip and build tools
pip install --upgrade pip setuptools wheel

# Install requirements preferring binary wheels
pip install --prefer-binary -r requirements.txt

