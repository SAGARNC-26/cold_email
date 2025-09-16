
import pandas as pd
import chromadb
import uuid


class Portfolio:
    def __init__(self, file_path="app/resource/my_portfolio.csv"):
        self.file_path = file_path
        self.data = pd.read_csv(file_path)
        self.chroma_client = chromadb.PersistentClient('vectorstore')
        self.collection = self.chroma_client.get_or_create_collection(name="portfolio")

    def load_portfolio(self):
        if not self.collection.count():
            for _, row in self.data.iterrows():
                self.collection.add(documents=row["Techstack"],
                                    metadatas={"links": row["Links"]},
                                    ids=[str(uuid.uuid4())])

    def query_links(self, skills):
        """
        Queries the vector store for relevant portfolio links based on skills.

        Returns:
            A flat list of unique link strings.
        """
        if not skills:
            return []

        # Ensure skills is a list of strings for the query_texts parameter
        if isinstance(skills, str):
            skills = [skills]
        elif not isinstance(skills, list):
            # If skills is neither a string nor a list, convert it to a string and then a list
            skills = [str(skills)]

        results = self.collection.query(query_texts=skills, n_results=2)

        # The query returns a nested list of metadata dictionaries.
        # This code flattens the list and extracts the link from each dictionary.
        metadatas = results.get('metadatas', [[]])
        links = []
        if metadatas:
            for meta_list in metadatas:
                for meta_dict in meta_list:
                    if 'links' in meta_dict:
                        links.append(meta_dict['links'])

        # Return only unique links
        return list(set(links))