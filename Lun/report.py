"""Compact five-round research report and commit-sized machine-readable results."""
from pathlib import Path
import json
import base64
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
from matplotlib import font_manager


def markdown_table(frame):
    frame = frame.copy()
    for col in frame:
        if pd.api.types.is_float_dtype(frame[col]):
            frame[col] = frame[col].map(lambda x:'n.a.' if pd.isna(x) else f'{x:.4f}')
    return '| '+' | '.join(frame.columns)+' |\n| '+' | '.join(['---']*len(frame.columns))+' |\n'+'\n'.join('| '+' | '.join(map(str,row))+' |' for row in frame.itertuples(index=False,name=None))


def make_report(out):
    out = Path(out)
    s = pd.read_csv(out/'rounds_1_2_3_summary.csv',float_precision='round_trip')
    d = pd.read_csv(out/'round4_label_delay.csv',float_precision='round_trip')
    t = pd.read_csv(out/'round5_temporal_sensitivity.csv',float_precision='round_trip')
    b = pd.read_csv(out/'batch_metrics.csv',float_precision='round_trip')
    r = pd.read_csv(out/'ranking_batches.csv')
    chosen = json.loads((out/'selected_models.json').read_text(encoding='utf-8'))['models']
    names = ['baseline',*[p['name'] for p in chosen]]
    evaluation = s[s.phase.eq('evaluation') & s.name.isin(names)].copy()
    evaluation['slot'] = evaluation.name.map({p['name']:i+1 for i,p in enumerate(chosen)}).fillna(0).astype(int)
    evaluation = evaluation.sort_values('slot')
    eval_rank = r[r.start >= 32000]
    lift = eval_rank.top_yes.sum()/eval_rank.random_expected_yes.sum()
    g = eval_rank.groupby('macro')[['top_yes','random_expected_yes']].sum()
    worst_lift = (g.top_yes/g.random_expected_yes).min()
    plan = json.loads((out/'experiment_plan.json').read_text(encoding='utf-8'))
    for font in ['Microsoft JhengHei','Noto Sans CJK TC','SimHei']:
        if any(f.name == font for f in font_manager.fontManager.ttflist):
            plt.rcParams['font.family'] = font
            break
    plt.rcParams.update({'axes.unicode_minus':False,'font.size':10})
    colors = ['#333333','#507297','#2d8575','#b47c42']
    fig,axes = plt.subplots(1,2,figsize=(13,5))
    base = b[b.name.eq('baseline')].sort_values('batch')
    for color,name in zip(colors,names):
        group = b[b.name.eq(name)].sort_values('batch')
        axes[0].plot(group.start,np.cumsum((group.log_loss.to_numpy()-base.log_loss.to_numpy())*group.n),label=name,color=color)
        delayed = d[d.name.eq(name) & d.phase.eq('evaluation')].sort_values('delay')
        axes[1].plot(delayed.delay,delayed.delta_LL,'o-',label=name,color=color)
    axes[0].axvline(32000,ls='--',color='grey')
    axes[0].set(xlabel='原始列位置（非日期）',ylabel='累積超額對數損失',title='三個成果版本：低於零代表勝過基準')
    axes[0].legend(fontsize=8)
    axes[1].axhline(0,color='grey',lw=1)
    axes[1].set(xlabel='標籤回報延遲（筆數）',ylabel='後段 ΔLog loss',xticks=[0,250,500,1000],title='延遲同時作用於基準、校準與選擇層')
    axes[1].legend(fontsize=8)
    fig.tight_layout()
    fig.savefig(out/'five_rounds.png',dpi=145)
    plt.close(fig)
    cols = ['slot','name','log_loss','Brier','rate_MAE','wins','blocks','worst_excess_LL','hard_fallback','stable_screen']
    eval_table = evaluation[cols]
    heldout = s[s.phase.eq('evaluation')].set_index('name')
    dev = s[s.phase.eq('development')].set_index('name')
    round_table = []
    for number,kinds in [(1,['choose','gate','one_se']),(2,['soft']),(3,['hysteresis'])]:
        candidates = s[s.phase.eq('development') & s.kind.isin(kinds)].sort_values(['log_loss','name'])
        name = candidates.iloc[0]['name']
        test = heldout.loc[name]
        round_table.append({'round':number,'development_choice':name,'dev_LL':float(dev.loc[name,'log_loss']),
                            'eval_LL':float(test.log_loss),'eval_wins':int(test.wins)})
    round_frame = pd.DataFrame(round_table)
    round_frame.to_csv(out/'round_choices.csv',index=False,encoding='utf-8-sig')
    eval_table.to_csv(out/'final_models_summary.csv',index=False,encoding='utf-8-sig')
    selected_summary = [{k:(v.item() if hasattr(v,'item') else v) for k,v in row.items()}
                        for row in eval_table.to_dict('records')]
    (out/'final_models_summary.json').write_text(json.dumps(selected_summary,ensure_ascii=False,indent=2),encoding='utf-8')
    markdown = f'''# 五輪測試與最多三個成果版本

執行日期：2026-10-21。原始資料41,188筆，從第20,000筆開始事前預測。前12,000筆預測作開發，後9,188筆作後段評估。索引零起算、終點不包含。

## 最後保留的三個方案

這是同一個LDA基礎模型的三種校準／選擇架構，不是宣稱三種不同分類演算法。slot0是簡單先驗對照，不算交付模型。

{markdown_table(eval_table)}

slot1固定最近1,000筆sigmoid校準，作事先指定的透明對照。slot2只在開發期挑選硬選窗／退回／遲滯策略。slot3只在開發期挑選近期加權軟集成。不能依後段表現改選。Log loss與Brier越低越好。rate_MAE比例0.01代表1個百分點。hard_fallback是完全回到基準的樣本比例；軟集成的基準權重另見完整總表。

## 第1輪：從原始資料重現固定校準與硬選窗

固定LDA expanding模型每2,000筆重訓、只訓練到起點前3,000筆。最近500／1,000／2,000筆的sigmoid專家每250筆更新。硬選窗用最近1,000筆真正事前預測的LL，不用當下校準器回頭評自己的訓練集。gate沒有近期優勢就退回，one_se加入一個區塊標準誤安全邊際。

## 第2輪：近期加權軟集成

候選包含近期申購率基準與3個校準視窗。用最近2,000筆事前損失，半衰期500／1,000／2,000筆加權，再以temperature=0.01／0.03／0.1的softmax分配機率平均權重。較差者逐步減重，不突然完全切掉。這不是具有理論遺憾保證的Hedge，也不宣稱不會輸給基準。

## 第3輪：有切換耐心的退回規則

監測最近1,000／2,000筆，需連續1／2／3批低於-0.002的損失差才啟用，連續同樣批數高於+0.002才退回。中間區間保持狀態。此設計減少抖動，也可能延遲反應。三輪各自開發期第一名如下；它們不一定都被最後保留：

{markdown_table(round_frame)}

## 第4輪：標籤延遲壓測

以下只測前面開發選出的三個方案，不因延遲測試再換模型。每個delay都重新計算最近申購率與sigmoid校準，監測層也只使用已回報的歷史結果。delay=0／250／500／1,000筆，不是天數。基礎模型的3,000筆留白足以涵蓋這些延遲；基礎訓練不偷用尚未回報的標籤。

{markdown_table(d[d.phase.eq('evaluation')][['delay','name','log_loss','delta_LL','wins','blocks','rate_MAE','stable_screen']])}

## 第5輪：時間切分敏感度

在30,000／32,000／34,000列作開發終點，重選同樣三個角色，再對之後資料評估。另比較每1,000／2,000筆的大時段。只有32,000分界決定主要交付模型，其餘只是敏感度診斷。測試尾段重疊，不能把它們當成三次獨立驗證。

{markdown_table(t[['cut','granularity','role','name','log_loss','delta_LL','wins','blocks','stable_screen']])}

## 排序與機率仍分開

保留原始LDA排序，每250筆只挑前10%，後段分批Top10 lift={lift:.3f}，最差大時段lift={worst_lift:.3f}。三種架構共享同一個原始排序模型，不能聲稱是三份獨立排序改善。若機率完全退回基準，仍保留排序是明確分工選擇；若排序也停止，需用隨機名單作對照。

## 證據限制

- 這份資料已多次被分析，五輪是五個預先固定的實驗問題，不是五份獨立新資料。後段也不是全新外部盲測。
- 主要穩健篩選：LL/Brier下降、申購率MAE不惡化、至少80%大時段LL勝出、最差大時段LL不高於同情境基準。此為操作性標準，不是部署保證。固定與不同延遲的LL只能在相同資料區間／情境比較。
- 沒有完整日期與客戶ID，無法驗證同日邊界、客戶跨期獨立、真實回報延遲；也沒有金額、成本或隨機處置，不能推論獲利或AI聯繫的因果收益。
- 排除duration、本次campaign/contact/month/day_of_week與總體經濟變數。unknown保留，pdays=999另編碼。特徵準備不讀取y。
- 三份joblib是最後一次回測起點41,000的快照：基礎模型訓練至37,000、校準與選擇只用41,000之前已知結果，不含最後188筆標籤。不是全資料重訓、也不是會自動更新的生產服務。

## 重現與來源

來源：`bank-project_final/bank-additional/bank-additional-full.csv`。SHA-256：`{plan['data_sha256']}`。

從repository根目錄執行：`pip install -r Lun/requirements.txt`，再執行 `python Lun/run_experiments.py --out Lun/runs/reproduce`。每次使用新的輸出目錄。預設CSV位置由程式檔位置推導，不受目前工作目錄影響。完整計畫、逐批決策與機率均由程式產生。
'''
    (out/'five_round_report.md').write_text(markdown,encoding='utf-8')
    # HTML intentionally uses only built-in escaping and explicit tables, no JS/CDN.
    import html
    image = base64.b64encode((out/'five_rounds.png').read_bytes()).decode()
    intro = ''.join(f'<p>模型{i+1}：<code>{html.escape(p["name"])}</code></p>' for i,p in enumerate(chosen))
    body = f'<h1>五輪測試，收斂成三個成果版本</h1>{intro}<h2>後段評估</h2>'+eval_table.to_html(index=False,float_format=lambda v:f'{v:.4f}')
    body += f'<img alt="累積損失與延遲壓測" src="data:image/png;base64,{image}">'
    body += '<h2>各輪開發期選擇</h2>'+round_frame.to_html(index=False,float_format=lambda v:f'{v:.4f}')
    body += '<h2>五輪完整說明與限制</h2><pre>'+html.escape(markdown)+'</pre>'
    document = '''<!doctype html><html lang="zh-Hant"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1"><title>Bank Marketing 五輪成果</title><style>*{box-sizing:border-box}body{margin:0;background:#f5f4ef;color:#233748;font:16px/1.7 "Microsoft JhengHei",sans-serif}main{max-width:1320px;margin:auto;padding:30px}h2{margin-top:35px}table{border-collapse:collapse;font-size:13px;display:block;overflow:auto;background:white}td,th{padding:9px 12px;border-bottom:1px solid #dce2e6;white-space:nowrap}th{background:#e8edf2}img{width:100%;margin:20px 0}pre{white-space:pre-wrap;overflow-wrap:anywhere;font:14px/1.7 "Microsoft JhengHei",sans-serif}code,p{overflow-wrap:anywhere}</style><main>'''+body+'</main></html>'
    (out/'five_round_report.html').write_text(document,encoding='utf-8')


if __name__ == '__main__':
    import sys
    make_report(sys.argv[1])
