#!/bin/bash
# go.sh MODEL PARTS id id ... : starts the helpers for these talks
M=$1; K=$2; shift 2; python3 - $M $K "$@" <<'P'
import json,sys
m,k,l=sys.argv[1],int(sys.argv[2]),sys.argv[3:];json.dump({'m':m,'k':k,'l':l},open('job.json','w'))
P
git add -A; git commit -qm "{\"n\":$(python3 -c "import json;print(json.dumps(list(range($K))))")}"; git push -qf origin times 2>&1 | grep -v "remote:\|acknowl\|negoti"; git rev-parse HEAD
