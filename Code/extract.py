#!/usr/bin/env python3
"""
Enhanced Web Content Extraction Script

Extracts hierarchical content from web pages with improved error handling,
retry logic, and connection management.

Requirements: requests, beautifulsoup4, pandas, openpyxl
"""

import csv
import time
import random
from pathlib import Path
from typing import Dict, Optional, Tuple
from urllib.parse import urlparse

import pandas as pd
import requests
from bs4 import BeautifulSoup, Comment
from requests.adapters import HTTPAdapter
from urllib3.util.retry import Retry


class WebContentExtractor:
    """Extract web content from URLs in hierarchical format with enhanced error handling."""
    
    # Class constants
    DEFAULT_HEADERS = {
        'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36',
        'Accept': 'text/html,application/xhtml+xml,application/xml;q=0.9,image/webp,image/apng,*/*;q=0.8',
        'Accept-Language': 'en-US,en;q=0.9',
        'Accept-Encoding': 'gzip, deflate, br',
        'Connection': 'keep-alive',
        'Upgrade-Insecure-Requests': '1',
        'Sec-Fetch-Dest': 'document',
        'Sec-Fetch-Mode': 'navigate',
        'Sec-Fetch-Site': 'none',
        'Cache-Control': 'max-age=0'
    }
    
    UNWANTED_TAGS = ['script', 'style', 'noscript', 'iframe', 'svg', 'link', 'meta']
    
    NAV_SELECTORS = [
        'nav', 'header', 'footer', 'aside', '.navigation', '.nav', 
        '.menu', '.sidebar', '.widget', '.advertisement', '.ads',
        '.social-share', '.comments', '.breadcrumb', '.pagination'
    ]
    
    MAIN_CONTENT_SELECTORS = [
        'article', '.entry-content', '.post-content', 
        '.content', 'main', '[role="main"]'
    ]
    
    TITLE_SELECTORS = [
        'header.td-post-title h1.entry-title',
        '.td-post-title .entry-title',
        'h1.entry-title',
        '.entry-title',
        'h1.post-title',
        '.post-title',
        'article h1',
        '.content h1',
        'main h1',
        'h1',
        'title'
    ]
    
    HEADING_LEVELS = {'h1': 1, 'h2': 2, 'h3': 3, 'h4': 4, 'h5': 5, 'h6': 6}
    
    def __init__(self, input_file: str = "Docs/Input.xlsx", 
                 output_dir: str = "extracted_texts", 
                 log_dir: str = "logs",
                 max_retries: int = 3,
                 retry_delay: Tuple[float, float] = (1.0, 3.0)):
        self.input_file = Path(input_file)
        self.output_dir = Path(output_dir)
        self.log_dir = Path(log_dir)
        self.log_file = self.log_dir / "extraction_log.csv"
        self.max_retries = max_retries
        self.retry_delay = retry_delay
        
        self.session = self._setup_session()
        self._setup_directories()
        self._initialize_log()
    
    def _setup_session(self) -> requests.Session:
        """Setup HTTP session with retry strategy and connection pooling."""
        session = requests.Session()
        
        # Configure retry strategy with compatibility for different urllib3 versions
        try:
            # Try newer urllib3 version first
            retry_strategy = Retry(
                total=self.max_retries,
                status_forcelist=[429, 500, 502, 503, 504],
                allowed_methods=["HEAD", "GET", "OPTIONS"],
                backoff_factor=1
            )
        except TypeError:
            # Fallback for older urllib3 versions
            retry_strategy = Retry(
                total=self.max_retries,
                status_forcelist=[429, 500, 502, 503, 504],
                method_whitelist=["HEAD", "GET", "OPTIONS"],
                backoff_factor=1
            )
        
        adapter = HTTPAdapter(
            max_retries=retry_strategy,
            pool_connections=10,
            pool_maxsize=10
        )
        
        session.mount("http://", adapter)
        session.mount("https://", adapter)
        session.headers.update(self.DEFAULT_HEADERS)
        
        return session
    
    def _setup_directories(self) -> None:
        """Create necessary directories."""
        self.output_dir.mkdir(exist_ok=True)
        self.log_dir.mkdir(exist_ok=True)
    
    def _initialize_log(self) -> None:
        """Initialize log file with headers."""
        if not self.log_file.exists():
            with open(self.log_file, 'w', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow(['URL_ID', 'URL', 'status', 'file_path', 'attempts', 'error_message'])
    
    def _get_random_delay(self) -> float:
        """Get random delay between requests to avoid rate limiting."""
        return random.uniform(*self.retry_delay)
    
    def _fetch_webpage(self, url: str) -> Tuple[Optional[str], str, int]:
        """Fetch HTML content from URL with enhanced error handling and retries."""
        attempts = 0
        last_error = ""
        
        for attempt in range(self.max_retries + 1):
            attempts += 1
            try:
                # Add random delay between attempts
                if attempt > 0:
                    delay = self._get_random_delay() * (attempt + 1)
                    print(f"    Retry {attempt} after {delay:.1f}s delay...")
                    time.sleep(delay)
                
                # Set timeout and other connection parameters
                response = self.session.get(
                    url, 
                    timeout=(10, 30),  # (connection, read) timeout
                    allow_redirects=True,
                    stream=False
                )
                response.raise_for_status()
                
                # Check content type
                content_type = response.headers.get('content-type', '').lower()
                if 'text/html' not in content_type:
                    last_error = f"Non-HTML content type: {content_type}"
                    print(f"    Warning: {last_error}")
                    continue
                
                # Handle encoding
                if response.encoding is None:
                    response.encoding = response.apparent_encoding or 'utf-8'
                elif response.encoding.lower() == 'iso-8859-1':
                    response.encoding = response.apparent_encoding or 'utf-8'
                
                # Check if content is actually HTML
                content = response.text
                if not content.strip() or '<html' not in content.lower():
                    last_error = "Empty or invalid HTML content"
                    continue
                
                return content, "", attempts
                
            except requests.exceptions.ConnectionError as e:
                last_error = f"Connection error: {str(e)}"
                print(f"    Connection error (attempt {attempt + 1}): {e}")
            except requests.exceptions.Timeout as e:
                last_error = f"Timeout error: {str(e)}"
                print(f"    Timeout error (attempt {attempt + 1}): {e}")
            except requests.exceptions.HTTPError as e:
                last_error = f"HTTP error: {str(e)}"
                print(f"    HTTP error (attempt {attempt + 1}): {e}")
                # Don't retry for 4xx errors except 429
                if 400 <= response.status_code < 500 and response.status_code != 429:
                    break
            except requests.exceptions.RequestException as e:
                last_error = f"Request error: {str(e)}"
                print(f"    Request error (attempt {attempt + 1}): {e}")
            except Exception as e:
                last_error = f"Unexpected error: {str(e)}"
                print(f"    Unexpected error (attempt {attempt + 1}): {e}")
        
        return None, last_error, attempts
    
    def _clean_soup(self, soup: BeautifulSoup) -> BeautifulSoup:
        """Remove unwanted elements from HTML."""
        # Remove unwanted tags
        for tag in soup(self.UNWANTED_TAGS):
            tag.decompose()
        
        # Remove navigation elements
        for selector in self.NAV_SELECTORS:
            for element in soup.select(selector):
                element.decompose()
        
        # Remove comments
        for comment in soup.find_all(string=lambda text: isinstance(text, Comment)):
            comment.extract()
        
        return soup
    
    def _extract_title(self, soup: BeautifulSoup) -> str:
        """Extract page title using priority selectors."""
        for selector in self.TITLE_SELECTORS:
            try:
                element = soup.select_one(selector)
                if element:
                    title = element.get_text(strip=True)
                    if title and len(title) < 200:
                        return title
            except Exception:
                continue
        
        # Try meta og:title as fallback
        try:
            og_title = soup.find('meta', property='og:title')
            if og_title and og_title.get('content'):
                title = og_title.get('content').strip()
                if title:
                    return title
        except Exception:
            pass
        
        return "No Title Found"
    
    def _find_main_content(self, soup: BeautifulSoup) -> BeautifulSoup:
        """Find main content area or fallback to body."""
        for selector in self.MAIN_CONTENT_SELECTORS:
            try:
                main_content = soup.select_one(selector)
                if main_content:
                    return main_content
            except Exception:
                continue
        
        body = soup.find('body')
        return body if body else soup
    
    def _extract_hierarchical_content(self, soup: BeautifulSoup) -> Dict:
        """Extract content in hierarchical format."""
        try:
            main_content = self._find_main_content(soup)
            elements = main_content.find_all(['h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'p', 'ul', 'ol'])
            
            hierarchy = {'sections': []}
            current_section = None
            
            for element in elements:
                try:
                    text_content = element.get_text(strip=True)
                    if not text_content or len(text_content) > 2000:  # Increased limit
                        continue
                    
                    if element.name in self.HEADING_LEVELS:
                        heading_level = self.HEADING_LEVELS[element.name]
                        
                        if heading_level <= 3:  # Include h3 as well
                            current_section = {
                                'heading': text_content,
                                'level': heading_level,
                                'content': []
                            }
                            hierarchy['sections'].append(current_section)
                    else:
                        if not current_section:
                            current_section = {
                                'heading': 'Content',
                                'level': 1,
                                'content': []
                            }
                            hierarchy['sections'].append(current_section)
                        
                        content = self._process_content_element(element)
                        if content:
                            current_section['content'].append(content)
                except Exception:
                    continue
            
            return hierarchy
        except Exception as e:
            print(f"    Error in hierarchical extraction: {e}")
            return {'sections': []}
    
    def _process_content_element(self, element) -> Optional[str]:
        """Process individual content elements (paragraphs, lists)."""
        try:
            text_content = element.get_text(strip=True)
            
            if element.name == 'p' and len(text_content) > 10:
                return text_content
            elif element.name in ['ul', 'ol']:
                list_items = []
                for li in element.find_all('li'):
                    item_text = li.get_text(strip=True)
                    if item_text and len(item_text) < 500:  # Limit list item length
                        list_items.append(item_text)
                
                if list_items:
                    return '\n'.join(f"• {item}" for item in list_items)
        except Exception:
            pass
        
        return None
    
    def _format_content(self, hierarchy: Dict, title: str) -> str:
        """Format hierarchical content into readable markdown-style text."""
        lines = []
        
        if title != "No Title Found":
            lines.extend([f"# {title}", ""])
        
        for section in hierarchy['sections']:
            try:
                prefix = "#" * min(section['level'], 6)
                lines.extend([f"{prefix} {section['heading']}", ""])
                
                for content in section['content']:
                    if content:
                        lines.extend([content, ""])
            except Exception:
                continue
        
        result = '\n'.join(lines) if lines else "No content found"
        
        # Ensure the content is not too long
        if len(result) > 50000:  # Limit total content length
            result = result[:50000] + "\n\n[Content truncated due to length]"
        
        return result
    
    def _extract_content(self, html: str) -> Tuple[str, str]:
        """Main content extraction pipeline."""
        try:
            soup = BeautifulSoup(html, 'html.parser')
            title = self._extract_title(soup)
            
            # Clean soup after title extraction
            soup = self._clean_soup(soup)
            hierarchy = self._extract_hierarchical_content(soup)
            content = self._format_content(hierarchy, title)
            
            return title, content
            
        except Exception as e:
            print(f"    Error parsing HTML: {e}")
            return "Parse Error", "Could not parse content"
    
    def _generate_filename(self, url_id: str) -> str:
        """Generate safe filename from URL ID."""
        safe_chars = "".join(c for c in str(url_id) if c.isalnum() or c in ('-', '_', '.'))
        return safe_chars if safe_chars else f"content_{abs(hash(str(url_id))) % 10000}"
    
    def _save_content(self, url_id: str, title: str, content: str) -> str:
        """Save extracted content to text file."""
        try:
            filename = f"{self._generate_filename(url_id)}.txt"
            file_path = self.output_dir / filename
            
            with open(file_path, 'w', encoding='utf-8') as f:
                if not content.startswith(f"# {title}"):
                    f.write(f"# {title}\n\n")
                f.write(content)
            return str(file_path)
        except Exception as e:
            print(f"    Error saving file for {url_id}: {e}")
            return ""
    
    def _log_result(self, url_id: str, url: str, status: str, file_path: str, 
                    attempts: int = 1, error_message: str = "") -> None:
        """Log extraction result to CSV with enhanced information."""
        try:
            with open(self.log_file, 'a', newline='', encoding='utf-8') as f:
                writer = csv.writer(f)
                writer.writerow([url_id, url, status, file_path, attempts, error_message])
        except Exception as e:
            print(f"    Error writing to log: {e}")
    
    def _process_single_url(self, url_id: str, url: str) -> bool:
        """Process a single URL and return success status."""
        print(f"Processing: {url_id}")
        
        # Validate URL
        try:
            parsed_url = urlparse(url)
            if not all([parsed_url.scheme, parsed_url.netloc]):
                print(f"  ✗ Invalid URL format")
                self._log_result(url_id, url, "INVALID_URL", "", 1, "Invalid URL format")
                return False
        except Exception as e:
            print(f"  ✗ URL parsing error: {e}")
            self._log_result(url_id, url, "URL_PARSE_ERROR", "", 1, str(e))
            return False
        
        # Fetch webpage
        html_content, error_message, attempts = self._fetch_webpage(url)
        if not html_content:
            print(f"  ✗ Failed to fetch after {attempts} attempts")
            self._log_result(url_id, url, "FETCH_FAIL", "", attempts, error_message)
            return False
        
        # Extract content
        title, content = self._extract_content(html_content)
        if content == "Could not parse content":
            print(f"  ✗ Failed to parse content")
            self._log_result(url_id, url, "PARSE_FAIL", "", attempts, "Content parsing failed")
            return False
        
        # Save content
        file_path = self._save_content(url_id, title, content)
        if file_path:
            print(f"  ✓ Saved to {file_path} (attempts: {attempts})")
            self._log_result(url_id, url, "SUCCESS", file_path, attempts)
            return True
        else:
            print(f"  ✗ Failed to save")
            self._log_result(url_id, url, "SAVE_FAIL", "", attempts, "File save failed")
            return False
    
    def process_urls(self, start_index: int = 0, end_index: Optional[int] = None) -> None:
        """Process URLs from input Excel file with optional range selection."""
        try:
            print(f"Reading URLs from: {self.input_file}")
            df = pd.read_excel(self.input_file)
            
            # Validate required columns
            required_columns = ['URL_ID', 'URL']
            if not all(col in df.columns for col in required_columns):
                raise ValueError(f"Excel must contain columns: {required_columns}")
            
            # Clean data
            df = df.dropna(subset=required_columns)
            
            # Apply range selection
            if end_index is None:
                end_index = len(df)
            df_subset = df.iloc[start_index:end_index]
            
            print(f"Processing URLs {start_index + 1}-{min(end_index, len(df))} of {len(df)} total URLs")
            print(f"Processing {len(df_subset)} URLs with enhanced retry logic")
            
            success_count = 0
            failed_urls = []
            
            for index, row in df_subset.iterrows():
                url_id = str(row['URL_ID'])
                url = str(row['URL']).strip()
                
                print(f"\n[{index - start_index + 1}/{len(df_subset)}] ", end="")
                
                # Rate limiting with random jitter
                if index > start_index:
                    delay = self._get_random_delay()
                    time.sleep(delay)
                
                if self._process_single_url(url_id, url):
                    success_count += 1
                else:
                    failed_urls.append((url_id, url))
            
            print(f"\n{'='*60}")
            print(f"Processing complete!")
            print(f"Success: {success_count}/{len(df_subset)} URLs")
            print(f"Success rate: {success_count/len(df_subset)*100:.1f}%")
            
            if failed_urls:
                print(f"\nFailed URLs ({len(failed_urls)}):")
                for url_id, url in failed_urls[:5]:  # Show first 5 failed URLs
                    print(f"  - {url_id}: {url}")
                if len(failed_urls) > 5:
                    print(f"  ... and {len(failed_urls) - 5} more")
            
            print(f"\nLog file: {self.log_file}")
            
        except FileNotFoundError:
            print(f"Error: Input file '{self.input_file}' not found")
        except Exception as e:
            print(f"Error processing URLs: {e}")
    
    def retry_failed_urls(self) -> None:
        """Retry processing failed URLs from the log file."""
        try:
            if not self.log_file.exists():
                print("No log file found. Run the main extraction first.")
                return
            
            # Read log file and find failed URLs
            df_log = pd.read_csv(self.log_file)
            failed_df = df_log[df_log['status'].isin(['FETCH_FAIL', 'PARSE_FAIL', 'SAVE_FAIL'])]
            
            if failed_df.empty:
                print("No failed URLs found in log file.")
                return
            
            print(f"Retrying {len(failed_df)} failed URLs...")
            
            success_count = 0
            for index, row in failed_df.iterrows():
                url_id = str(row['URL_ID'])
                url = str(row['URL'])
                
                print(f"\n[{index + 1}/{len(failed_df)}] Retrying: {url_id}")
                
                if self._process_single_url(url_id, url):
                    success_count += 1
                
                # Add delay between retries
                time.sleep(self._get_random_delay())
            
            print(f"\n{'='*50}")
            print(f"Retry complete!")
            print(f"Additional successes: {success_count}/{len(failed_df)} URLs")
            
        except Exception as e:
            print(f"Error during retry: {e}")


def main():
    """Run the enhanced web content extractor."""
    print("Enhanced Web Content Extractor")
    print("=" * 60)
    
    # You can customize these parameters
    extractor = WebContentExtractor(
        max_retries=3,
        retry_delay=(1.0, 3.0)  # Random delay between 1-3 seconds
    )
    
    # Process all URLs
    extractor.process_urls()
    


if __name__ == "__main__":
    main()