"""One offline CI pass over independently ready seller cohorts and model output budgets."""
import argparse
import sys

import grade_budget
import grade_hosted


def main():
    cli=argparse.ArgumentParser(description=__doc__)
    cli.add_argument('--check',action='store_true',help='Only count required receipts. No answer keys or reports are opened.')
    cli.add_argument('--require-complete',action='store_true',help='Exit 3 when any listed readout is incomplete.')
    args=cli.parse_args()
    jobs=[]
    for frame in ('deadline','expanded'):
        for provider in ('deepseek','qwen'):
            jobs.append((f'{frame}/{provider}',grade_hosted.grade,(frame,),{'provider':provider}))
    for frame in grade_hosted.STAGES:
        jobs.append((frame,grade_hosted.grade,(frame,),{}))
        jobs.append((frame+'/extended',grade_hosted.grade,(frame,),{'extended':True}))
        for provider in grade_hosted.hosted.EXTRA_MODELS:
            jobs.append((f'{frame}/{provider}',grade_hosted.grade,(frame,),
                         {'extended':True,'provider':provider}))
    for provider in ('deepseek','qwen',*grade_hosted.hosted.EXTRA_MODELS):
        jobs.append((f'budget/{provider}',grade_budget.grade,(provider,),{}))
    for frame in ('stage20','deadline','expanded'):
        jobs.append((frame+'/corrected',grade_hosted.grade,(frame,),{'repair':True}))
        for provider in ('deepseek','qwen',*grade_hosted.hosted.EXTRA_MODELS):
            jobs.append((f'{frame}/corrected/{provider}',grade_hosted.grade,(frame,),
                         {'repair':True,'provider':provider}))
        jobs.append((frame+'/direct',grade_hosted.grade,(frame,),{'direct':True}))
        if frame!='expanded':
            jobs.append((frame+'/direct/only-modal',grade_hosted.grade,(frame,),{'direct':True,'modal_only':True}))
        for provider in ('deepseek','qwen','kimi'):
            jobs.append((f'{frame}/direct/{provider}',grade_hosted.grade,(frame,),
                         {'direct':True,'provider':provider}))
    pending=failed=False
    for name,fn,pos,kw in jobs:
        try:
            pending|=not fn(*pos,check=args.check,**kw)
        except Exception as e:
            print(f'Readout {name} failed: {type(e).__name__}: {e}',file=sys.stderr,flush=True)
            failed=True
    if failed:
        raise SystemExit(1)
    if pending and args.require_complete:
        raise SystemExit(3)


if __name__=='__main__':
    main()
