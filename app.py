import streamlit as st
import pandas as pd
from main import match, ROOT
st.set_page_config(page_title='Duplicate Listing Finder',layout='wide')
st.title('Duplicate Listing Finder')
upload=st.file_uploader('Upload listings CSV',type='csv')
df=match(pd.read_csv(upload if upload else ROOT/'data/listings.csv'))
sizes=df.groupby('group_id').size()
a,b,c=st.columns(3)
a.metric('Listings',len(df)); b.metric('Estimated products',len(sizes)); c.metric('Duplicate groups',int((sizes>1).sum()))
choice=st.selectbox('Inspect product group',sizes.index)
st.dataframe(df.loc[df.group_id==choice,['id','title','details','price','confidence']],use_container_width=True)
st.download_button('Download groups.csv',df[['id','group_id']].to_csv(index=False),'groups.csv','text/csv')
st.caption('Confidence is text similarity, not a calibrated probability. Singletons have no match score.')
