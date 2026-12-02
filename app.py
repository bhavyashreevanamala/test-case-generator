import sqlite3
import uuid

import pandas as pd
import streamlit as st
from pydantic import ValidationError

import database
from agent import generate
from models import Case, Suite

st.set_page_config(page_title="Test Case Generator", layout="wide")
st.title("AI Test Case Generator Agent")
st.write("Turn a feature requirement into manual test cases. Review each case before using it.")

def open_review(requirement, plan, cases):
    st.session_state.review = requirement, plan, cases
    st.session_state.editor_id = uuid.uuid4().hex

with st.sidebar:
    st.header("Local model")
    model = st.text_input("Installed Ollama model", "llama3.2:3b")
    st.header("History")
    try:
        entries = database.history()
        if entries:
            selected = st.selectbox("Saved reviews", entries,
                                    format_func=lambda row: f"#{row[0]} · {row[1][:45]} · {row[2]} UTC")
            if st.button("Open saved review"):
                open_review(*database.load(selected[0]))
        else:
            st.caption("Saved reviews will appear here.")
    except sqlite3.Error:
        st.error("Could not read history. Check that the project folder is writable.")

with st.form("generate"):
    requirement = st.text_area("Software requirement", placeholder="Describe a feature and its expected behavior.")
    submitted = st.form_submit_button("Generate Test Cases")
if submitted:
    try:
        with st.spinner("Reading the requirement and writing cases…"):
            plan, suite = generate(requirement.strip(), model.strip())
        open_review(requirement.strip(), plan.model_dump(), suite.model_dump()["cases"])
    except ValueError as error:
        st.error(str(error))

if "review" in st.session_state:
    original, plan, cases = st.session_state.review
    st.subheader(plan["feature"])
    st.write(original)
    for label, key in [("Conditions", "conditions"), ("Scenario types", "categories"), ("Assumptions", "assumptions")]:
        st.write(f"**{label}**", " · ".join(plan[key]) or "None listed")
    st.caption("Double-click a cell to edit it. Select a row on the left and use the table’s delete control to remove it.")
    edited = st.data_editor(pd.DataFrame(cases, columns=list(Case.model_fields)), num_rows="dynamic",
                            key=st.session_state.editor_id, hide_index=True,
                            column_config={
                                "priority": st.column_config.SelectboxColumn(options=["High", "Medium", "Low"]),
                                "category": st.column_config.SelectboxColumn(options=["Positive", "Negative", "Edge"])})
    try:
        checked = Suite(cases=edited.fillna("").to_dict("records")).model_dump()["cases"]
    except ValidationError as error:
        issue = error.errors()[0]
        st.warning(f"Check {'.'.join(map(str, issue['loc'])) or 'the table'}: {issue['msg']}")
        st.stop()
    if not checked:
        st.info("Add a case to save or export this review.")
        st.stop()
    if st.button("Save reviewed copy"):
        try:
            number = database.save(original, plan, checked)
            st.session_state.notice = f"Saved review #{number}."
            st.rerun()
        except sqlite3.Error:
            st.error("Could not save the review. Check folder permissions.")
    if "notice" in st.session_state:
        st.success(st.session_state.pop("notice"))
    csv = pd.DataFrame(checked).to_csv(index=False).encode("utf-8-sig")
    st.download_button("Download CSV", csv, "test_cases.csv", "text/csv")
