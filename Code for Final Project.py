

import pandas as pd
import networkx as nx 
from networkx.algorithms import bipartite 
skills = pd.read_csv("job_skills.csv")
Posts=pd.read_csv("job_postings.csv")
df=skills.merge(Posts,on="job_link")
df=df.drop_duplicates(subset=["company","job_title"])
print("postings:",len(df))
AI={
    "mlops":"mlops", "machine learning":"Machine Learning", "ml":"Machine Learning","neural networks":"Deep Learning","deep learning":"Deep Learning","artificial intelligence":"Artificial Intelligence",
    "ai":"Artificial Intelligence","nlp":"NLP","natural language processing":"NLP","computer vision":"Computer Vision","generative ai":"Generative AI","llms":"Genreative AI",
    "llm":"Generative AI","large language models":"Generative AI","chatgpt":"Generative AI","pytorch":"Pytorch","tensorflow":"TensorFlow","scikit-learn":"scikit-learn","scikitlearn":"scrikit-learn","keras":"Keras","xgbosot":"XGBoost","reinforcement learning":"Reinforcement Learning",
    "predictive modeling":"Predictive Modeling","chatgpt":"Generative AI",
}
Remove=["communication","communication skills","collaboration","problem solving","teamwork","data analysis","data science", "leadership","computer science","computer science","problemsolving","attention to detail"]
def clean(skill):
    skill = skill.strip().lower()
    for key in AI:
        if skill == key:
            return AI[key]
    return skill
def get_skills(text):
    result = set()
    for skill in str(text).split(","):
        skill = clean(skill)
        if skill != "" and skill not in Remove:
            result.add(skill)
    return result
df["skills"] = df["skills"].apply(get_skills)
AI_skills = set(AI.values())
ai = df[df["skills"].apply(lambda s: len(s & AI_skills) > 0)]
n = len(ai)
print("posting with AI skills:", n)
counts = {}
for skill_set in ai["skills"]:
    for skill in skill_set:
        counts[skill] = counts.get(skill, 0) + 1
keep = sorted(skill for skill in counts if counts[skill] >= 30)
B = nx.Graph()
i = 0
for skill_set in ai["skills"]:
    for skill in sorted(skill_set):
        if skill in keep:
            B.add_edge("post" + str(i), skill)
    i = i + 1
projected=bipartite.weighted_projected_graph(B,[s for s in keep if s in B])
G=nx.graph()
for a,b,d in sorted(projected.edges(data=True)):
    shared=d["weight"]
    lift=n*shared/(counts[a]*counts[b])
    if shared>=10 and lift>1:
        G.add_edge(a,b,weight=shared,lift=round(lift,2),distance=1/shared)
        print("skills:",g.number_of_nodes(),"links:",g.number_of_edges())
        degree=nx.degree_centrality(g)
        between=nx.betweenness_centrality(g, weight="distance")
        eigen=nx.eigenvector_centrality(g,weight="weight",max_iter=1000)
cluster=nx.community.louvain_communities(g,weight="weight",seed=42)
modularity=nx.community.modularity(g,cluster,weight="weight")
print("cluster:",len(cluster),"modularity:",round(modularity,2))
cluster_of={}
for number, cluster in enumerate(cluster):
    for skill in cluster: cluster_of[skill]=number+1
results=pd.dataframe({"skill":list(g.nodes())})
results["postings"]=results["skill"].map(counts)
results["degree"]=results["skill"].map(degree).round(3)
results["cluster"]=results["skill"].map(cluster_of)
results["between"]=results["skill"].map(between).round(3)
results["eigenvector"]=results["skill"].map(eigen).round(3)
results=results.sort_values("eigenvector",ascending=False)
results.to_csv("results.csv",index=False)
print(results.head(10))
while True:
    skill = input("\nskill (blank to quit): ").strip()
    if skill == "":
        break
    skill = clean(skill)
    if skill not in G:
        matches = [s for s in G.nodes() if skill.lower() in s.lower()]
        if not matches:
            print("not in the network")
            continue
        skill = matches[0]
    print(skill, "| cluster", cluster_of[skill], "| postings", counts[skill])

    links = sorted(G[skill].items(), key=lambda x: -x[1]["weight"])
    for other, d in links[:10]:
        print("", other, d["weight"], "shared postings, lift", d["lift"])
                                        