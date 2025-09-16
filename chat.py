
import os
import json
import re # Import re for regex
from dotenv import load_dotenv
import google.generativeai as genai
from google.generativeai.types import HarmCategory, HarmBlockThreshold

load_dotenv()
genai.configure(api_key=os.getenv("GEMINI_API_KEY"))

class Chain:
    def __init__(self):
        self.model = genai.GenerativeModel(
            model_name="gemini-1.5-flash",
            generation_config={"temperature": 0},
            safety_settings={
                HarmCategory.HARM_CATEGORY_HARASSMENT: HarmBlockThreshold.BLOCK_NONE,
                HarmCategory.HARM_CATEGORY_HATE_SPEECH: HarmBlockThreshold.BLOCK_NONE,
                HarmCategory.HARM_CATEGORY_SEXUALLY_EXPLICIT: HarmBlockThreshold.BLOCK_NONE,
                HarmCategory.HARM_CATEGORY_DANGEROUS_CONTENT: HarmBlockThreshold.BLOCK_NONE,
            }
        )

    def extract_jobs(self, cleaned_text):
        prompt = f"""
        ### SCRAPED TEXT FROM WEBSITE:
        {cleaned_text}

        ### INSTRUCTION:
        The scraped text is from the career's page of a website.
        Your job is to extract the job postings and return them in JSON format containing the following keys: `role`, `experience`, `skills`, and `description`.
        If there are multiple job postings, return a JSON array of job objects.
        Only return the valid JSON.
        ### VALID JSON (NO PREAMBLE):
        """
        response = self.model.generate_content(prompt)
        response_text = response.text

        # Attempt to find and extract the JSON part from the response
        # This regex looks for content starting with '[' or '{' and ending with ']' or '}'
        match = re.search(r'(\[.*\]|\{.*\})', response_text, re.DOTALL)
        if match:
            json_string = match.group(1)
        else:
            json_string = response_text # Fallback if no clear JSON structure is found

        try:
            # Attempt to load as a list first, then as a single object
            parsed_json = json.loads(json_string)
            return parsed_json
        except json.JSONDecodeError as e:
            # Log the problematic response text for debugging
            print(f"JSON Decode Error: {e}")
            print(f"Problematic response text: {json_string}")
            raise ValueError("Unable to parse jobs. Response was not valid JSON.")

    def write_mail(self, job, links):
        prompt = f"""
        ### JOB DESCRIPTION:
        {job}

        ### INSTRUCTION:
        You are Mohan, a business development executive at AtliQ. AtliQ is an AI & Software Consulting company dedicated to facilitating
        the seamless integration of business processes through automated tools. 
        Over our experience, we have empowered numerous enterprises with tailored solutions, fostering scalability, 
        process optimization, cost reduction, and heightened overall efficiency. 
        Your job is to write a cold email to the client regarding the job mentioned above describing the capability of AtliQ 
        in fulfilling their needs.
        Also add the most relevant ones from the following links to showcase Atliq's portfolio: {links}
        Remember you are Mohan, BDE at AtliQ. 
        Do not provide a preamble.
        ### EMAIL (NO PREAMBLE):
        """
        response = self.model.generate_content(prompt)
        return response.text