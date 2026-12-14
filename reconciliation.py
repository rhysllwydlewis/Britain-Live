"""Reconcile overlapping provider snapshots without double-counting observations.

Adapters must supply stable, namespaced identities, validated timestamps and
comparable field semantics. Feeds from one publisher are cross-checks, not
independent witnesses. Absence in any snapshot is never an explicit closure.
"""
from collections import defaultdict
from datetime import datetime, timezone

def reconcile(snapshots, *, identity='id', timestamp='updated', comparable=('state','customers','planned')):
    groups=defaultdict(list)
    for label, rows in snapshots.items():
        seen=set()
        for row in rows:
            ident=row.get(identity)
            stamp=row.get(timestamp)
            if not ident or not stamp or ident in seen:
                raise ValueError('Missing/duplicate source observation identity')
            seen.add(ident)
            try:
                parsed=datetime.fromisoformat(stamp.replace('Z','+00:00'))
                if parsed.tzinfo is None:raise ValueError('Timestamp has no offset')
                stamp=parsed.astimezone(timezone.utc).isoformat()
            except (TypeError,AttributeError,ValueError,OverflowError) as exc:raise ValueError('Invalid observation timestamp') from exc
            groups[ident].append((label,{**row,timestamp:stamp}))
    merged=[];withheld=[]
    for ident, entries in sorted(groups.items()):
        def signature(row):return tuple(row.get(k) for k in comparable)
        evidence=[{'source':s,'updated':row[timestamp],**{k:row.get(k) for k in comparable}} for s,row in sorted(entries,key=lambda x:x[0])]
        newest=max(row[timestamp] for _,row in entries)
        top=[(label,row) for label,row in entries if row[timestamp]==newest]
        # Equal-time contradictory states cannot be ordered reliably.
        if len({signature(row) for _,row in top})>1:
            withheld.append({'id':ident,'sources':sorted(label for label,_ in entries),'reason':'same-time disagreement','observations':evidence})
            continue
        label,winner=sorted(top,key=lambda x:x[0])[0]
        agreed=sorted(s for s,row in entries if signature(row)==signature(winner))
        conflicts=sorted(s for s,row in entries if signature(row)!=signature(winner))
        # A location is an atomic pair. Never combine coordinates from different
        # observations, or resurrect an old restoration estimate.
        item=dict(winner)
        if item.get('lat') is None or item.get('lon') is None:
            item.pop('lat',None);item.pop('lon',None)
            for s,row in sorted(entries,key=lambda x:(x[1][timestamp],x[0]),reverse=True):
                if s in agreed and row.get('lat') is not None and row.get('lon') is not None:
                    item.update(lat=row['lat'],lon=row['lon']);break
        if not item.get('name'):
            item['name']=next((row['name'] for s,row in entries if s in agreed and row.get('name')),None)
        item.update(sourceEvidence={'sources':sorted(s for s,_ in entries),'agreeingSources':agreed,'conflictingSources':conflicts,'selectedSource':label,'observations':evidence,'status':'conflicting' if conflicts else 'matched' if len(agreed)>1 else 'single_source'})
        merged.append(item)
    return merged,withheld
