
import json, math
import matplotlib
matplotlib.use('Agg')
import matplotlib.pyplot as plt
import os
R = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
data = json.load(open(R+"/data/austin_bg_test.json"))
x=[d[6]+0.5 for d in data]; yc=[d[5]+0.5 for d in data]; yv=[d[7]+0.5 for d in data]
fig,ax=plt.subplots(1,2,figsize=(13,6),sharex=True)
for a,y,lab,c in [(ax[0],yc,"total crime calls","tab:red"),(ax[1],yv,"violent crime calls","tab:purple")]:
    a.scatter(x,y,s=14,alpha=0.55,color=c,edgecolors='none')
    lx=[math.log(v) for v in x]; ly=[math.log(v) for v in y]
    n=len(lx); mx=sum(lx)/n; my=sum(ly)/n
    b=sum((u-mx)*(w-my) for u,w in zip(lx,ly))/sum((u-mx)**2 for u in lx)
    aa=my-b*mx
    xs=[min(x),max(x)]
    a.plot(xs,[math.exp(aa+b*math.log(v)) for v in xs],'k--',lw=1.5,label='fit: slope %.2f'%b)
    a.plot(xs,[math.exp(my-b*mx)*v for v in xs],'g:',lw=1.2,label='slope 1 (pure presence)')
    r=sum((u-mx)*(w-my) for u,w in zip(lx,ly))/math.sqrt(sum((u-mx)**2 for u in lx)*sum((w-my)**2 for w in ly))
    a.set_xscale('log'); a.set_yscale('log')
    a.set_xlabel('non-crime service calls per 1,000 residents\n(stolen base = presence proxy)')
    a.set_ylabel(lab+' per 1,000 residents')
    a.set_title('%s vs stolen base\ncorr %.2f  (slope %.2f)'%(lab,r,b))
    a.legend(loc='upper left',fontsize=9)
    a.grid(alpha=0.25,ls=':')
fig.suptitle('Austin CAD 2024, 648 census block groups (1.08M residents): crime per resident scales ~1:1 with presence per resident',fontsize=11)
plt.tight_layout(rect=[0,0,1,0.94])
plt.savefig(R+"/figures/stolen_base_test.png",dpi=130)
print("saved")
