"""Maintain and repair the project data dictionary."""
from pathlib import Path
from datetime import datetime
import pandas as pd
import shutil, re, os, tempfile

def repair(root):
    """Repair the project data dictionary."""
    docs=root/'docs'; reports=root/'reports'
    paths=[docs/'data_dictionary.csv',docs/'data_dictionary.md',reports/'data_dictionary_summary.txt']
    csv,md,summary=paths
    data=pd.read_csv(csv,dtype=str,keep_default_na=False,encoding='utf-8-sig')
    defs={}
    def add(table,fields):
        """Register dataset field descriptions."""
        for line in fields.strip().splitlines():
            name,desc=line.split(' ',1); defs[table,name]=desc
    master='''amfi_code AMFI scheme identifier used to link scheme records.
fund_house Asset management company managing the scheme.
scheme_name Name of the mutual fund scheme.
category Broad asset category of the scheme.
plan Scheme plan, such as direct or regular.
expense_ratio_pct Annual operating expenses as a percentage of average net assets.'''
    add('fund_master',master+'''
sub_category More specific classification within the scheme category.
launch_date Date the scheme was launched.
benchmark Reference index used to assess scheme performance.
exit_load_pct Reported percentage charge on qualifying redemptions; conditions may vary.
min_sip_amount Minimum investment per systematic investment plan instalment.
min_lumpsum_amount Minimum one-time investment amount.
fund_manager Person or team responsible for managing the scheme portfolio.
risk_category Risk classification assigned to the scheme.
sebi_category_code Code representing the scheme's SEBI category in the dataset.''')
    for t in ['nav_history','investor_transactions','portfolio_holdings']:
        add(t,master.splitlines()[0])
    add('nav_history','''date Valuation date for the scheme NAV.
nav Net asset value per scheme unit on the valuation date.''')
    add('aum_by_fund_house','''date Reporting date for fund house assets.
fund_house Asset management company reporting these assets.
aum_lakh_crore Total assets under management in lakh crore rupees.
aum_crore Total assets under management in crore rupees.
num_schemes Number of schemes reported for the fund house.''')
    add('monthly_sip_inflows','''month Reporting month for systematic investment plan activity.
sip_inflow_crore Monthly SIP contributions in crore rupees.
active_sip_accounts_crore Active SIP account count in crores.
new_sip_accounts_lakh New SIP account count for the month in lakhs.
sip_aum_lakh_crore Assets attributed to SIP investments in lakh crore rupees.
yoy_growth_pct Percentage change from the same month one year earlier. Confirm the underlying SIP metric.''')
    add('category_inflows','''month Month in which category flows were recorded.
category Fund category for which net flows are reported.
net_inflow_crore Net flow in crore rupees; a negative value indicates net outflow.''')
    add('industry_folio_count','month Reporting month for industry folio counts.')
    for key,label in [('total','all categories'),('equity','equity funds'),('debt','debt funds'),('hybrid','hybrid funds'),('others','other categories')]:
        add('industry_folio_count',f'{key}_folios_crore Number of folios in {label}, in crores; not a count of unique investors.')
    add('scheme_performance',master+'''
benchmark_3yr_pct Reported three-year benchmark return, in percent.
alpha Estimated excess performance relative to the chosen return model.
beta Sensitivity of scheme returns to changes in benchmark returns.
sharpe_ratio Excess return over a risk-free rate per unit of total return volatility.
sortino_ratio Return above a target per unit of downside deviation.
std_dev_ann_pct Annualised standard deviation of returns, in percent.
max_drawdown_pct Largest peak-to-trough decline over the measurement period, in percent.
aum_crore Scheme assets under management in crore rupees.
morningstar_rating Morningstar rating recorded for the scheme.
risk_grade Risk grade reported in the performance dataset.''')
    for n in (1,3,5):add('scheme_performance',f'return_{n}yr_pct Reported {n}-year scheme return, in percent.')
    add('investor_transactions','''transaction_id Database-generated identifier for the transaction row.
investor_id Identifier linking transactions attributed to the same investor.
transaction_date Date of the investor transaction.
transaction_type Recorded transaction class, such as purchase or redemption.
amount_inr Transaction amount in Indian rupees; interpret direction using transaction type.
state State recorded for the investor transaction.
city City recorded for the investor transaction.
city_tier Classification of the recorded city by tier.
age_group Age range assigned to the investor.
gender Investor gender as recorded in the dataset.
annual_income_lakh Reported annual income in lakh rupees.
payment_mode Payment method associated with the transaction.
kyc_status Recorded Know Your Customer verification status.''')
    add('portfolio_holdings','''stock_symbol Ticker symbol identifying the held security.
stock_name Name of the stock held by the scheme.
sector Industry sector assigned to the holding.
weight_pct Holding value as a percentage of the portfolio value.
market_value_cr Market value of the holding in crore rupees.
current_price_inr Reported price per security unit in Indian rupees.
portfolio_date Reporting date of the portfolio snapshot.''')
    add('benchmark_indices','''date Trading date of the recorded index close.
index_name Name of the benchmark index.
close_value Closing level of the index in points on the trading date.''')
    keys=list(zip(data['Table Name'],data['Column Name']))
    if len(keys)!=82 or len(set(keys))!=82 or set(keys)!=set(defs): raise ValueError('Schema mismatch; no files written: '+str(set(keys)^set(defs)))
    notes={'monthly_sip_inflows.yoy_growth_pct':'Confirm which SIP measure is compared.', 'scheme_performance.returns':'Confirm whether multi-year fund and benchmark returns are cumulative or annualised.', 'scheme_performance.risk_metrics':'Confirm measurement periods, alpha model, risk-free rate, downside target and drawdown sign.', 'fund_master.minimums':'Confirm currency for minimum investment amounts.'}
    data['Description']=[defs[k] for k in keys]
    data['Description Status']=['REVIEW' if k==('monthly_sip_inflows','yoy_growth_pct') else 'DEFINED' for k in keys]
    status=data['Description Status'].tolist()
    lines=['# Mutual Fund Analytics — Data dictionary','','10 tables · 82 descriptions · 81 source columns · 1 generated identifier','','Definitions inferred from the schema, not independently source-verified. The CSV retains all original column metadata. See `table_summary.csv` and `database_relationships.csv` for additional details.','','## Source checks','']+[f'- `{k}`: {v}' for k,v in notes.items()]
    cols=['Column Name','SQL Data Type','Primary Key','Foreign Key','References','Nullable','Description','Description Status']
    def row(vals):
        """Format values as a Markdown table row."""
        return '| '+' | '.join(str(x).replace('|',r'\|').replace('\n',' ') for x in vals)+' |'
    for t,g in data.groupby('Table Name',sort=False):
        lines+=['',f'## {t} ({len(g)} columns)','',row(cols),row(['---']*len(cols))]+[row(v) for v in g[cols].values]
    report=['Mutual Fund Analytics — SQLite data dictionary','Total Tables: 10','Total SQL Columns: 82','Source Columns: 81','Generated Columns: 1','Descriptions populated: 82/82','Defined Columns: 81','Descriptions Requiring Review: 1','Defined coverage: 98.78%','Source verification: pending','']+lines[6:10]
    backup=root/'backups'/datetime.now().strftime('dictionary_%Y%m%d_%H%M%S_%f'); backup.mkdir(parents=True)
    reports.mkdir(exist_ok=True)
    for p in paths:
        if p.exists():shutil.copy2(p,backup/p.name)
    print('Backup:',backup)
    with tempfile.TemporaryDirectory(dir=root) as tmp:
        staged=[Path(tmp)/p.name for p in paths]
        data.to_csv(staged[0],index=False,encoding='utf-8-sig')
        for p,txt in zip(staged[1:],[lines,report]):p.write_text('\n'.join(txt)+'\n',encoding='utf-8')
        def check(files):
            """Inspect source CSV data for dictionary validation."""
            d=pd.read_csv(files[0],dtype=str,keep_default_na=False,encoding='utf-8-sig')
            if not d.equals(data) or any(p.read_bytes()!=s.read_bytes() for p,s in zip(files[1:],staged[1:])):raise ValueError('Verification failed')
        check(staged); changed=[]
        try:
            for s,p in zip(staged,paths):
                dest=Path(tmp)/('new_'+p.name);shutil.copyfile(s,dest);os.replace(dest,p);changed.append(p)
            check(paths)
        except Exception:
            for p in changed:
                old=backup/p.name
                if old.exists():shutil.copy2(old,p)
                else:p.unlink(missing_ok=True)
            raise
    print('Saved and verified: 82 descriptions, 81 DEFINED, 1 REVIEW (monthly_sip_inflows.yoy_growth_pct).')
    print('CSV:',csv)
if __name__=='__main__':repair(Path(r'C:\Users\RAJU\Desktop\Mutual_Fund_Analytics'))
