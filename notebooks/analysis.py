from pathlib import Path
import numpy as np, pandas as pd, matplotlib.pyplot as plt
import statsmodels.formula.api as smf
from scipy.stats import ttest_1samp
p=Path('data/raw'); out=Path('reports'); fig=out/'figures'; fig.mkdir(parents=True,exist_ok=True)
read=lambda n:pd.read_csv(p/f'{n}.csv')
a=read('train'); d=a.merge(read('meal_info'),on='meal_id',how='left',validate='many_to_one').merge(read('fulfilment_center_info'),on='center_id',how='left',validate='many_to_one')
assert len(a)==len(d) and a.num_orders.sum()==d.num_orders.sum() and d[['category','center_type']].notna().all().all()
d['discount']=((d.base_price-d.checkout_price)/d.base_price.where(d.base_price.gt(0)))*100
d['revenue']=d.checkout_price*d.num_orders
w=d.groupby('week').num_orders.sum(); c=d.groupby('category').num_orders.sum().sort_values(ascending=False); m=d.groupby('meal_id').num_orders.sum().sort_values(ascending=False)
for label,v in [('category',c),('meal',m)]:
    share=v.cumsum()/v.sum(); pd.DataFrame({'orders':v,'cumulative_share':share,'in_80_percent':share.shift(fill_value=0)<.8}).to_csv(out/f'{label}_pareto.csv')
w.to_csv(out/'weekly.csv'); center=d.groupby(['center_type','center_id']).num_orders.sum().rename('orders').reset_index(); center.sort_values('orders',ascending=False).to_csv(out/'centers.csv',index=False); center.groupby('center_type').orders.agg(['size','sum','mean','median']).to_csv(out/'center_types.csv')
weekly_meal=d.groupby(['meal_id','week']).num_orders.sum(); vol=weekly_meal.groupby('meal_id').agg(['mean','std','count','sum']); vol['cv']=vol['std']/vol['mean']; vol['priority']=(vol['mean'].rank(pct=True)+vol.cv.rank(pct=True))/2; vol.sort_values('priority',ascending=False).to_csv(out/'volatility.csv')
keys=['center_id','meal_id']; d['pair']=d.groupby(keys).ngroup(); d['log_orders']=np.log1p(d.num_orders); promos=['emailer_for_promotion','homepage_featured']; gaps=[]
for x in promos:
    g=d.groupby(keys+[x]).num_orders.mean().unstack().dropna(); effect=100*(g[1]/g[0]-1); test=ttest_1samp(effect,0); lo,hi=test.confidence_interval(); gaps.append([x,len(g),effect.mean(),lo,hi,test.pvalue]);
pd.DataFrame(gaps,columns=['promotion','pairs','mean_pct','ci_low','ci_high','p_value']).to_csv(out/'paired_promotions.csv',index=False)
x=d.dropna(subset=['discount']).copy(); z=['log_orders','discount']+promos; x[z]=x[z]-x.groupby('pair')[z].transform('mean'); fit=smf.ols('log_orders ~ 0 + discount + emailer_for_promotion + homepage_featured',x).fit(cov_type='cluster',cov_kwds={'groups':x.center_id}); ci=fit.conf_int(); pd.DataFrame({'pct':100*np.expm1(fit.params),'low':100*np.expm1(ci[0]),'high':100*np.expm1(ci[1]),'p':fit.pvalues}).to_csv(out/'adjusted.csv')
q1,q3=d.num_orders.quantile([.25,.75]); gaps_internal=d.groupby(keys).week.agg(['min','max','nunique']); gaps_internal=(gaps_internal['max']-gaps_internal['min']+1-gaps_internal['nunique']); print({'rows':len(d),'orders':int(d.num_orders.sum()),'weekly_mean':w.mean(),'revenue':d.revenue.sum(),'mean_discount_pct':d.discount.mean(),'any_promo_pct':100*d[promos].eq(1).any(axis=1).mean(),'missing_cells':int(d.isna().sum().sum()),'duplicate_grain':int(d.duplicated(keys+['week']).sum()),'price_above_base':int(d.discount.lt(0).sum()),'iqr_high':int(d.num_orders.gt(q3+1.5*(q3-q1)).sum()),'internal_missing_pair_weeks':int(gaps_internal.sum())})
print(center.sort_values('orders',ascending=False).head(1)); print(vol.sort_values('priority',ascending=False).head(3)); print(pd.read_csv(out/'adjusted.csv')); print(pd.read_csv(out/'paired_promotions.csv')); print(w.min(),w.max()); print(pd.read_csv(out/'category_pareto.csv').in_80_percent.sum(),pd.read_csv(out/'meal_pareto.csv').in_80_percent.sum())
def save(ax,name,title):
    ax.set_title(title); ax.figure.tight_layout(); ax.figure.savefig(fig/f'{name}.png',dpi=160); plt.close(ax.figure)
save(w.plot(figsize=(8,4),ylabel='Orders',xlabel='Week'),'weekly',f'Weekly demand peaks in week {w.idxmax()}')
save(c.head(8).sort_values().plot.barh(figsize=(8,4),xlabel='Orders'),'category',f'{c.index[0]} lead total demand')
ax=d.boxplot(column='log_orders',by='homepage_featured',showfliers=False,grid=False); ax.figure.suptitle(''); med=d.groupby('homepage_featured').num_orders.median(); save(ax,'promotion',f'Median orders: {med[0]:.0f} without vs {med[1]:.0f} with homepage')
ax=d.sample(min(9000,len(d)),random_state=42).plot.scatter(x='discount',y='log_orders',alpha=.12,figsize=(8,4)); save(ax,'discount','Order volumes vary widely at similar discounts')
