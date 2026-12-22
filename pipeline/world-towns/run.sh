# build every town whose data is ready and that is not built yet
cd "${WORK:?set WORK to the work folder}"
while :; do
 L=$(for f in tw/d/*_ok; do k=$(basename $f _ok); [ -f tw/b/$k ] || echo $k; done)
 [ -z "$L" ] && { pgrep -f "python3 ras.py" >/dev/null || break; sleep 5; continue; }
 echo $L | tr ' ' '\n' | xargs -P ${NP:-2} -I{} sh -c 'timeout 300 nice python3 tw/make.py {} > tw/b/{}.log 2>&1 && mv tw/b/{}.log tw/b/{} || { echo FAIL {}; mv tw/b/{}.log tw/b/{}; }'
done; echo BUILT
