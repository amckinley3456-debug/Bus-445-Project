import pandas as pd
import streamlit as st
results=pd.read_csv("results.csv")
links=pd.read_csv("links.csv")
st.title("Mapping AI-Skill Co-Occurrence in Job Postings")
col1,col2,col3=st.columns(3)
col1.metric("skills",len(results))
col2.metric("links",len(links))
col3.metric("clusters",results["cluster"].nunique())
st.header("skill lookup")
skill=st.selectbox("type or pick a skill", results["skill"])
row=results[results["skill"]==skill].iloc[0]
st.write("cluster:", row["cluster"], "Postings:", row["postings"])
mine=links[(links["source"]==skill) | (links["target"]==skill)].copy()
mine["skill"]=mine["source"].where(mine["target"]==skill,mine["target"])
mine=mine.sort_values("weight",ascending=False).head(10)
st.dataframe(mine[["skill","weight","lift"]],hide_index=True)
st.header("Top 15 Skills")
metric=st.selectbox("rank by",["eigenvector","between","degree","postings"])
top=results.sort_values(metric,ascending=False).head(15)
st.bar_chart(top.set_index("skill")[metric])
st.header("clusters")
for c in sorted(results["cluster"].unique()):
    members=results[results["cluster"]==c].sort_values("postings",ascending=False)
    st.write("cluster",c,":",",".join(members["skill"].head(10)))
    
    
         
