from selenium import webdriver
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from webdriver_manager.chrome import ChromeDriverManager
from bs4 import BeautifulSoup
import time
import json
from typing import List, Dict
from datetime import datetime
import logging

# Setup logging
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

class JobScraper:
    """Base class for job scrapers"""
    
    def __init__(self, headless: bool = True):
        self.headless = headless
        self.driver = None
        self._setup_driver()
    
    def _setup_driver(self):
        """Setup Selenium WebDriver"""
        try:
            chrome_options = Options()
            if self.headless:
                chrome_options.add_argument('--headless=new')  # Use new headless mode
            chrome_options.add_argument('--no-sandbox')
            chrome_options.add_argument('--disable-dev-shm-usage')
            chrome_options.add_argument('--disable-blink-features=AutomationControlled')
            chrome_options.add_argument('--disable-gpu')
            chrome_options.add_argument('--window-size=1920,1080')
            chrome_options.add_argument('--user-agent=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36')
            chrome_options.add_experimental_option("excludeSwitches", ["enable-automation", "enable-logging"])
            chrome_options.add_experimental_option('useAutomationExtension', False)
            chrome_options.add_experimental_option("detach", True)
            
            service = Service(ChromeDriverManager().install())
            self.driver = webdriver.Chrome(service=service, options=chrome_options)
            
            # Execute stealth scripts to avoid detection
            self.driver.execute_script("Object.defineProperty(navigator, 'webdriver', {get: () => undefined})")
            self.driver.execute_script("window.navigator.chrome = {runtime: {}}")
            logger.info("WebDriver initialized successfully")
        except Exception as e:
            logger.error(f"Error setting up WebDriver: {e}")
            raise
    
    def close(self):
        """Close the WebDriver"""
        if self.driver:
            self.driver.quit()
    
    def scrape(self, query: str, location: str = "", max_results: int = 20) -> List[Dict]:
        """Override this method in subclasses"""
        raise NotImplementedError

class NaukriScraper(JobScraper):
    """Scraper for Naukri.com using Selenium"""
    
    def scrape(self, query: str, location: str = "", max_results: int = 20) -> List[Dict]:
        jobs = []
        try:
            # Build Naukri search URL
            search_url = f"https://www.naukri.com/{query.replace(' ', '-')}-jobs"
            if location:
                search_url += f"-in-{location.replace(' ', '-')}"
            
            logger.info(f"Scraping Naukri: {search_url}")
            self.driver.get(search_url)
            
            # Wait for page to load
            time.sleep(5)
            
            # Scroll to load more jobs
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight/2);")
            time.sleep(2)
            self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
            time.sleep(3)
            
            # Get page source and parse
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            
            # Try multiple selectors for Naukri job cards
            job_cards = []
            
            # Selector 1: article with class jobTuple
            job_cards = soup.find_all('article', class_='jobTuple')
            
            # Selector 2: div with class jobTuple
            if not job_cards:
                job_cards = soup.find_all('div', class_='jobTuple')
            
            # Selector 3: div with data-job-id
            if not job_cards:
                job_cards = soup.find_all('div', {'data-job-id': True})
            
            # Selector 4: Generic job listing divs
            if not job_cards:
                job_cards = soup.find_all('div', class_='row')[:max_results]
            
            logger.info(f"Found {len(job_cards)} job cards on Naukri")
            
            for card in job_cards[:max_results]:
                try:
                    job = self._parse_naukri_job(card)
                    if job and job.get('title') and job.get('title') != "Job Title":
                        jobs.append(job)
                except Exception as e:
                    logger.error(f"Error parsing Naukri job: {e}")
                    continue
            
            logger.info(f"Successfully scraped {len(jobs)} jobs from Naukri")
            
        except Exception as e:
            logger.error(f"Error scraping Naukri: {e}")
        
        return jobs
    
    def _parse_naukri_job(self, card) -> Dict:
        """Parse a single Naukri job card"""
        try:
            # Title - try multiple selectors
            title = "Job Title"
            title_selectors = [
                ('a', {'class': 'title'}),
                ('a', {'title': True}),
                ('span', {'class': 'jobTitle'}),
                ('h2', {'class': 'jobTitle'}),
                ('a', {'class': 'title fw500 ellipsis'})
            ]
            for tag, attrs in title_selectors:
                elem = card.find(tag, attrs)
                if elem:
                    title = elem.get_text(strip=True)
                    break
            
            # Company
            company = "Company"
            company_selectors = [
                ('a', {'class': 'compName'}),
                ('span', {'class': 'compName'}),
                ('div', {'class': 'companyInfo'}),
                ('a', {'class': 'compName fw500'})
            ]
            for tag, attrs in company_selectors:
                elem = card.find(tag, attrs)
                if elem:
                    company = elem.get_text(strip=True)
                    break
            
            # Location
            location = "Location"
            location_selectors = [
                ('span', {'class': 'locWdth'}),
                ('li', {'class': 'location'}),
                ('div', {'class': 'location'}),
                ('span', {'class': 'locWdth fleft'})
            ]
            for tag, attrs in location_selectors:
                elem = card.find(tag, attrs)
                if elem:
                    location = elem.get_text(strip=True)
                    break
            
            # Salary
            salary = "Not disclosed"
            salary_selectors = [
                ('span', {'class': 'salary'}),
                ('li', {'class': 'salary'}),
                ('div', {'class': 'salary'}),
                ('span', {'class': 'sal-wrap'})
            ]
            for tag, attrs in salary_selectors:
                elem = card.find(tag, attrs)
                if elem:
                    salary = elem.get_text(strip=True)
                    break
            
            # Experience
            experience = "Not specified"
            exp_selectors = [
                ('span', {'class': 'expwdth'}),
                ('li', {'class': 'experience'}),
                ('div', {'class': 'experience'}),
                ('span', {'class': 'expwdth fleft'})
            ]
            for tag, attrs in exp_selectors:
                elem = card.find(tag, attrs)
                if elem:
                    experience = elem.get_text(strip=True)
                    break
            
            # Link
            link = "#"
            link_elem = card.find('a', href=True)
            if link_elem:
                link = link_elem.get('href', '#')
                if link and not link.startswith('http'):
                    link = f"https://www.naukri.com{link}"
            
            # Description
            description = f"Great opportunity for {title} at {company}"
            desc_selectors = [
                ('div', {'class': 'job-description'}),
                ('span', {'class': 'job-desc'}),
                ('div', {'class': 'jobTupleHeader'}),
                ('ul', {'class': 'tags-gt'})
            ]
            for tag, attrs in desc_selectors:
                elem = card.find(tag, attrs)
                if elem:
                    description = elem.get_text(strip=True)
                    break
            
            # Job ID
            job_id = card.get('data-job-id', None)
            if not job_id and link_elem:
                job_id = link_elem.get('data-job-id', None)
            
            return {
                'job_id': job_id,
                'title': title,
                'company': company,
                'location': location,
                'salary': salary,
                'experience': experience,
                'description': description[:500] if len(description) > 500 else description,
                'link': link,
                'source': 'Naukri',
                'scraped_at': datetime.now().isoformat()
            }
        except Exception as e:
            logger.error(f"Error in _parse_naukri_job: {e}")
            return None

class LinkedInScraper(JobScraper):
    """Scraper for LinkedIn Jobs using Selenium"""
    
    def scrape(self, query: str, location: str = "", max_results: int = 20) -> List[Dict]:
        jobs = []
        try:
            # Build LinkedIn search URL
            search_url = f"https://www.linkedin.com/jobs/search/?keywords={query.replace(' ', '%20')}"
            if location:
                search_url += f"&location={location.replace(' ', '%20')}"
            
            logger.info(f"Scraping LinkedIn: {search_url}")
            self.driver.get(search_url)
            
            # Wait for page to load - LinkedIn may show login prompt
            time.sleep(8)
            
            # Try to scroll to load more jobs
            try:
                for i in range(3):
                    self.driver.execute_script("window.scrollTo(0, document.body.scrollHeight);")
                    time.sleep(3)
            except:
                pass
            
            # Get page source and parse
            soup = BeautifulSoup(self.driver.page_source, 'html.parser')
            
            # Find job listings - LinkedIn uses multiple possible selectors
            job_cards = []
            
            # Try different selectors for LinkedIn job cards
            selectors = [
                ('li', {'class': 'jobs-search-results__list-item'}),
                ('div', {'class': 'job-search-card'}),
                ('div', {'class': 'base-card'}),
                ('div', {'data-job-id': True}),
                ('div', {'class': 'job-card-container'}),
                ('article', {'class': 'job-search-card'}),
            ]
            
            for tag, attrs in selectors:
                found = soup.find_all(tag, attrs)
                if found:
                    job_cards = found
                    logger.info(f"Found {len(job_cards)} job cards using selector: {tag} with {attrs}")
                    break
            
            # If still no cards, try finding any div with job-related classes
            if not job_cards:
                all_divs = soup.find_all('div', class_=lambda x: x and ('job' in x.lower() or 'card' in x.lower()))
                job_cards = all_divs[:max_results * 2]  # Get more to filter
            
            logger.info(f"Found {len(job_cards)} potential job cards on LinkedIn")
            
            for card in job_cards[:max_results * 2]:  # Check more cards
                try:
                    job = self._parse_linkedin_job(card)
                    if job and job.get('title') and job.get('title') != "Job Title" and job.get('title') != "":
                        # Check if we already have this job (avoid duplicates)
                        if not any(j.get('link') == job.get('link') for j in jobs):
                            jobs.append(job)
                            if len(jobs) >= max_results:
                                break
                except Exception as e:
                    logger.debug(f"Error parsing LinkedIn job card: {e}")
                    continue
            
            logger.info(f"Successfully scraped {len(jobs)} jobs from LinkedIn")
            
        except Exception as e:
            logger.error(f"Error scraping LinkedIn: {e}")
        
        return jobs
    
    def _parse_linkedin_job(self, card) -> Dict:
        """Parse a single LinkedIn job card with updated selectors"""
        try:
            # Title - try multiple selectors
            title = ""
            title_selectors = [
                ('a', {'class': 'base-card__full-link'}),
                ('h3', {'class': 'base-search-card__title'}),
                ('h3', {'class': 'job-search-card__title'}),
                ('a', {'class': 'job-card-list__title'}),
                ('span', {'class': 'job-card-list__title'}),
                ('h4', {'class': 'base-search-card__title'}),
                ('a', {'data-tracking-control-name': lambda x: x and 'job' in x.lower()}),
            ]
            
            for tag, attrs in title_selectors:
                elem = card.find(tag, attrs)
                if elem:
                    title = elem.get_text(strip=True)
                    if title:
                        break
            
            # If still no title, try finding any heading or link with text
            if not title:
                title_elem = card.find('a', href=lambda x: x and '/jobs/view/' in x) or \
                            card.find('h3') or card.find('h4') or card.find('h2')
                if title_elem:
                    title = title_elem.get_text(strip=True)
            
            # Company - try multiple selectors
            company = ""
            company_selectors = [
                ('h4', {'class': 'base-search-card__subtitle'}),
                ('a', {'class': 'job-card-container__company-name'}),
                ('span', {'class': 'job-search-card__subtitle-link'}),
                ('h4', {'class': 'job-search-card__subtitle'}),
                ('a', {'class': 'base-card__full-link', 'href': lambda x: x and '/company/' in x}),
            ]
            
            for tag, attrs in company_selectors:
                elem = card.find(tag, attrs)
                if elem:
                    company = elem.get_text(strip=True)
                    if company:
                        break
            
            # Location - try multiple selectors
            location = ""
            location_selectors = [
                ('span', {'class': 'job-search-card__location'}),
                ('span', {'class': 'base-search-card__metadata'}),
                ('li', {'class': 'job-search-card__location'}),
                ('div', {'class': 'job-search-card__location'}),
            ]
            
            for tag, attrs in location_selectors:
                elem = card.find(tag, attrs)
                if elem:
                    location = elem.get_text(strip=True)
                    if location:
                        break
            
            # Link - find job link
            link = ""
            link_elem = card.find('a', href=lambda x: x and '/jobs/view/' in x) or \
                       card.find('a', {'class': 'base-card__full-link'}) or \
                       card.find('a', href=True)
            
            if link_elem:
                link = link_elem.get('href', '')
                if link and not link.startswith('http'):
                    link = f"https://www.linkedin.com{link}"
            
            # If we don't have essential info, return None
            if not title or not link:
                return None
            
            # Description (LinkedIn doesn't show full description in list view)
            description = f"Great opportunity for {title} at {company} on LinkedIn"
            desc_elem = card.find('p', class_=lambda x: x and 'description' in x.lower()) or \
                       card.find('div', class_=lambda x: x and 'description' in x.lower())
            if desc_elem:
                description = desc_elem.get_text(strip=True)[:500]
            
            return {
                'title': title,
                'company': company or "Company not specified",
                'location': location or "Location not specified",
                'salary': 'Not disclosed',
                'experience': 'Not specified',
                'description': description,
                'link': link,
                'source': 'LinkedIn',
                'scraped_at': datetime.now().isoformat()
            }
        except Exception as e:
            logger.debug(f"Error in _parse_linkedin_job: {e}")
            return None

def scrape_jobs(query: str, location: str = "", max_results: int = 20) -> List[Dict]:
    """Scrape jobs from multiple portals"""
    all_jobs = []
    scrapers = []
    
    try:
        # Scrape from Naukri
        logger.info("Starting Naukri scraper...")
        naukri_scraper = NaukriScraper(headless=True)
        scrapers.append(naukri_scraper)
        naukri_jobs = naukri_scraper.scrape(query, location, max_results)
        all_jobs.extend(naukri_jobs)
        logger.info(f"Got {len(naukri_jobs)} jobs from Naukri")
        
        # Scrape from LinkedIn
        logger.info("Starting LinkedIn scraper...")
        linkedin_scraper = LinkedInScraper(headless=True)
        scrapers.append(linkedin_scraper)
        linkedin_jobs = linkedin_scraper.scrape(query, location, max_results)
        all_jobs.extend(linkedin_jobs)
        logger.info(f"Got {len(linkedin_jobs)} jobs from LinkedIn")
        
    except Exception as e:
        logger.error(f"Error in scrape_jobs: {e}")
    finally:
        # Close all scrapers
        for scraper in scrapers:
            try:
                scraper.close()
            except:
                pass
    
    logger.info(f"Total jobs scraped: {len(all_jobs)}")
    return all_jobs

if __name__ == "__main__":
    # Test the scrapers
    jobs = scrape_jobs("Python Developer", "Bangalore", 5)
    print(f"Found {len(jobs)} jobs")
    for job in jobs:
        print(f"\n{job['title']} at {job['company']} - {job['source']}")

