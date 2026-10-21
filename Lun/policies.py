"""Policies select from [recent prior, cal500, cal1000, cal2000] using past forecasts."""
import numpy as np


def loss(y,p):
    p = np.clip(p,1e-6,1-1e-6)
    return -(y*np.log(p)+(1-y)*np.log1p(-p))


def catalog():
    rows = [{'name':'baseline','kind':'baseline','round':1}]
    rows += [{'name':f'fixed_{n}','kind':'fixed','window':n,'round':1} for n in [500,1000,2000]]
    rows += [{'name':kind+'_h1000','kind':kind,'history':1000,'round':1}
             for kind in ['choose','gate','one_se']]
    rows += [{'name':f'soft_hl{hl}_t{temperature:g}','kind':'soft','history':2000,
              'half_life':hl,'temperature':temperature,'round':2}
             for hl in [500,1000,2000] for temperature in [.01,.03,.1]]
    rows += [{'name':f'hysteresis_h{h}_p{p}','kind':'hysteresis','history':h,'patience':p,
              'enter_margin':.002,'exit_margin':.002,'round':3}
             for h in [1000,2000] for p in [1,2,3]]
    return rows


def replay(y,members,policy,delay=0,batch=250):
    """Delay limits BOTH calibration upstream and outcome availability for this layer."""
    if delay < 0 or delay % batch:
        raise ValueError('Delay must be a nonnegative multiple of batch size.')
    y,members = np.asarray(y),np.asarray(members)
    if members.shape != (len(y),4):
        raise ValueError('Expected four aligned member forecasts.')
    losses = loss(y[:,None],members)
    p = np.empty(len(y))
    weight_rows,decisions = [],[]
    active = False
    good_count = bad_count = 0
    preference = [2,3,1]  # Tie: calibration1000,2000,500.
    for left in range(0,len(y),batch):
        right = min(left+batch,len(y))
        known_end = max(0,left-delay)
        history = policy.get('history',0)
        start = max(0,known_end-history)
        w = np.array([1.,0.,0.,0.])
        reason,winner = 'warmup',0
        delta,stderr = None,None
        kind = policy['kind']
        if kind == 'baseline':
            reason = 'baseline'
        elif kind == 'fixed':
            winner = {500:1,1000:2,2000:3}[policy['window']]
            w = np.eye(4)[winner]
            reason = 'fixed'
        elif known_end >= history:
            historical = losses[start:known_end]
            means = historical.mean(axis=0)
            winner = min(preference,key=lambda i:(means[i],preference.index(i)))
            diff = historical[:,winner]-historical[:,0]
            delta = float(diff.mean())
            stderr = float(diff.reshape(-1,batch).mean(axis=1).std(ddof=1)/np.sqrt(history/batch))
            if kind == 'soft':
                ages = known_end-1-np.arange(start,known_end)
                recency = np.exp2(-ages/policy['half_life'])
                scores = np.average(historical,weights=recency,axis=0)
                logits = -(scores-scores.min())/policy['temperature']
                w = np.exp(logits)
                w /= w.sum()
                reason = 'soft_mixture'
            else:
                if kind == 'choose':
                    use = True
                elif kind == 'gate':
                    use = delta < -1e-12
                elif kind == 'one_se':
                    use = delta+stderr < -1e-12
                elif kind == 'hysteresis':
                    good_count = good_count+1 if delta < -policy['enter_margin'] else 0
                    bad_count = bad_count+1 if delta > policy['exit_margin'] else 0
                    if not active and good_count >= policy['patience']:
                        active = True
                        bad_count = 0
                    elif active and bad_count >= policy['patience']:
                        active = False
                        good_count = 0
                    use = active
                else:
                    raise ValueError(kind)
                if use:
                    w = np.eye(4)[winner]
                    reason = 'expert'
                else:
                    reason = 'fallback'
        p[left:right] = members[left:right]@w
        weight_rows.append(w.copy())
        decisions.append({'name':policy['name'],'offset':left,'until':right,'known_end':known_end,
            'history_start':start,'reason':reason,'mean_delta':delta,'block_se':stderr,
            'suggested_member':winner,'baseline_weight':float(w[0]),'weights':w.tolist()})
    return np.clip(p,1e-6,1-1e-6),np.array(weight_rows),decisions


def select_specs(metrics,cut=32000):
    """Only development rows select the two non-reference delivery slots."""
    dev = metrics[metrics.start < cut]
    scores = {}
    for name,g in dev.groupby('name'):
        scores[name] = np.average(g.log_loss,weights=g.n)
    policies = catalog()
    routers = [p for p in policies if p['kind'] in ['choose','gate','one_se','hysteresis']]
    mixtures = [p for p in policies if p['kind'] == 'soft']
    best_route = min(routers,key=lambda p:(scores[p['name']],p['name']))
    best_soft = min(mixtures,key=lambda p:(scores[p['name']],p['name']))
    fixed = next(p for p in policies if p['name'] == 'fixed_1000')
    return [fixed,best_route,best_soft]
