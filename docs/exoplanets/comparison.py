from figures import *
from datetime import date
import matplotlib.ticker as ticker
def material(name):
    with (OUT/(name+'.csv')).open() as f:return list(csv.DictReader(f))
data=material('sensitivity')
fig=plt.figure(figsize=(7.12,5.15),layout='constrained')
gs=fig.add_gridspec(2,2,height_ratios=[1,1.16],hspace=.16,wspace=.12)
a,b,c=fig.add_subplot(gs[0,0]),fig.add_subplot(gs[0,1]),fig.add_subplot(gs[1,:])
for ax,label in zip([a,b,c],['A   WASP-17 b  /  Na doublet','B   HD 189733 b  /  IRAC','C   HD 209458 b  /  equilibrium retrievals']):
    ax.set_title(label,loc='left',weight='bold',fontsize=10,pad=10)
    ax.spines.left.set_visible(False)
    ax.tick_params(axis='y',length=0)
    ax.set_axisbelow(True)
    ax.grid(axis='x',color='#dce6e8',lw=.6)
for ax,sub,col in [(a,data[:3],TEAL),(b,data[3:5],RUST)]:
    ax.axvline(0,color=SLATE,lw=1)
    for j,r in enumerate(sub):
        ax.errorbar(float(r['value']),j,xerr=float(r['reported_error']),fmt='o',capsize=3,color=col,ms=6,lw=1.6)
    ax.set_yticks(range(len(sub)),[r['label'] for r in sub])
    ax.set_ylim(len(sub)-.42,-.58)
a.set(xlim=(-.1,1.84),xlabel='Excess absorption (%)')
b.set(xlim=(-2.3,2.4),xlabel='Radius change (%)')
b.set_yticks([0,1],['S1454','S1457'])
b.errorbar(-.84,.27,xerr=.84,fmt='|',capsize=2,lw=1,color=SLATE)
b.annotate('systematic',(.18,.30),fontsize=7.5,color=SLATE,va='center')
c.set_xscale('log')
c.axvline(1,lw=1,ls='--',color=SLATE)
c.set_xticks([.3,.5,1,2,5,10],['0.3','0.5','1','2','5','10'])
c.xaxis.set_minor_locator(ticker.NullLocator())
for j,r in enumerate(data[5:]):
    color=[TEAL,RUST,INK][j]
    lo,hi=float(r['low']),float(r['high'])
    c.plot([lo,hi],[j,j],lw=5,color=color,solid_capstyle='round')
    c.text(hi*1.11,j,f'{lo:g}–{hi:g}',va='center',fontsize=8,color=color)
c.set_yticks(range(3),[r['label'] for r in data[5:]])
c.set(ylim=(2.55,-.55),xlim=(.26,21),xlabel='Atmospheric metallicity relative to solar  ·  log scale')
save(fig,'sensitivity')
epoch=material('epochs')
fig,ax=plt.subplots(figsize=(7.1,2.26))
ax.axis('off')
ax.set(xlim=(-1.85,8.55),ylim=(-1.12,2.07))
months=['Mar','Mar','May','Jul','Aug','Jun','Aug','Aug','Aug']
for start,end,yr in [(0,4,2022),(5,6,2023),(7,8,2024)]:
    ax.text((start+end)/2,1.83,str(yr),ha='center',weight='bold')
    ax.plot([start-.43,end+.43],[1.7]*2,color=SLATE,lw=.7)
for i,r in enumerate(epoch):
    pair=all(r[k+'_date'] for k in ['S0354','S1215'])
    if pair:
        assert abs((date.fromisoformat(r['S0354_date'])-date.fromisoformat(r['S1215_date'])).days)<=1
        ax.plot([i,i],[0,.83],lw=1.6,color='#95b9be',ls='--',zorder=0)
    ax.text(i,1.37,months[i],ha='center',fontsize=8,color=SLATE)
    for y,k in [(.83,'S0354'),(0,'S1215')]:
        day=r[k+'_date'][-2:]
        if day:
            ax.scatter(i,y,s=410,color=TEAL if pair else RUST,marker='o' if pair else 's')
            ax.text(i,y,day,ha='center',va='center',color='white',fontsize=8,weight='bold')
        else:ax.text(i,y,'–',ha='center',va='center',color=SLATE)
for y,k in [(.83,'S0354'),(0,'S1215')]:
    ax.text(-1.75,y,k,va='center',weight='bold')
ax.text(-1.75,-.78,'Paired circles   Likely shared epoch',color=TEAL,weight='bold',fontsize=8.4)
ax.text(4,-.78,'Square   One analysis only',color=RUST,weight='bold',fontsize=8.4)
save(fig,'epochs')
