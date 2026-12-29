"""Original static architecture diagrams; not screenshots."""
from pathlib import Path
import matplotlib.pyplot as plt
from matplotlib.patches import FancyBboxPatch, FancyArrowPatch
ROOT=Path(__file__).resolve().parents[1]
BG='#071525';P='#10243A';B='#25465E';C='#22D3EE';T='#F1F5F9';M='#9DB1C4';G='#2DD4BF';A='#FBBF24'
def base(title,sub):
    fig,ax=plt.subplots(figsize=(16,9),dpi=120,facecolor=BG);ax.set(xlim=(0,16),ylim=(0,9));ax.axis('off');ax.text(.55,8.35,title,color=T,fontsize=28,fontweight='bold');ax.text(.55,7.96,sub,color=M,fontsize=13);return fig,ax
def box(ax,x,y,w,h,title,body,color=C):
    ax.add_patch(FancyBboxPatch((x,y),w,h,boxstyle='round,pad=.07,rounding_size=.14',fc=P,ec=B,lw=1.1))
    ax.plot([x+.18,x+.75],[y+h-.10,y+h-.10],lw=2.7,color=color)
    ax.text(x+.20,y+h-.34,title,fontsize=14,fontweight='bold',color=color,va='top')
    ax.text(x+.20,y+h-.72,body,fontsize=11.1,color=T,va='top',linespacing=1.6)
def arr(ax,a,b,color=M):
    ax.add_patch(FancyArrowPatch(a,b,arrowstyle='-|>',mutation_scale=16,lw=1.8,color=color,alpha=.8,connectionstyle='arc3,rad=0'))
fig,ax=base('AeroMetrics — local-first architecture','Public evidence and synthetic demo inputs remain isolated at their original grain.')
box(ax,.55,5.64,3.4,1.70,'PUBLIC INPUT','BTS national passengers\n48 months · 2022–2025',G)
box(ax,.55,3.55,3.4,1.70,'SIMULATED INPUT','Flight legs and traffic cells\nSeeded 2023–2025 demo',A)
box(ax,.55,1.46,3.4,1.70,'OPTIONAL INPUT','User-exported BTS CSVs\nOn-time and T-100',C)
box(ax,4.65,5.64,3.30,1.70,'DEMAND FORECAST','Seasonal model + holdout\nPublic national series',G)
box(ax,4.65,3.55,3.30,1.70,'DATA PIPELINE','Normalization + SQL stars\nIndependent quality gates',C)
box(ax,4.65,1.46,3.30,1.70,'PREDICTIVE MODELS','Delay classifier + scenarios\nChronological held-out test',A)
box(ax,8.65,3.55,3.1,3.70,'CURATED MODEL','20 fact/dimension tables\n48 single-direction links\nSQLite business views\nSource hashes & metrics\nSeparate evidence flags',C)
box(ax,12.45,5.64,3.05,1.70,'POWER BI KIT','TMDL + 101 DAX\n12 layout specifications',C)
box(ax,12.45,3.55,3.05,1.70,'DESKTOP GATE','Native PBIP/PBIX and\nvisual verification pending',A)
box(ax,12.45,1.46,3.05,1.70,'OFFLINE PREVIEW','12 analytics pages\nInteractive local controls',G)
for y in [6.48,4.39]:arr(ax,(4.0,y),(4.59,y),G if y>6 else M)
arr(ax,(4.0,2.31),(4.59,3.75),C)
arr(ax,(8.0,6.48),(8.6,6.48),G);arr(ax,(8.0,4.39),(8.6,4.39));arr(ax,(6.3,3.48),(6.3,3.20),A);arr(ax,(8.0,2.3),(9.3,3.48),A)
arr(ax,(11.8,6.48),(12.39,6.48));arr(ax,(11.8,3.65),(12.39,2.61),G);arr(ax,(14.0,5.57),(14.0,5.33),A)
ax.text(.55,.62,'Ayush Bhushan   |   Power BI authoring kit  •  Python  •  SQLite  •  scikit-learn',fontsize=12,color=M)
fig.savefig(ROOT/'docs/architecture.png',facecolor=BG,bbox_inches='tight',pad_inches=.17);plt.close(fig)
fig,ax=base('Semantic model — fact constellation','Illustrative grouped schema. Exact 48 relationships and column keys are in powerbi/model-spec.json.')
box(ax,.55,4.48,4.0,2.80,'CONFORMED DIMENSIONS','DimMonth · DimDate\nDimAirline · DimRoute\nOrigin / Destination airport\nDimAircraft · DimAircraftType',C)
box(ax,.55,1.48,4.0,2.40,'SPECIALIZED DIMENSIONS','DimDelayCause\nDimScenario\nOnly one-way dimension → fact',C)
box(ax,5.15,4.48,5.18,2.80,'OPERATIONS & CUSTOMER','FactFlights · FactDelayCause\nFactTraffic · FactCustomer\nFactDelayRisk (held-out test)\nSIMULATED in default demo',A)
box(ax,5.15,1.48,5.18,2.40,'ROUTE SCENARIOS','FactEconomics · FactFare\nBaseline / Growth / Fuel stress\nSeparate monthly scenario grain',A)
box(ax,10.95,4.48,4.50,2.80,'PUBLIC NATIONAL','FactNationalPassenger\nFactDemandForecast\nMonth only · national totals\nPUBLIC / DERIVED',G)
box(ax,10.95,1.48,4.50,2.40,'DISCONNECTED EVALUATION','DelayCalibration\nStatic probability bins\nNo fact-to-fact relationship',M)
arr(ax,(4.62,6.0),(5.08,6.0));arr(ax,(4.62,2.7),(5.08,2.7));arr(ax,(4.62,5.0),(5.08,3.7));arr(ax,(4.62,3.9),(5.08,4.6));ax.text(10.78,7.50,'Only month filter is shared with national scope',fontsize=10.2,color=G,ha='center')
ax.text(.55,.61,'Date filters daily facts only  ·  Month filters month-keyed facts  ·  Airline/route cannot imply national attribution',fontsize=11.8,color=M)
fig.savefig(ROOT/'docs/model-diagram.png',facecolor=BG,bbox_inches='tight',pad_inches=.17);plt.close(fig)
