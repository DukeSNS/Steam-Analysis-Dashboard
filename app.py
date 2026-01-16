# app.py
import streamlit as st
import pandas as pd
import matplotlib.pyplot as plt
import seaborn as sns

st.set_page_config(layout="wide")
st.title("Steam Games Analysis Dashboard")

# load data
df = pd.read_csv("data/steam.csv")

# basic cleanup
df = df.drop_duplicates()
df["price"] = pd.to_numeric(df["price"], errors="coerce")
df["release_date"] = pd.to_datetime(df["release_date"], errors="coerce")
df["total_reviews"] = df["positive_ratings"] + df["negative_ratings"]
df = df[df["total_reviews"] > 0]
df["review_ratio"] = df["positive_ratings"] / df["total_reviews"]
df["free"] = df["price"] == 0
df["release_year"] = df["release_date"].dt.year

# split genres
df["genres_list"] = df["genres"].str.split(";")
df_exploded = df.explode("genres_list")

# --- SIDEBAR FILTERS ---
st.sidebar.header("Filters")

# genre filter
genres = sorted(df_exploded["genres_list"].dropna().unique())
selected_genres = st.sidebar.multiselect("Select Genres", genres)
if selected_genres:
    df_exploded = df_exploded[df_exploded["genres_list"].isin(selected_genres)]

# free/paid filter
free_paid = st.sidebar.radio("Free or Paid?", ["All","Free","Paid"])
if free_paid == "Free":
    df_exploded = df_exploded[df_exploded["price"]==0]
elif free_paid == "Paid":
    df_exploded = df_exploded[df_exploded["price"]>0]

# year filter
min_year = int(df_exploded["release_year"].min())
max_year = int(df_exploded["release_year"].max())
year_range = st.sidebar.slider("Release Year Range", min_year, max_year, (min_year,max_year))
df_exploded = df_exploded[(df_exploded["release_year"] >= year_range[0]) & (df_exploded["release_year"] <= year_range[1])]

# --- MAIN DASHBOARD ---
st.header("Top 10 Games by Review Ratio")
top_ratio = df_exploded.sort_values(by="review_ratio", ascending=False).head(10)
fig, ax = plt.subplots(figsize=(10,6))
sns.barplot(x="review_ratio", y="name", data=top_ratio, palette="viridis", dodge=False)
ax.set_xlabel("Review Ratio")
ax.set_ylabel("Game")
st.pyplot(fig)

st.header("Top 10 Games by Total Reviews")
top_reviews = df_exploded.sort_values(by="total_reviews", ascending=False).head(10)
fig, ax = plt.subplots(figsize=(10,6))
sns.barplot(x="total_reviews", y="name", data=top_reviews, palette="plasma", dodge=False)
ax.set_xlabel("Total Reviews")
ax.set_ylabel("Game")
st.pyplot(fig)

st.header("Review Ratio: Free vs Paid Games")
fig, ax = plt.subplots(figsize=(8,6))
sns.boxplot(x="free", y="review_ratio", data=df_exploded)
ax.set_xticklabels(["Paid","Free"])
ax.set_ylabel("Review Ratio")
st.pyplot(fig)

st.header("Average Review Ratio per Genre (Top 10)")
genre_avg = df_exploded.groupby("genres_list")["review_ratio"].mean().sort_values(ascending=False).head(10)
fig, ax = plt.subplots(figsize=(10,6))
sns.barplot(x=genre_avg.values, y=genre_avg.index, palette="magma")
ax.set_xlabel("Average Review Ratio")
ax.set_ylabel("Genre")
st.pyplot(fig)

st.header("Games Released Per Year")
year_counts = df_exploded.groupby("release_year")["name"].count()
fig, ax = plt.subplots(figsize=(12,6))
year_counts.plot(kind="line", ax=ax)
ax.set_xlabel("Year")
ax.set_ylabel("Number of Games")
st.pyplot(fig)
