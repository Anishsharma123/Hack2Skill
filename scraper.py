import requests
from bs4 import BeautifulSoup
import pandas as pd
import time

# Headers to avoid blocking
headers = {
    "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
}

# Base URL
base_url = "https://www.ambitionbox.com/list-of-companies?page={}"

# Store all company data
companies_data = []

# Loop through first 5 pages
for page in range(1, 6):

    print(f"\nScraping Page {page}...")

    # Get listing page
    response = requests.get(base_url.format(page), headers=headers)

    if response.status_code != 200:
        print("Failed to fetch listing page")
        continue

    soup = BeautifulSoup(response.text, "lxml")

    # Find all company cards
    company_cards = soup.find_all("div", class_="companyCardWrapper")

    print(f"Found {len(company_cards)} companies")

    # Loop through each company
    for company in company_cards:

        try:
            # Company Name
            name_tag = company.find("h2")

            if not name_tag:
                continue

            company_name = name_tag.text.strip()

            # Company Link
            link_tag = company.find("a", href=True)

            if not link_tag:
                continue

            company_link = link_tag["href"]

            # Fix full URL issue
            if not company_link.startswith("http"):
                company_link = "https://www.ambitionbox.com" + company_link

            print(f"Visiting: {company_name}")

            # Visit company profile page
            detail_response = requests.get(company_link, headers=headers)

            if detail_response.status_code != 200:
                print("Failed to fetch company page")
                continue

            detail_soup = BeautifulSoup(detail_response.text, "lxml")

            # Overall Rating
            overall_rating = "N/A"

            rating_tag = detail_soup.find("span", class_="rating")

            if rating_tag:
                overall_rating = rating_tag.text.strip()

            # Total Reviews
            total_reviews = "N/A"

            reviews_tag = detail_soup.find(
                string=lambda text: text and "Reviews" in text
            )

            if reviews_tag:
                total_reviews = reviews_tag.strip()

            # Industry
            industry = "N/A"

            industry_tag = detail_soup.find("a")

            if industry_tag:
                industry = industry_tag.text.strip()

            # Description
            description = "N/A"

            desc_tag = detail_soup.find("p")

            if desc_tag:
                description = desc_tag.text.strip()

            # Save data
            companies_data.append({
                "Company Name": company_name,
                "Profile URL": company_link,
                "Overall Rating": overall_rating,
                "Total Reviews": total_reviews,
                "Industry": industry,
                "Description": description
            })

            print("Data Added Successfully")

            # Delay
            time.sleep(2)

        except Exception as e:
            print("Error:", e)

# Create DataFrame
df = pd.DataFrame(companies_data)

# Save CSV
df.to_csv("ambitionbox_companies.csv", index=False)

print("\nCSV Saved Successfully!")

# Print first few rows
print(df.head())