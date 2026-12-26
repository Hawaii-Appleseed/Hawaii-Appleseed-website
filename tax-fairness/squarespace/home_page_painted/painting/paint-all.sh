#!/bin/zsh
# 3D references (unless -n), then the scenes named, or all of them, four at a time.   TFC_WORK=… PY=…/bin/python ./paint-all.sh [-n] [homes street homes-phone clinic walkup school grocery]
: ${TFC_WORK:?see README.md}; cd ${0:a:h}; export TFC_WORK NUMBA_CACHE_DIR=${TMPDIR:-/tmp}/tfc-numba OMP_NUM_THREADS=2 VECLIB_MAXIMUM_THREADS=2; draw=1
[[ $1 == -n ]] && { draw=0; shift; }; names=(${@:-homes street homes-phone clinic walkup school grocery}); names=(${=names})
(( draw )) && { [[ -n $TFC_TURN ]] && node turn.mjs $TFC_TURN; node render.mjs jobs.json $names || exit 1; }      # TFC_TURN=…/street-3d.html: the model to turn by hand, kept up to date
printf '%s\n' $names | xargs -P 4 -n 1 ${PY:-python3} -W ignore -I -B scenes.py
