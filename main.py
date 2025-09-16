
import streamlit as st
from chat import Chain
from portfolio import Portfolio
from utils import clean_text


def create_streamlit_app(llm, portfolio, clean_text_func):
    """
    Sets up and runs the Streamlit web application.
    """
    st.title("📧 Cold Mail Generator")

    uploaded_file = st.file_uploader("Upload job description file (.txt or .html)", type=["txt", "html"])
    submit_button = st.button("Generate Cold Email")

    if submit_button and uploaded_file:
        try:
            raw_text = uploaded_file.read().decode("utf-8")
            data = clean_text_func(raw_text)

            portfolio.load_portfolio()
            jobs_output = llm.extract_jobs(data)

            # The LLM might return a single dict or a list of dicts.
            # We ensure 'jobs' is always a list to handle both cases.
            jobs = []
            if isinstance(jobs_output, dict):
                jobs = [jobs_output]  # If it's a single dictionary, wrap it in a list
            elif isinstance(jobs_output, list):
                jobs = jobs_output  # If it's already a list, use it directly

            if not jobs:
                st.warning("No job postings could be extracted from the provided file.")
                return

            st.markdown("---")
            for job in jobs:
                with st.spinner(f"Generating email for the {job.get('role', 'N/A')} role..."):
                    skills = job.get('skills', [])
                    links = portfolio.query_links(skills)
                    email = llm.write_mail(job, links)

                    st.subheader(f"Generated Email for: {job.get('role', 'Unknown Role')}")
                    st.code(email, language='markdown')
                    st.markdown("---")

        except Exception as e:
            st.error(f"An error occurred: {e}")


if __name__ == "__main__":
    st.set_page_config(layout="wide", page_title="Cold Email Generator", page_icon="📧")
    chain = Chain()
    portfolio = Portfolio()
    create_streamlit_app(chain, portfolio, clean_text)