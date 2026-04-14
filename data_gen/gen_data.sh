# ============================================================
# File: data_gen/gen_data.sh
# Description: Generate TPC-DS benchmark dataset using dsdgen
# Parameters: $1 = scale in GB (default: 10)
# Usage: bash data_gen/gen_data.sh 10
# Estimated time: ~10–20 minutes for 10GB dataset
# ============================================================

SCALE=${1:-10}          # Default scale: 10GB
OUTPUT_DIR=/tmp/tpcds_data/${SCALE}GB
DSDGEN_PATH=/tmp/tpcds-kit/tools

# ============================================================
# Full execution script (uncomment to run)
# ============================================================
: '
set -e

SCALE=${1:-10}
OUTPUT_DIR=/tmp/tpcds_data/${SCALE}GB
DSDGEN_PATH=/tmp/tpcds-kit/tools

echo "Starting TPC-DS data generation (${SCALE}GB)..."

mkdir -p $OUTPUT_DIR

$DSDGEN_PATH/dsdgen \
    -SCALE $SCALE \
    -DIR $OUTPUT_DIR \
    -TERMINATE N \
    -FORCE Y

echo "Data generation completed successfully."
echo "Output file list:"
ls -lh $OUTPUT_DIR/

echo "Dataset size summary:"
du -sh $OUTPUT_DIR/

echo "Key fact table row counts:"
echo "store_sales (fact table): $(wc -l < $OUTPUT_DIR/store_sales.dat) rows"
echo "web_sales (fact table):   $(wc -l < $OUTPUT_DIR/web_sales.dat) rows"
echo "customer (dimension):     $(wc -l < $OUTPUT_DIR/customer.dat) rows"
'