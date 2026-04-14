#!/bin/bash
# ============================================================
# File: data_gen/install_tpcds.sh
# Purpose: Install and compile TPC-DS data generation tool (dsdgen)
# Environment: WSL Ubuntu (requires gcc, make, flex, bison)
# Usage: bash data_gen/install_tpcds.sh
#
# Description:
# TPC-DS is a standard benchmarking dataset widely used in big data systems.
# The generated dataset is in .dat format (pipe-delimited CSV-like files).
# A 10GB scale dataset contains ~280 million sales fact records,
# suitable for "billion-scale data" data engineering projects.
# ============================================================

# =========================
# Full installation script
# =========================

: '
set -e

echo "Installing build dependencies..."
sudo apt-get update -q
sudo apt-get install -y gcc make flex bison byacc git

echo "Cloning TPC-DS toolkit..."
cd /tmp
git clone https://github.com/gregrahn/tpcds-kit.git
cd tpcds-kit/tools

echo "Compiling dsdgen..."
make OS=LINUX

echo "Build completed successfully!"
echo "dsdgen path: $(pwd)/dsdgen"

echo "Running sanity test (1MB dataset generation)..."
./dsdgen -SCALE 1 -DIR /tmp/tpcds_test -TERMINATE N

echo "Generated files:"
ls -lh /tmp/tpcds_test/
'