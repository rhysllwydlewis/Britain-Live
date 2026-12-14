"""Reconcile overlapping provider snapshots without double-counting observations.

Adapters must supply stable, namespaced identities, validated timestamps and
comparable field semantics. Feeds from one publisher are cross-checks, not
independent witnesses. Absence in any snapshot is never an explicit closure.
"""
from collections import defaultdict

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
            groups[ident].append((label,row))
    merged=[];withheld=[]
    for ident, entries in sorted(groups.items()):
        def signature(row):return tuple(row.get(k) for k in comparable)
        newest=max(row[timestamp] for _,row in entries)
        top=[(label,row) for label,row in entries if row[timestamp]==newest]
        # Equal-time contradictory states cannot be ordered reliably.
        if len({signature(row) for _,row in top})>1:
            withheld.append({'id':ident,'sources':sorted(label for label,_ in entries),'reason':'same-time disagreement'})
            continue
        label,winner=sorted(top,key=lambda x:x[0])[0]
        agreed=sorted(s for s,row in entries if signature(row)==signature(winner))
        conflicts=sorted(s for s,row in entries if signature(row)!=signature(winner))
        # Only fill harmless missing descriptive fields, never status or counts.
        item=dict(winner)
        for key in ('name','lat','lon','etr'):
            if item.get(key) is None:
                for s,row in sorted(entries,key=lambda x:(x[1][timestamp],x[0]),reverse=True):
                    if s in agreed and row.get(key) is not None:
                        item[key]=row[key];break
        item.update(sourceEvidence={'sources':sorted(s for s,_ in entries),'agreeingSources':agreed,'conflictingSources':conflicts,'selectedSource':label,'observations':[{'source':s,'updated':row[timestamp],**{k:row.get(k) for k in comparable}} for s,row in sorted(entries,key=lambda x:x[0])],'status':'conflicting' if conflicts else 'matched' if len(agreed)>1 else 'single_source'})
        merged.append(item)
    return merged,withheld
