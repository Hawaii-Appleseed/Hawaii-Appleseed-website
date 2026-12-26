#!/bin/zsh
# paint the opening view's planes, side by side:  TFC_WORK=… PY=…/bin/python ./run.sh WIDTH OUTDIR [planes]      stops with an error if any plane fails
export TFC_WORK NUMBA_CACHE_DIR=${TMPDIR:-/tmp}/tfc-numba OMP_NUM_THREADS=1 VECLIB_MAXIMUM_THREADS=1; H=${0:a:h}; mkdir -p $2; pids=()
for q in ${=3:-sky plain hill front}; do ${PY:-python3} -W ignore -I -B $H/paint.py $1 $2 $q & pids+=($!); done
bad=0; for p in $pids; do wait $p || bad=1; done; exit $bad
