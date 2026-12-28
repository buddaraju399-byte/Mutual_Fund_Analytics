"""Generate the Bluestock Mutual Fund Analytics capstone report (20 pages).

Run from the project root with the project virtual environment activated:
    python generate_final_report.py
Output: Final_Report.pdf in the project root.
Requires ReportLab and Pillow; uses existing local PNG charts and screenshots.
All numeric findings are from the completed capstone analysis, not live market data.
"""
from pathlib import Path
from xml.sax.saxutils import escape
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib import colors
from reportlab.lib.utils import ImageReader
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import Paragraph, Table, TableStyle

ROOT = Path(__file__).resolve().parent
CHARTS = ROOT / 'reports' / 'charts'
SHOTS = ROOT / 'dashboard' / 'screenshots'
OUTPUT = ROOT / 'Final_Report.pdf'
NAVY = colors.HexColor('#132B4F')
BLUE = colors.HexColor('#2165C2')
TEAL = colors.HexColor('#087D83')
INK = colors.HexColor('#26394D')
MUTED = colors.HexColor('#53687E')
PALE = colors.HexColor('#EFF5FB')
LINE = colors.HexColor('#D8E3EF')
WHITE = colors.white
W, H = A4
M = 43
CW = W - 2*M

CHART_FILES = [
    '02_bull_run_2023.png', '03_market_correction_2024.png',
    '04_aum_growth_analysis.png', '05_sip_inflow_analysis.png',
    '08_category_inflow_heatmap.png', '09_investor_age_distribution.png',
    '12_state_wise_sip_investment.png', '14_folio_growth_analysis.png',
    '15_nav_return_correlation_heatmap.png', '16_sector_allocation_donut.png',
    'cagr_top10_comparison.png', 'sharpe_top10.png', 'fund_scorecard_top10.png',
    'benchmark_chart.png', 'rolling_sharpe_chart.png', 'sector_hhi_chart.png',
]
SCREEN_FILES = [
    '01_industry_overview.png', '02_fund_performance.png',
    '03_investor_analytics.png', '04_sip_market_trends.png',
]


def preflight():
    """Require readable source visuals before creating a report."""
    paths = [CHARTS / name for name in CHART_FILES] + [SHOTS / name for name in SCREEN_FILES]
    errors = []
    for p in paths:
        if not p.is_file():
            errors.append(f'Missing: {p.relative_to(ROOT)}')
            continue
        try:
            iw, ih = ImageReader(str(p)).getSize()
            if iw <= 0 or ih <= 0:
                raise ValueError('invalid image dimensions')
        except Exception as exc:
            errors.append(f'Unreadable: {p.relative_to(ROOT)} ({exc})')
    if errors:
        raise SystemExit('Report not generated. Fix these source files first:\n' + '\n'.join(errors))
    print(f'Source images verified: {len(paths)}/{len(paths)}')


class Report:
    """Draw a consistent, fixed-page report and detect layout overflow."""
    def __init__(self, path):
        """Initialize the PDF report canvas and state."""
        self.c = canvas.Canvas(str(path), pagesize=A4, pageCompression=1)
        self.c.setTitle('Bluestock Fintech | Mutual Fund Analytics Capstone')
        self.c.setSubject('Final capstone report: data, ETL, EDA, performance, dashboard and risk')
        self.page = 0
        self.y = 0

    def para(self, text, size=10.5, leading=15, color=INK, bold=False, x=M, width=CW, gap=8):
        """Draw a wrapped paragraph, advancing the page cursor."""
        style = ParagraphStyle('body', fontName='Helvetica-Bold' if bold else 'Helvetica',
                               fontSize=size, leading=leading, textColor=color, spaceAfter=0)
        p = Paragraph(escape(str(text)).replace('\n', '<br/>'), style)
        _, h = p.wrap(width, H)
        self.check(h)
        p.drawOn(self.c, x, self.y-h)
        self.y -= h+gap

    def check(self, h):
        """Validate available space on the current page."""
        if self.y-h < 54:
            raise RuntimeError(f'Content exceeds page {self.page}: remaining {self.y-54:.0f} pt, required {h:.0f} pt')

    def start(self, title, kicker):
        """Begin a new report page."""
        self.page += 1
        c = self.c
        c.setFillColor(NAVY); c.rect(0,H-22,W,22,fill=1,stroke=0)
        c.setFont('Helvetica-Bold',8); c.setFillColor(WHITE)
        c.drawString(M,H-14,'BLUESTOCK FINTECH  /  MUTUAL FUND ANALYTICS')
        c.setFont('Helvetica',8); c.drawRightString(W-M,H-14,'CAPSTONE REPORT')
        self.y = H-49
        self.para(kicker.upper(), size=9, leading=12, color=TEAL, bold=True, gap=6)
        self.para(title, size=23, leading=27, color=NAVY, bold=True, gap=13)
        c.setStrokeColor(LINE); c.line(M,self.y,W-M,self.y); self.y -= 12

    def section(self, text):
        """Render a formatted section heading."""
        self.para(text,size=13,leading=17,color=BLUE,bold=True,gap=6)

    def bullets(self, items):
        """Render a sequence of bullet points."""
        for item in items:
            self.para('- '+item, size=10.2, leading=14.2, gap=7)

    def table(self, headers, rows, widths=None, size=9):
        """A wrapped, banded table with an explicit layout budget."""
        n = len(headers)
        widths = widths or [CW/n]*n
        def cell(v, head=False):
            """Format a report table cell."""
            style=ParagraphStyle('cell',fontName='Helvetica-Bold' if head else 'Helvetica',
                fontSize=size,leading=size+3,textColor=WHITE if head else INK)
            return Paragraph(escape(str(v)),style)
        data=[[cell(v,True) for v in headers]]+[[cell(v) for v in row] for row in rows]
        t=Table(data,colWidths=widths,hAlign='LEFT')
        t.setStyle(TableStyle([
            ('BACKGROUND',(0,0),(-1,0),NAVY),('ROWBACKGROUNDS',(0,1),(-1,-1),[WHITE,PALE]),
            ('VALIGN',(0,0),(-1,-1),'TOP'),('TOPPADDING',(0,0),(-1,-1),7),
            ('BOTTOMPADDING',(0,0),(-1,-1),7),('LEFTPADDING',(0,0),(-1,-1),8),
            ('RIGHTPADDING',(0,0),(-1,-1),8),('LINEBELOW',(0,-1),(-1,-1),0.5,LINE)]))
        _,h=t.wrap(CW,H); self.check(h); t.drawOn(self.c,M,self.y-h); self.y-=h+12

    def tiles(self, items):
        """Draw a row of compact metric cards."""
        ch=76; spacing=10; ww=(CW-spacing*(len(items)-1))/len(items)
        self.check(ch)
        for i,(value,label) in enumerate(items):
            x=M+i*(ww+spacing)
            self.c.setFillColor(PALE); self.c.roundRect(x,self.y-ch,ww,ch,7,fill=1,stroke=0)
            self.c.setFillColor(TEAL); self.c.rect(x,self.y-ch,3,ch,fill=1,stroke=0)
            s=20
            while self.c.stringWidth(value,'Helvetica-Bold',s)>ww-20 and s>12: s-=1
            self.c.setFillColor(NAVY); self.c.setFont('Helvetica-Bold',s); self.c.drawString(x+11,self.y-30,value)
            st=ParagraphStyle('tile',fontName='Helvetica',fontSize=9,leading=11,textColor=MUTED)
            p=Paragraph(escape(label),st); _,hh=p.wrap(ww-20,35); p.drawOn(self.c,x+11,self.y-39-hh)
        self.y-=ch+14

    def image(self, path, caption, max_h=245):
        """Fit the complete visual without cropping or distortion."""
        img=ImageReader(str(path)); iw,ih=img.getSize()
        scale=min(CW/iw,max_h/ih); dw,dh=iw*scale,ih*scale
        self.check(dh+30)
        self.c.drawImage(img,M+(CW-dw)/2,self.y-dh,dw,dh,mask='auto')
        self.y-=dh+4
        self.para(caption,size=8.4,leading=11,color=MUTED,gap=11)

    def note(self, text):
        """Render a supporting report note."""
        self.para(text,size=9,leading=12,color=MUTED,gap=8)

    def end(self, source=''):
        """Finish the current report page."""
        if source:
            self.note('Source: '+source)
        c=self.c
        c.setStrokeColor(LINE); c.line(M,41,W-M,41)
        c.setFont('Helvetica',8); c.setFillColor(MUTED)
        c.drawString(M,27,'Academic analysis  |  Historical capstone dataset')
        c.drawRightString(W-M,27,f'{self.page:02d} / 20')
        c.showPage()

    def cover(self):
        """Generate the report cover page."""
        self.page+=1; c=self.c
        c.setFillColor(NAVY); c.rect(0,0,W,H,fill=1,stroke=0)
        c.setFillColor(BLUE); c.rect(0,H-18,W,18,fill=1,stroke=0)
        c.setFillColor(TEAL); c.rect(M,H-126,62,5,fill=1,stroke=0)
        self.y=H-88
        self.para('BLUESTOCK FINTECH',size=12,leading=16,color=WHITE,bold=True,gap=52)
        self.para('Mutual Fund\nAnalytics Capstone',size=37,leading=43,color=WHITE,bold=True,gap=19)
        self.para('Final Project Report',size=22,leading=27,color=colors.HexColor('#A9D4FF'),gap=18)
        self.para('Data engineering, exploratory analytics, fund performance, investor behaviour and portfolio risk',
                  size=13,leading=19,color=WHITE,gap=39)
        c.setStrokeColor(colors.HexColor('#527497')); c.line(M,self.y,W-M,self.y); self.y-=23
        self.para('Seven-day internship capstone',size=13,leading=18,color=WHITE,bold=True,gap=10)
        self.para('Historical analysis period: January 2022 - May 2026\nFinal report preparation: December 2026',size=11,leading=17,color=WHITE,gap=10)
        c.setFont('Helvetica',9); c.setFillColor(colors.HexColor('#BCD3E7'))
        c.drawString(M,64,'Prepared for academic evaluation. Not investment advice.')
        c.drawRightString(W-M,28,'01 / 20'); c.showPage()


def build(path):
    """Build all 20 required report pages from the validated project assets."""
    r=Report(path)
    r.cover()

    r.start('Contents','Report navigation')
    r.table(['Section','Page'],[
        ('Executive summary','3'),('Project objectives and scope','4'),('Data sources and coverage','5'),
        ('ETL and cleaning workflow','6'),('Database and data quality','7'),('EDA: NAV trends and AUM','8'),
        ('EDA: SIP and category inflows','9'),('EDA: investor demographics and geography','10'),
        ('EDA: folios, correlation and sectors','11'),('Performance and risk-adjusted returns','12'),
        ('Fund scorecard and benchmark comparison','13'),('Advanced analytics and risk','14'),
        ('Power BI: Industry Overview','15'),('Power BI: Fund Performance','16'),
        ('Power BI: Investor Analytics','17'),('Power BI: SIP & Market Trends','18'),
        ('Recommendations','19'),('Limitations and conclusion','20')], [CW-65,65],size=9.2)
    r.end()

    r.start('Executive summary','Project overview')
    r.tiles([('40','Mutual fund schemes'),('87,533','Cleaned dataset records'),('5,000','Sample investors')])
    r.para('This capstone develops a reproducible analytics workflow for the supplied Indian mutual fund datasets. Ten cleaned datasets are consolidated into a relational SQLite database, analysed in Python and presented through a four-page Power BI report. The aim is to connect market trends, fund-level performance, investor activity and portfolio concentration into one interpreted set of results.')
    r.section('Main findings')
    r.bullets([
        'In 2023, 34 of 40 schemes had positive annual NAV returns; the mean scheme return was 19.21%.',
        'December 2025 SIP inflow reached INR 31,002 crore, and industry folios reached 26.12 crore in the supplied series.',
        'The highest three-year NAV-based CAGR was 35.11% for Axis Midcap Fund - Regular - Growth. Mirae Asset Large Cap Fund - Regular - Growth led the Sharpe ranking at 1.4625.',
        'Banking accounted for 19.18% of average recorded equity-sector allocation; Banking, IT and Pharma together accounted for 44.56%.',
        'Historical daily tail-loss measures were materially larger for small-cap funds than for the liquid funds in this dataset.'])
    r.section('Deliverable approach')
    r.para('The report combines exploratory findings, risk metrics, scorecard methodology, dashboard screenshots and advanced analytics. All figures are historical or assignment-data results, not guarantees or an independently verified live market view.')
    r.end('Day 3 EDA findings; Day 4 performance findings; Day 6 advanced analytics outputs.')

    r.start('Project objectives and scope','Business problem')
    r.para('The project addresses the need to compare mutual fund schemes and understand investor behaviour using integrated, clean, reproducible data. Industry-level observations are distinguished from the limited set of fund houses and individual schemes in the assignment.')
    r.table(['Objective','Implementation'],[
        ('Data engineering','Load, standardise, validate and integrate ten tabular datasets.'),
        ('Database analytics','Build a SQLite model and SQL analytical outputs with documented keys.'),
        ('Exploratory analysis','Examine NAV, assets, SIP, categories, investors, geography, folios and sectors.'),
        ('Performance analysis','Compare CAGR, Sharpe, Sortino, alpha, beta, drawdown and benchmark tracking.'),
        ('Decision support','Build a transparent weighted fund scorecard and an interactive Power BI report.'),
        ('Advanced analytics','Estimate historical VaR/CVaR, rolling Sharpe, cohorts, SIP continuity and sector HHI.')], [145,CW-145])
    r.section('Analysis boundaries')
    r.bullets(['NAV panel: 3 January 2022 to 29 May 2026 (40 schemes).','Industry SIP series: January 2022 to December 2025.','Investor transaction sample: 1 January 2024 to 30 May 2025.','Portfolio holdings snapshot: 31 December 2025.'])
    r.end('Capstone assignment, Days 1-7; cleaned dataset coverage.')

    r.start('Data sources and coverage','Data inventory')
    r.table(['Cleaned dataset','Rows','Coverage / purpose'],[
        ('Fund master','40','Scheme identifiers, category, plan and expenses'),
        ('NAV','46,000','Daily NAV observations for 40 schemes'),
        ('AUM by fund house','90','Selected fund houses and reporting dates'),
        ('Monthly SIP inflows','48','Monthly inflow and account measures'),
        ('Category inflows','144','12 categories across FY 2024-25'),
        ('Industry folio count','21','Recorded historical industry milestones'),
        ('Performance','40','Supplied scheme-level performance and AUM'),
        ('Transactions','32,778','Sample investor transaction events'),
        ('Portfolio holdings','322','Equity holdings and sector weights'),
        ('Benchmark indices','8,050','Seven benchmark index series')],[155,55,CW-210])
    r.tiles([('10','Cleaned datasets'),('87,533','Total records'),('1,150','NAV dates per scheme')])
    r.para('The supplied datasets are treated as the project data source. AMFI codes connect fund-level tables; transaction and reporting dates establish temporal comparability. Numeric measures are interpreted using their stated units (INR, crore, lakh crore, percent or index points).')
    r.end('data/processed/clean_*.csv; Day 3 dataset summary; Day 4 NAV history coverage.')

    r.start('ETL and cleaning workflow','ETL implementation')
    r.para('A structured Python and Pandas workflow transforms raw input into analysis-ready datasets. The process is organised around consistent keys, column types, financial-value checks and reproducible output paths.')
    r.table(['Stage','Operation','Output'],[
        ('01  Extract','Read source CSVs; inspect schemas and record counts.','Raw data inventory'),
        ('02  Transform','Standardise names, dates, identifiers, numeric fields and categories.','Typed dataframes'),
        ('03  Validate','Inspect missing values, duplicate keys, unmatched codes and invalid values.','Quality reports'),
        ('04  Load','Export cleaned CSVs and populate SQLite tables.','Processed CSVs / SQLite'),
        ('05  Analyse','Verify records, execute SQL queries and build notebook outputs.','Reports and charts')],[95,235,CW-330])
    r.section('Reproducibility')
    r.para('The cleaning notebook, Python pipeline components, SQL results and data dictionary document the transformations. Dynamic project paths avoid relying on one developer machine for notebook execution. The dashboard imports the processed sources and the calculated scorecard.')
    r.section('Validation controls')
    r.bullets(['Preserve AMFI codes as consistent identifiers; reconcile scheme joins.','Check positive NAV and valid financial records, and identify invalid or duplicate keys.','Keep supplied performance fields separate from recomputed NAV-derived metrics.','Exclude local raw datasets, database files and credentials from the public repository.'])
    r.end('Day 2 cleaning and SQL reports; pipeline execution summary; repository .gitignore.')

    r.start('Database and quality validation','Database model')
    r.tiles([('10','SQLite tables'),('40/40','NAV-to-master scheme match'),('0','Reported integrity errors')])
    r.section('Relational design')
    r.para('The master scheme table represents the fund dimension. NAV, scheme performance, holdings and transactions reference the AMFI scheme code. The market and industry time series retain date and reporting-period fields for analysis. Power BI uses a dedicated date dimension and a fund dimension to filter the corresponding fact tables.')
    r.table(['Control','Reported result'],[
        ('Cleaned dataset inventory','10 datasets; 87,533 records'),('NAV panel completeness','46,000 observations; 40 schemes; no duplicate scheme-date keys'),('NAV validity','No missing NAV or AMFI codes; no invalid NAV values'),('SQLite integrity','Database integrity validation passed'),('Referential checks','No orphan or foreign-key errors reported'),('Power BI model','13 relationships created during dashboard development')],[165,CW-165])
    r.section('Quality assurance')
    r.para('The notebook, CSV and chart validations confirm the existence and internal consistency of reported analytical outputs. These checks do not independently authenticate the assignment data against all market sources. The analysis retains the source coverage limitations rather than extrapolating unavailable history.')
    r.end('Day 2 database validation; Day 4 NAV coverage; dashboard model completion records.')

    r.start('NAV trends and AUM','Exploratory data analysis')
    r.tiles([('19.21%','Mean 2023 NAV return'),('85%','Schemes positive in 2023'),('12.50 L Cr','SBI AUM, Dec 2025')])
    r.image(CHARTS/'02_bull_run_2023.png','Figure 1. Scheme NAV returns during 2023.',max_h=140)
    r.image(CHARTS/'03_market_correction_2024.png','Figure 2. Within-2024 maximum drawdown by scheme.',max_h=140)
    r.image(CHARTS/'04_aum_growth_analysis.png','Figure 3. AUM by selected fund house and year.',max_h=140)
    r.para('Kotak Bluechip Fund - Regular - Growth led 2023 at 58.49%. In 2024 the average within-year maximum drawdown was -11.61%, with DSP Small Cap Fund - Regular - Growth recording -31.11%. Among the ten analysed fund houses SBI represented 19.92% of combined December 2025 AUM.',size=9.8,leading=13.8)
    r.end('EDA findings 1-4; bull run, market correction and AUM reports.')

    r.start('SIP and category inflows','Exploratory data analysis')
    r.tiles([('31,002 Cr','Dec 2025 SIP inflow (INR)'),('9.35 Cr','Active SIP accounts, Dec 2025'),('90.43%','Account growth since Jan 2022')])
    r.image(CHARTS/'05_sip_inflow_analysis.png','Figure 4. Monthly SIP inflows, January 2022 - December 2025.',max_h=190)
    r.image(CHARTS/'08_category_inflow_heatmap.png','Figure 5. Category net inflows by month, FY 2024-25.',max_h=190)
    r.para('Total recorded category net inflow for FY 2024-25 was INR 932,239 crore. Liquid funds contributed INR 451,275 crore (48.41%), indicating that this data-driven inflow comparison is strongly influenced by the liquid category.',size=9.8,leading=13.8)
    r.end('Monthly SIP inflows and category inflow summary; EDA findings.')

    r.start('Investor demographics and geography','Exploratory data analysis')
    r.tiles([('5,000','Unique sample investors'),('32,778','Recorded transactions'),('19,716','SIP transactions')])
    r.image(CHARTS/'09_investor_age_distribution.png','Figure 6. Investor age distribution.',max_h=190)
    r.image(CHARTS/'12_state_wise_sip_investment.png','Figure 7. Recorded SIP amounts by state.',max_h=190)
    r.para('The 26-35 age group contained 2,033 investors (40.66%). T30 cities accounted for 66.70% of investors and 66.72% of SIP amounts. Madhya Pradesh had the largest individual state SIP share (9.52%). These findings describe the supplied investor sample, not the entire Indian investor population.',size=9.8,leading=13.8)
    r.end('Unique investor demographics; geographic concentration; state-wise SIP analysis.')

    r.start('Folios, correlation and sector exposure','Exploratory data analysis')
    r.image(CHARTS/'14_folio_growth_analysis.png','Figure 8. Industry folio growth based on recorded milestones.',max_h=154)
    r.image(CHARTS/'15_nav_return_correlation_heatmap.png','Figure 9. Daily NAV return correlations for ten selected schemes.',max_h=165)
    r.image(CHARTS/'16_sector_allocation_donut.png','Figure 10. Average normalised recorded sector allocation across 34 equity schemes.',max_h=155)
    r.para('Folios rose from 13.26 crore in January 2022 to 26.12 crore in December 2025 (+96.98%). The correlation matrix covers 45 distinct fund pairs. Banking, IT and Pharma represented 44.56% of the average sector allocation.',size=9.5,leading=13)
    r.end('Folio growth analysis; NAV return correlation matrix; final sector allocation.')

    r.start('Performance and risk-adjusted returns','Fund performance analysis')
    r.image(CHARTS/'cagr_top10_comparison.png','Figure 11. Leading schemes by calculated three-year CAGR.',max_h=170)
    r.image(CHARTS/'sharpe_top10.png','Figure 12. Leading schemes by historical Sharpe ratio.',max_h=170)
    r.table(['Metric','Method / key result'],[
        ('Daily returns','NAV(t) / NAV(t-1) - 1; 45,960 valid observations.'),
        ('CAGR','(Ending NAV / Starting NAV)^(1/years) - 1. Highest 3-year: 35.11%.'),
        ('Sharpe / Sortino','6.5% annual risk-free proxy; daily excess return and volatility; Sortino uses negative-return-day standard deviation.'),
        ('Alpha / beta','OLS on aligned daily Nifty 100 returns. Annualised intercept = daily intercept x 252.'),
        ('Maximum drawdown','Minimum NAV / running peak - 1; full-history worst: -52.57%.')],[104,CW-104],size=8.2)
    r.end('Day 4 CAGR, Sharpe, Sortino, alpha/beta and maximum drawdown reports.')

    r.start('Composite scorecard and benchmarks','Fund performance analysis')
    r.image(CHARTS/'fund_scorecard_top10.png','Figure 13. Composite scores of the ten highest-ranked schemes.',max_h=190)
    r.table(['3-year CAGR','Sharpe','Alpha','Expense (inverse)','DD severity (inverse)'],[['30%','25%','20%','15%','10%']],size=8.7)
    r.image(CHARTS/'benchmark_chart.png','Figure 14. Base-100 growth comparison of five selected funds versus Nifty 50 and Nifty 100.',max_h=207)
    r.para('The weighted rank scorecard ranges from 0 to 100; historical rank is not a future return forecast. Mirae Asset Large Cap Fund - Regular - Growth led the scorecard (85.90). Tracking error is the sample standard deviation of aligned active daily returns times sqrt(252).',size=9.8,leading=13.5)
    r.end('fund_scorecard.csv; tracking_error.csv; benchmark comparison chart.')

    r.start('Advanced analytics and risk','Risk and investor behaviour')
    r.image(CHARTS/'rolling_sharpe_chart.png','Figure 15. Rolling Sharpe for five selected funds (90 return observations; no risk-free subtraction per assignment).',max_h=156)
    r.image(CHARTS/'sector_hhi_chart.png','Figure 16. Normalised equity-sector HHI by fund (0 to 1 scale).',max_h=150)
    r.table(['Analysis','Observed result'],[
        ('95% daily VaR/CVaR','SBI Small Cap Direct VaR -2.6859%; ABSL Small Cap Regular CVaR -3.2459% (signed returns).'),
        ('Investor cohorts','2024: 4,803 investors, avg SIP INR 10,996.89. 2025: 197, avg SIP INR 13,505.21.'),
        ('SIP continuity','1,332 of 1,362 eligible investors flagged by mean gap >35 days; flag is not proof of churn.'),
        ('Rule-based ranking','Top 3 historical Sharpe ratios within each exact Low, Moderate or High risk grade.'),
        ('Sector concentration','Mean HHI 0.2029; highest Axis Bluechip Regular 0.2968; lowest UTI Mid Cap 0.1241.')],[117,CW-117],size=8.3)
    r.end('var_cvar_report.csv; cohort_analysis.csv; sip_continuity.csv; sector_hhi.csv; recommender.py.')

    r.start('Industry Overview','Power BI dashboard | Page 1')
    r.image(SHOTS/SCREEN_FILES[0],'Figure 17. Industry Overview, captured from the project Power BI dashboard.',max_h=355)
    r.section('Purpose and interpretation')
    r.para('The first page presents the reporting-period indicators for assets under management, SIP inflows, folios and scheme counts. Trend and fund-house charts show the size and development of the observed mutual fund market.')
    r.table(['Dashboard indicator','Scope / value'],[
        ('SIP inflow','INR 31,002 crore; December 2025'),('Total folios','26.12 crore; December 2025'),('AUM and scheme count','Calculated from the ten available fund houses; not a nationwide total'),('Industry context','Assignment reference: INR 81 lakh crore AUM and 1,908 schemes; separate from sample coverage')],[145,CW-145])
    r.note('The sample-level AUM and scheme count must not be presented as official industry-wide totals.')
    r.end('dashboard/screenshots/01_industry_overview.png; cleaned AUM, SIP and folio datasets.')

    r.start('Fund Performance','Power BI dashboard | Page 2')
    r.image(SHOTS/SCREEN_FILES[1],'Figure 18. Fund Performance dashboard screenshot.',max_h=355)
    r.section('Purpose and interpretation')
    r.bullets(['The scatter chart compares calculated three-year CAGR against annualised volatility, with scheme-level AUM as bubble size.','The sortable scorecard supports historical comparisons of rank, returns, risk measures, expenses and composite score.','The selected-fund NAV comparison rebases the series for a relative comparison against Nifty 100.','Fund selection and fund-table drill-through lead to a more detailed NAV view.'])
    r.para('A scorecard is a transparent comparison aid, not a personalised suitability assessment. Additional assignment slicers (fund house, category and plan) are not independently confirmed in the available completion evidence.')
    r.end('dashboard/screenshots/02_fund_performance.png; fund_scorecard.csv; Day 4 reports.')

    r.start('Investor Analytics','Power BI dashboard | Page 3')
    r.image(SHOTS/SCREEN_FILES[2],'Figure 19. Investor Analytics dashboard screenshot.',max_h=355)
    r.section('Purpose and interpretation')
    r.para('The implemented page summarises investor demographics, city-tier distribution and geographic SIP activity. It provides an overview of sample characteristics and helps identify areas with higher reported activity.')
    r.section('Scope of the implemented page')
    r.para('The available state-wise chart covers SIP amounts rather than all transaction types. Demographic distributions are retained in the implemented dashboard. The requested transaction-type split, average SIP by age, monthly transaction volume and state/age/city-tier slicers were not confirmed as implemented; they remain differences from the assignment specification.')
    r.note('Sample-level distributions and transaction-level measures have different denominators; interpret the chart labels accordingly.')
    r.end('dashboard/screenshots/03_investor_analytics.png; sample transaction and demographic reports.')

    r.start('SIP & Market Trends','Power BI dashboard | Page 4')
    r.image(SHOTS/SCREEN_FILES[3],'Figure 20. SIP & Market Trends dashboard screenshot.',max_h=355)
    r.section('Purpose and interpretation')
    r.bullets(['The combined chart displays SIP inflows and Nifty 50 on separate scales over time.','The category inflow matrix compares monthly values by category using colour intensity.','A top-five category bar chart highlights FY 2024-25 net inflows.','The SIP account growth indicator summarises the displayed year-over-year measure.'])
    r.para('Co-movement between SIP inflows and an index does not establish a causal relationship. Different units require separate chart axes; year-over-year account growth must compare like reporting periods.')
    r.end('dashboard/screenshots/04_sip_market_trends.png; monthly SIP and category inflow datasets.')

    r.start('Recommendations','Evidence-based next actions')
    r.para('The findings suggest opportunities for improving analytical decision support. The proposals below are intended for project stakeholders and educational analysis, not as instructions to invest in individual securities or funds.')
    r.table(['Observation','Recommended action'],[
        ('Scheme risk differs sharply across categories','Compare risk within relevant fund categories using volatility, historical VaR, CVaR and drawdown.'),
        ('Composite scores use historical data','Present the constituent measures and weight assumptions alongside any ranking; conduct sensitivity and out-of-sample tests.'),
        ('Banking is the largest recorded sector','Monitor per-fund sector allocations and normalised HHI for changes in concentration over time.'),
        ('Most eligible SIP investors were flagged','Validate transaction dates, mandate schedules and investor-level contribution patterns before interpreting continuity flags.'),
        ('2025 cohort is much smaller','Use comparable observation windows and normalise totals before comparing investment behaviour.'),
        ('Dashboard AUM coverage is limited','Label sample metrics explicitly; add independently verified industry-wide series when available.')],[176,CW-176])
    r.section('Recommendation model')
    r.para('The academic recommender filters on exact Low, Moderate and High risk grades, then returns up to three funds ordered by historical Sharpe ratio. It excludes unmatched grades and is not a comprehensive suitability model. The script should not be used as personalised financial advice.')
    r.end('Day 3-6 analytical results and methodological observations.')

    r.start('Limitations and conclusion','Final assessment')
    r.section('Limitations')
    r.bullets([
        'Five-year CAGR cannot be calculated from the available 4.4 years of NAV history. Supplied five-year values are not independently calculated.',
        'The sample comprises 40 schemes and ten fund houses. Industry totals in the assignment and sampled aggregates differ.',
        'The 5,000-investor transaction dataset is an assignment sample; unequal cohort observation windows and the gap-based SIP rule limit behavioural inference.',
        'Historical Sharpe, Sortino, VaR and CVaR depend on the selected period and assumptions. Historical losses are not a bound on future losses.',
        'Nifty 100 OLS is a common comparison, not necessarily the appropriate benchmark for every equity or debt scheme. Raw-return intercepts are not CAPM excess-return alpha.',
        'The scorecard weighting is judgment-based, and top-fund benchmark comparison is selected retrospectively. Portfolio concentration is a single recorded snapshot.',
        'The investor dashboard differs from parts of the assigned visual specification, as documented on page 17; dashboard deployment is optional and is not asserted here.'])
    r.section('Conclusion')
    r.para('The project combines data ingestion, validation, SQL, EDA, calculated fund metrics, visual reporting and advanced risk analytics in a consistent capstone workflow. Its strongest contribution is the explicit connection between documented data, reproducible calculations and interpreted visual evidence, with limitations made visible rather than concealed.')
    r.section('Project references')
    r.note('Bluestock Fintech Mutual Fund Analytics Capstone assignment; EDA_Analysis.ipynb; EDA_Findings.ipynb; Performance_Analytics.ipynb; Advanced_Analytics.ipynb; processed CSVs and analytical reports; Power BI dashboard and screenshots.')
    r.end()
    assert r.page==20, f'Unexpected page count: {r.page}'
    r.c.save()


def main():
    """Validate inputs and publish only a successfully completed PDF."""
    preflight()
    tmp = OUTPUT.with_name('.Final_Report.building.pdf')
    try:
        build(tmp)
        tmp.replace(OUTPUT)
    finally:
        if tmp.exists():
            tmp.unlink()
    print('\nFINAL PROJECT REPORT GENERATED SUCCESSFULLY!')
    print(f'File: {OUTPUT}')
    print('Pages: 20')
    print(f'File size: {OUTPUT.stat().st_size / (1024*1024):.2f} MB')


if __name__ == '__main__':
    main()
