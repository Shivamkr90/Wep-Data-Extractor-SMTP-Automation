import os
from dotenv import load_dotenv

import requests 
import pandas as pd 
import json
import re
import smtplib
from email.mime.text import MIMEText 
from email.mime.multipart import MIMEMultipart
from email.mime.base import MIMEBase
from email import encoders

load_dotenv()


def generate_filename (query):
    return re.sub(r'\w+', '_', query) + ".csv"

def fetch_search_results(keyword):
    titles, links = [], []
    search_sites = ["techcrunch.com", "wired.com"]
    
    #Load Google Custom Search credentials from enviroment variables
    api_key = os.getenv("GOOGLE_API_KEY") 
    custom_search_engine_id = os.getenv("CUSTOM_SEARCH_ENGINE_ID")

    for site in search_sites:
        search_query=f"{keyword} site:{site}"
        api_url = f"https://www.googleapis.com/customsearch/v1?key={api_key}&cx={custom_search_engine_id}&q={search_query}"
        response = requests.get(api_url)

        if response.status_code != 200:
            print (f"error fetching data: {response.status_code}")
            print(response.text)
            continue

        data = response.json()
        if "items" not in data:
            print (f"No results found for {site}.")
            continue
        
        for item in data["items"]:
            titles.append(item["title"])
            links.append(item["link"])

            
        return titles, links
    

def save_results_to_csv(titles, links, filename):
        df = pd.DataFrame({"Title": titles, "Link": links})
        df.to_csv(filename, index=False)


def send_email (sender_email, sender_password, recipient_email, subject, body, attachment_path):
            msg = MIMEMultipart()
            msg['From'] = sender_email
            msg['To'] = recipient_email
            msg['Subject'] = subject

            # Email body
            msg.attach (MIMEText (body, 'plain'))

            with open(attachment_path, 'rb') as attachment:
                part = MIMEBase('application', 'octet-stream')
                part.set_payload (attachment.read())
                encoders.encode_base64 (part)
                part.add_header('Content-Disposition', f'attachment; filename={attachment_path}')
                msg.attach (part)

                # Send email
                with smtplib.SMTP('smtp.gmail.com', 587) as server:
                    server.starttls()
                    server.login(sender_email, sender_password)
                    server.send_message(msg)

                    print("Email sent successfully!")


if __name__ == "__main__":

    print("welcome to Hakeveda's Digital assistant!")


    keyword = input("Enter the keyword to serch: ")
    recipient_email = input("Enter recipient email: ")

    #Load sender email & Google App password from enviroment
    sender_email = os.getenv("EMAIL_ADDRESS")
    sender_password = os.getenv("EMAIL_APP_PASSWORD")


    titles, links = fetch_search_results(keyword)

    if titles:
        filename = generate_filename(keyword)

        save_results_to_csv(titles, links, filename)

        subject = f"Search Results for {keyword}"
        body = f"Please find the search results for '{keyword}' attached."

        send_email(
            sender_email,
            sender_password,
            recipient_email,
            subject,
            body,
            filename
    )
    else:
        print("No search results found.")
 