"""Conservative product matching using normalized attributes and text similarity."""
import re
from pathlib import Path
import pandas as pd
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
ROOT=Path(__file__).resolve().parent

def normalize(row):
    s=(row.title+' '+row.details).lower()
    s=re.sub(r'\b'+re.escape(row.brand.lower())+r'a?\b','',s)
    s=re.sub(r'original|sealed pack|100% genuine|latest 2026 model|best price|fast delivery|with 1 year warranty|bill \+ warranty|asli product, sealed',' ',s)
    s=re.sub(r'certified renewed|refurbished|renewed',' refurbished ',s)
    s=re.sub(r'combo set of 2|pack of 2',' packtwo ',s)
    s=re.sub(r'\b(midnight black|matte black)\b','black',s)
    s=re.sub(r'\b(ocean blue|sky blue|light blue)\b','blue',s)
    s=re.sub(r'\bmint green\b','green',s)
    s=re.sub(r'(\d+)\s*(watt|w)\b',r'\1w',s)
    s=re.sub(r'(\d+(?:\.\d+)?)\s*(gb|mah|ml|mm|l)\b',r'\1\2',s)
    s=re.sub(r'smartphoen','smartphone',s)
    s=re.sub(r'earbudss','earbuds',s)
    s=re.sub(r'botle','bottle',s)
    s=re.sub(r'\bshoes\b','shoe',s)
    s=re.sub(r'\b(ram|storage|size)\b',' ',s)
    s=re.sub(r'[^a-z0-9.]+',' ',s)
    return ' '.join(sorted(s.split()))

def signature(s):
    # Numbers, variants, colors, condition and pack size are hard constraints.
    tokens=s.split()
    critical=set('pro max lite slim steel black white blue green grey graphite silver lavender red navy olive maroon teal pink gold indigo double king refurbished packtwo'.split())
    return tuple(sorted(t for t in tokens if any(c.isdigit() for c in t) or t in critical))

def match(df):
    df=df.fillna('').copy()
    df['normalized']=df.apply(normalize,axis=1)
    df['signature']=df.normalized.map(signature)
    df['group_id']=''; df['confidence']=0.0
    counter=0
    for _, block in df.groupby(['brand','category'],sort=True):
        ids=list(block.index)
        matrix=TfidfVectorizer(analyzer='char',ngram_range=(2,4)).fit_transform(block.normalized)
        sim=cosine_similarity(matrix)
        groups=[]
        for i, idx in enumerate(ids):
            candidates=[]
            for group in groups:
                if all(df.at[idx,'signature']==df.at[ids[j],'signature'] for j in group):
                    score=min(float(sim[i,j]) for j in group)
                    if score>=0.78: candidates.append((score,group))
            if candidates: max(candidates,key=lambda x:x[0])[1].append(i)
            else: groups.append([i])
        for group in groups:
            counter+=1
            for i in group:
                df.at[ids[i],'group_id']=f'G-{counter:03d}'
                df.at[ids[i],'confidence']=round(min(float(sim[i,j]) for j in group if j!=i),3) if len(group)>1 else float('nan')
    return df

def main():
    df=match(pd.read_csv(ROOT/'data/listings.csv'))
    out=ROOT/'outputs'; out.mkdir(exist_ok=True)
    df[['id','group_id']].to_csv(out/'groups.csv',index=False)
    df.drop(columns=['signature']).to_csv(out/'matching_report.csv',index=False)
    sizes=df.groupby('group_id').size()
    print(f'Listings: {len(df)}\nDistinct products (estimated): {len(sizes)}\nDuplicate groups: {(sizes>1).sum()}\nSingletons: {(sizes==1).sum()}\nMean matched similarity: {df.confidence.mean():.3f}')
if __name__=='__main__': main()
