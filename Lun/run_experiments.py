"""Run from the repository root: python Lun/run_experiments.py --out Lun/runs/reproduce.

The default CSV path is resolved relative to this file, not the shell directory.
"""
import os
for variable in ['OMP_NUM_THREADS','OPENBLAS_NUM_THREADS','MKL_NUM_THREADS']:
    os.environ[variable] = '1'
from pathlib import Path
import argparse
import hashlib
import json
import platform
import time
import joblib
import numpy as np
import pandas as pd
import sklearn
from models import WINDOWS,prepare,pipeline,prior,fit_sigmoid,calibrate,FrozenForecast
from policies import catalog,replay,loss,select_specs

START,CUT,BATCH = 20000,32000,250
DELAYS = [0,250,500,1000]
EXPECTED_SHA = '74adfc578bf77a7ff4bb1ba4a9f8709d9e3c6907342959c2c8416847e0afb4d8'


def dump(path,value):
    path.write_text(json.dumps(value,ensure_ascii=False,indent=2,allow_nan=False),encoding='utf-8')


def sha(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def forecast_members(raw,out):
    """A label delay affects recent priors AND every sigmoid's fitting interval."""
    x,y = prepare(raw),raw.y.eq('yes').astype(int).to_numpy()
    arrays = {d:np.full((len(y)-START,4),np.nan) for d in DELAYS}
    scores = np.empty(len(y)-START)
    recipes,boundaries = [],[]
    final_model,final_recipes,final_rate = None,None,None
    for origin in range(START,len(y),2000):
        end,fit_end = min(origin+2000,len(y)),origin-3000
        model = pipeline().fit(x.iloc[:fit_end],y[:fit_end])
        cached = model.predict_proba(x.iloc[fit_end:end])[:,1]
        scores[origin-START:end-START] = cached[origin-fit_end:]
        boundaries.append(dict(train_start=0,train_end=fit_end,test_start=origin,test_end=end))
        for update in range(origin,end,BATCH):
            stop = min(update+BATCH,end)
            for delay in DELAYS:
                known = update-delay
                assert fit_end <= known-max(WINDOWS) and known <= update
                rate = prior(y[known-1000:known])
                arrays[delay][update-START:stop-START,0] = rate
                fitted = []
                for j,n in enumerate(WINDOWS,1):
                    recipe = fit_sigmoid(cached[known-n-fit_end:known-fit_end],y[known-n:known])
                    fitted.append(recipe)
                    arrays[delay][update-START:stop-START,j] = calibrate(cached[update-fit_end:stop-fit_end],recipe)
                    recipes.append(dict(delay=delay,window=n,update=update,until=stop,
                        train_end=fit_end,cal_start=known-n,cal_end=known,**recipe))
                if stop == len(y) and delay == 0:
                    final_model,final_recipes,final_rate = model,fitted,rate
        print(f'Base model {len(boundaries)}/11; future block {origin}:{end}',flush=True)
    for delay,members in arrays.items():
        assert np.isfinite(members).all()
        np.savez_compressed(out/f'forecasts_delay{delay}.npz',members=members,y=y[START:],raw=scores,
                            row_position=np.arange(START,len(y)))
    dump(out/'calibration_recipes.json',recipes)
    pd.DataFrame(boundaries).to_csv(out/'base_boundaries.csv',index=False,encoding='utf-8-sig')
    return arrays,scores,y[START:],(final_model,final_recipes,final_rate)


def evaluate(y,p,weights,name,delay=0):
    records = []
    for batch,left in enumerate(range(0,len(y),BATCH)):
        right = min(left+BATCH,len(y))
        target,prob = y[left:right],p[left:right]
        mean,actual = prob.mean(),target.mean()
        records.append(dict(name=name,delay=delay,batch=batch+1,start=START+left,end=START+right,
            macro=left//2000+1,n=len(target),yes=int(target.sum()),
            log_loss=float(loss(target,prob).mean()),Brier=float(np.mean((prob-target)**2)),
            rate_MAE=float(abs(mean-actual)),baseline_weight=float(weights[batch,0]),
            hard_fallback=float(weights[batch,0] >= 1-1e-12)))
    return pd.DataFrame(records)


def summary(frame,reference='baseline',granularity=2000,origin=START):
    baseline = frame[frame.name.eq(reference)].set_index('batch')
    rows = []
    for name,g in frame.groupby('name',sort=False):
        g = g.sort_values('batch')
        ref = baseline.loc[g.batch]
        bucket = ((g.start-origin)//granularity).to_numpy()
        grouped,ref_grouped = [],[]
        for b in np.unique(bucket):
            mask = bucket == b
            grouped.append(np.average(g.log_loss.to_numpy()[mask],weights=g.n.to_numpy()[mask]))
            ref_grouped.append(np.average(ref.log_loss.to_numpy()[mask],weights=g.n.to_numpy()[mask]))
        delta = np.array(grouped)-np.array(ref_grouped)
        row = dict(name=name,n=int(g.n.sum()),blocks=len(grouped),
            wins=int((delta < -1e-12).sum()),ties=int((abs(delta) <= 1e-12).sum()),
            worst_LL=float(max(grouped)),worst_excess_LL=float(delta.max()),
            delta_LL=float(np.average(g.log_loss.to_numpy()-ref.log_loss.to_numpy(),weights=g.n)),
            positive_regret=float(np.average(np.maximum(0,g.log_loss.to_numpy()-ref.log_loss.to_numpy()),weights=g.n)))
        for measure in ['log_loss','Brier','rate_MAE','baseline_weight','hard_fallback']:
            row[measure] = float(np.average(g[measure],weights=g.n))
        row['stable_screen'] = bool(row['delta_LL'] < -1e-12
            and row['Brier'] < np.average(ref.Brier,weights=ref.n)-1e-12
            and row['rate_MAE'] <= np.average(ref.rate_MAE,weights=ref.n)+1e-12
            and row['wins'] >= np.ceil(.8*len(grouped)) and max(grouped) <= max(ref_grouped)+1e-12)
        rows.append(row)
    return pd.DataFrame(rows)


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument('--data',type=Path,default=Path(__file__).resolve().parent.parent/'bank-project_final'/'bank-additional'/'bank-additional-full.csv')
    parser.add_argument('--out',type=Path,required=True)
    args = parser.parse_args()
    if sha(args.data) != EXPECTED_SHA:
        raise ValueError('Unexpected data version. This experiment is frozen to the documented SHA-256.')
    out = args.out.resolve()
    out.mkdir(parents=True,exist_ok=True)
    if (out/'experiment_plan.json').exists():
        raise RuntimeError('Use a new output directory; previous experiments are not overwritten.')
    (out/'models').mkdir(exist_ok=True)
    policies = catalog()
    dump(out/'experiment_plan.json',dict(data_sha256=EXPECTED_SHA,source_rows=41188,start=START,
        development_end=CUT,batch_size=BATCH,base_retrain=2000,base_fit_end='origin-3000',
        delays=DELAYS,policies=policies,delivery_limit=3,
        rounds=[dict(round=1,question='Reproduce fixed sigmoid and hard routing from raw CSV.'),
                dict(round=2,question='Recency-weighted softmax mixture, including recent1000 prior.'),
                dict(round=3,question='Hysteresis fallback with one/two/three-batch patience.'),
                dict(round=4,question='Delayed labels250/500/1000 for calibration, prior and policy monitoring.'),
                dict(round=5,question='Development cuts30000/32000/34000 and evaluation blocks1000/2000.')],
        selection='Slot1 fixed1000 (predeclared reference); slot2 development-best hard/hysteresis router; slot3 development-best soft mixture. Only cut32000 determines primary delivery.',
        round5='Sensitivity only, overlapping test tails are not independent trials; cannot replace primary selection.',
        score_rule='LL/Brier lower, rate MAE no worse, >=80% block LL wins, worst block LL no worse; compare within same scenario.',
        limitations=['Repeatedly inspected retrospective dataset, not fresh holdout.','No exact dates or customer IDs; row cadence is not elapsed time.',
                     'Label delays are simulated row delays.','No causal intervention, monetary value or cost evaluation.',
                     'Delivery files are final backtest snapshots, not an online production service.'],
        versions=dict(python=platform.python_version(),numpy=np.__version__,pandas=pd.__version__,sklearn=sklearn.__version__),
        source_sha256={p.name:sha(p) for p in Path(__file__).resolve().parent.glob('*.py')}))
    began = time.time()
    raw = pd.read_csv(args.data,sep=';')
    arrays,raw_scores,y,last = forecast_members(raw,out)
    frames,all_predictions,all_weights,decisions = [],{},{},[]
    for policy in policies:
        p,w,d = replay(y,arrays[0],policy)
        all_predictions[policy['name']],all_weights[policy['name']] = p,w
        decisions.extend([dict(delay=0,**r) for r in d])
        frames.append(evaluate(y,p,w,policy['name']))
    metrics = pd.concat(frames,ignore_index=True)
    selected = select_specs(metrics,CUT)
    dump(out/'selected_models.json',dict(development_end=CUT,models=selected,
        selection_uses_evaluation=False,number_of_models=len(selected)))
    catalog_frame = pd.DataFrame(policies)
    catalog_frame.to_csv(out/'policy_catalog.csv',index=False,encoding='utf-8-sig')
    round_rows = []
    for phase,sub in [('development',metrics[metrics.start < CUT]),('evaluation',metrics[metrics.start >= CUT]),('all',metrics)]:
        sm = summary(sub)
        sm['phase'] = phase
        round_rows.append(sm)
    scores = pd.concat(round_rows,ignore_index=True).merge(catalog_frame[['name','kind','round']],on='name',validate='many_to_one')
    scores.to_csv(out/'rounds_1_2_3_summary.csv',index=False,encoding='utf-8-sig')
    delay_frames = [metrics[metrics.name.isin(['baseline',*[s['name'] for s in selected]])]]
    for delay in DELAYS[1:]:
        for policy in [policies[0],*selected]:
            p,w,d = replay(y,arrays[delay],policy,delay=delay)
            delay_frames.append(evaluate(y,p,w,policy['name'],delay))
            decisions.extend([dict(delay=delay,**r) for r in d])
    delayed = pd.concat(delay_frames,ignore_index=True)
    delay_summary = []
    for delay in DELAYS:
        for phase,mask in [('evaluation',delayed.start >= CUT),('all',delayed.start >= START)]:
            sm = summary(delayed[delayed.delay.eq(delay) & mask])
            sm['delay'],sm['phase'] = delay,phase
            delay_summary.append(sm)
    pd.concat(delay_summary,ignore_index=True).to_csv(out/'round4_label_delay.csv',index=False,encoding='utf-8-sig')
    sensitivities = []
    for cut in [30000,32000,34000]:
        candidates = select_specs(metrics,cut)
        for block in [1000,2000]:
            sub = metrics[metrics.start.ge(cut) & metrics.name.isin(['baseline',*[s['name'] for s in candidates]])]
            sm = summary(sub,granularity=block,origin=cut)
            sm['cut'],sm['granularity'] = cut,block
            sm['role'] = sm.name.map({s['name']:role for s,role in zip(candidates,['fixed','router','mixture'])}).fillna('baseline')
            sensitivities.append(sm)
    pd.concat(sensitivities,ignore_index=True).to_csv(out/'round5_temporal_sensitivity.csv',index=False,encoding='utf-8-sig')
    rank_records = []
    for left in range(0,len(y),BATCH):
        right = min(left+BATCH,len(y))
        target,score = y[left:right],raw_scores[left:right]
        k = int(np.ceil(.1*len(target)))
        rank_records.append(dict(start=START+left,macro=left//2000+1,n=len(target),top_n=k,
            top_yes=int(target[np.argsort(-score,kind='stable')[:k]].sum()),random_expected_yes=float(k*target.mean())))
    pd.DataFrame(rank_records).to_csv(out/'ranking_batches.csv',index=False,encoding='utf-8-sig')
    metrics.to_csv(out/'batch_metrics.csv',index=False,encoding='utf-8-sig')
    delayed.to_csv(out/'delayed_batch_metrics.csv',index=False,encoding='utf-8-sig')
    dump(out/'decisions.json',decisions)
    np.savez_compressed(out/'predictions.npz',y=y,row_position=np.arange(START,len(raw)),
        **{'p__'+k:v for k,v in all_predictions.items()},**{'w__'+k:v for k,v in all_weights.items()})
    estimator,recipes,rate = last
    for slot,policy in enumerate(selected,1):
        snapshot = FrozenForecast(name=policy['name'],policy=policy,estimator=estimator,recipes=recipes,
            rate=rate,weights=all_weights[policy['name']][-1],labels_known_until=41000,train_end=37000)
        joblib.dump(snapshot,out/'models'/f'model{slot}.joblib',compress=3)
    dump(out/'run_complete.json',dict(rounds=5,policies=len(policies),base_fits=11,
        calibration_fits=len(DELAYS)*85*3,exported_models=3,elapsed_seconds=time.time()-began))
    from report import make_report
    make_report(out)
    print('COMPLETE '+str(out),flush=True)


if __name__ == '__main__':
    main()
