import streamlit as st
import pandas as pd
import numpy as np

# ----------------------------
# Functions for scoring
# ----------------------------
def calculate_bmi(height_cm, weight_kg):
    height_m = height_cm / 100
    return weight_kg / (height_m ** 2)

def bmi_scoring(bmi):
    scores = {"陰虚証": 0, "血虚証": 0, "痰湿証": 0, "脾陽虚証": 0, "湿熱証": 0}
    if bmi < 18.5:
        scores["陰虚証"] += 1
        scores["血虚証"] += 1
    elif 25 <= bmi < 30:
        scores["痰湿証"] += 1
        scores["脾陽虚証"] += 1
    elif bmi >= 30:
        scores["痰湿証"] += 2
        scores["湿熱証"] += 1
    return scores

def load_questions(csv_path):
    return pd.read_csv(csv_path)

def apply_question_scores(answers_df):
    scores = {}
    for _, row in answers_df.iterrows():
        for pattern in row['証'].split(','):
            pattern = pattern.strip()
            scores[pattern] = scores.get(pattern, 0) + row['スコア']
    return scores

def merge_scores(*score_dicts):
    merged = {}
    for d in score_dicts:
        for k, v in d.items():
            merged[k] = merged.get(k, 0) + v
    return merged

def load_reference(csv_path):
    return pd.read_csv(csv_path).set_index("証")

# ----------------------------
# Streamlit App
# ----------------------------
st.title("漢方診断アプリ（中医学弁証法）")

st.header("基礎情報の入力")
gender = st.selectbox("性別", ["男性", "女性"])
age = st.number_input("年齢", min_value=0, max_value=120)
height = st.number_input("身長 (cm)", min_value=100, max_value=250)
weight = st.number_input("体重 (kg)", min_value=30, max_value=200)

st.header("質問に回答")
question_file = "questions_sample.csv"
reference_file = "sho_reference_with_meridians.csv"

questions_df = load_questions(question_file)
reference_df = load_reference(reference_file)

responses = []
for i, row in questions_df.iterrows():
    answer = st.radio(row['質問'], ["なし", "ややある", "強くある"], index=0, key=i)
    score = {"なし": 0, "ややある": 1, "強くある": 2}[answer]
    responses.append({"証": row['証'], "スコア": score})

answer_df = pd.DataFrame(responses)

if st.button("診断実行"):
    bmi = calculate_bmi(height, weight)
    bmi_scores = bmi_scoring(bmi)
    question_scores = apply_question_scores(answer_df)
    final_scores = merge_scores(bmi_scores, question_scores)

    sorted_scores = sorted(final_scores.items(), key=lambda x: x[1], reverse=True)
    top_5 = sorted_scores[:5]

    st.subheader("推定された弁証（上位5つ）")
    for i, (sho, score) in enumerate(top_5, 1):
        st.write(f"{i}. {sho}（スコア: {score}）")

    selected_sho = st.selectbox("この中から最終的な弁証を選んでください", [s[0] for s in top_5])

    st.markdown("---")
    st.subheader("診断結果")
    st.write(f"選択された証: **{selected_sho}**")

    if selected_sho in reference_df.index:
        row = reference_df.loc[selected_sho]
        st.markdown("### 推奨情報")
        st.write(f"- 推奨漢方薬: {row['推奨漢方薬']}")
        st.write(f"- 経絡: {row['経絡']}")
        st.write(f"- 参考文献: [{row['参考文献リンク']}]({row['参考文献リンク']})")

        if "説明" in row:
            st.markdown("### 証の説明")
            st.write(row["説明"])
    else:
        st.write("この証に関する詳細データは未登録です。")
