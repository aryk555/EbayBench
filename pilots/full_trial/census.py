"""Count exact matched-history eligibility on the same data frame without selecting on target actions."""
import argparse
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv, gzip, itertools, json, sys
from pathlib import Path
here = Path(__file__).resolve().parent
src = next(p for p in (here.parent/'pilot/src',here.parent/'src') if (p/'build.py').exists())
sys.path.insert(0,str(src))
from build import CUTOFF, extract_thread, rank

def census(list_path, thread_path, nlist, nthread):
    listings={}
    duplicates=set()
    with gzip.open(list_path,'rt') as f:
        for r in itertools.islice(csv.DictReader(f),nlist):
            item=r['anon_item_id']
            if item in listings:duplicates.add(item)
            listings[item]=dict(seller=r['anon_slr_id'],us=r['slr_us'],revised=r['bin_rev'],ask=r['start_price_usd'],category=r['meta_categ_id'],start=r['auct_start_dt'])
    per_item={}; eligible=0; joined=0
    with gzip.open(thread_path,'rt') as f:
        reader=csv.DictReader(f);chunk=itertools.islice(reader,nthread)
        for seller,block in itertools.groupby(chunk,key=lambda r:r['anon_slr_id']):
            groups=defaultdict(list)
            for r in block:
                item=r['anon_item_id']
                if item in listings and item not in duplicates:
                    groups[(item,r['anon_thread_id'])].append(r)
            partial=[]
            for (item,tid),rows in groups.items():
                obs=extract_thread(rows,listings[item])
                if isinstance(obs,dict):partial.append(obs)
            # The public threads prefix can end inside a seller block. Its candidate
            # rows are held back for a one-row boundary check.
            if 'pending' in locals():
                eligible += len(pending); joined+=last_joined
                for obs in pending:
                    if obs['completed']>=CUTOFF and obs['start']<CUTOFF:continue
                    item=obs['item']; priority=rank('listing-thread',obs['thread'])
                    if item not in per_item or priority<per_item[item][0]:per_item[item]=(priority,obs)
            pending=partial;last_joined=len(groups);last_seller=seller
        look=next(reader,None)
        if not look or look['anon_slr_id']!=last_seller:
            eligible+=len(pending);joined+=last_joined
            for obs in pending:
                if obs['completed']>=CUTOFF and obs['start']<CUTOFF:continue
                item=obs['item'];priority=rank('listing-thread',obs['thread'])
                if item not in per_item or priority<per_item[item][0]:per_item[item]=(priority,obs)
    earlier=defaultdict(lambda:defaultdict(list));targets=[]
    for _,r in per_item.values():
        if int(rank('dev-seller',r['seller']),16)%5==0:continue
        if r['completed']<CUTOFF:earlier[r['category']][r['seller']].append(r['ask'])
        else:targets.append((r['seller'],r['category'],r['ask'],rank('target',r['thread'],r['item'])))
    for sellers in earlier.values():
        for asks in sellers.values():asks.sort()
    caps=(0,3,5,10,20,50); counts={k:Counter() for k in caps};cache={}
    target_support=defaultdict(list)
    for seller,category,ask,priority in targets:
        counts[0][seller]+=1
        k=category,ask
        if k not in cache:
            possible={s:bisect_right(x,2*ask)-bisect_left(x,ask/2) for s,x in earlier[category].items()}
            cache[k]=(possible,{h:sum(v>=h for v in possible.values()) for h in caps[1:]})
        m, donor_counts=cache[k]
        highest=0
        for h in caps[1:]:
            if m.get(seller,0)>=h and donor_counts[h]>=2:
                counts[h][seller]+=1;highest=h
        if highest>=5:target_support[seller].append((priority,highest))
    frozen=[sorted(v)[:3] for v in target_support.values() if len(v)>=3]
    deep=sum(all(level>=20 for _,level in triple) for triple in frozen)
    return dict(fixed_three_targets_at_5=dict(primary_sellers=len(frozen),deep_all_three=deep,other_sellers=len(frozen)-deep),joined=joined,eligible_manual=eligible,prior_listings=sum(len(x) for d in earlier.values() for x in d.values()),
                target_listings=len(targets),listing_rows=nlist,offer_rows=nthread,
                eligibility={h:dict(sellers_at_least_one=len(c),eligible_offers=sum(c.values()),
                  sellers_at_least_three=sum(v>=3 for v in c.values()),offers_three_per_qualified_seller=3*sum(v>=3 for v in c.values())) for h,c in counts.items()})

if __name__=='__main__':
    ap=argparse.ArgumentParser();ap.add_argument('listings');ap.add_argument('threads');ap.add_argument('--nlist',type=int,default=800000);ap.add_argument('--nthread',type=int,default=4800000);ap.add_argument('--output',required=True)
    a=ap.parse_args();v=census(a.listings,a.threads,a.nlist,a.nthread)
    if (a.nlist,a.nthread)==(800000,4800000):assert (v['joined'],v['eligible_manual'],v['prior_listings'],v['target_listings'],v['eligibility'][20]['sellers_at_least_one'])==(120685,70208,23590,21010,80)
    Path(a.output).write_text(json.dumps(v,indent=2)+'\n');print(json.dumps(v))
