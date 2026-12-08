import pandas as pd
import streamlit as st

from model import analyze, train

st.set_page_config(page_title="Cynbit Inquiry Desk", page_icon="📨")


@st.cache_resource
def get_model():
    return train()


model = get_model()

st.title("📨 Cynbit Inquiry Desk")
st.caption("Sorts incoming client messages (English or Hinglish) to the right team, "
           "flags urgency and budget, and drafts a first reply.")

tab_single, tab_bulk = st.tabs(["Single message", "Bulk (CSV)"])

with tab_single:
    examples = [
        "",
        "bhaiya meri saree shop ke liye website chahiye, budget 15k hai, jaldi chahiye",
        "google pe hamara hotel nahi dikhta, competitors upar aate hain",
        "we get 300 whatsapp queries a day, can AI reply to the common ones?",
        "our app is crashing since yesterday, please fix urgently",
    ]
    pick = st.selectbox("Try an example (or type your own below)", examples)
    text = st.text_area("Client message", value=pick, height=110)

    if st.button("Analyze", type="primary") and text.strip():
        r = analyze(model, text)
        c1, c2, c3 = st.columns(3)
        c1.metric("Route to", r["team"])
        c2.metric("Urgency", r["urgency"])
        c3.metric("Budget", f"₹{r['budget']:,}" if r["budget"] else "Not mentioned")

        if r["needs_human"]:
            st.warning(f"Low confidence ({r['confidence']:.0%}). Better if a person checks this one.")
        else:
            st.success(f"Confidence: {r['confidence']:.0%}")

        if r["urgency_words"]:
            st.write("Urgency words found:", ", ".join(r["urgency_words"]))

        st.write("Top guesses:")
        st.bar_chart(pd.DataFrame(r["top3"], columns=["service", "probability"]).set_index("service"))

        st.text_area("Suggested first reply (edit before sending)", r["reply"], height=100)

with tab_bulk:
    st.write("Upload a CSV with a column named `text`.")
    file = st.file_uploader("CSV file", type="csv")
    if file:
        df = pd.read_csv(file)
        if "text" not in df.columns:
            st.error("No `text` column found.")
        else:
            rows = [analyze(model, t) for t in df["text"].astype(str)]
            df["team"] = [r["team"] for r in rows]
            df["urgency"] = [r["urgency"] for r in rows]
            df["budget"] = [r["budget"] for r in rows]
            df["confidence"] = [round(r["confidence"], 2) for r in rows]
            df = df.sort_values(["urgency", "confidence"], ascending=[True, False])
            st.dataframe(df, use_container_width=True)
            st.download_button("Download results", df.to_csv(index=False), "routed_inquiries.csv")
