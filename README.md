# Web Content Text Analysis Pipeline

A comprehensive Python-based text analysis tool that extracts content from web URLs and performs detailed sentiment analysis, readability metrics, and linguistic feature extraction.

## 🚀 Quick Start

```bash
# Install dependencies
pip install -r requirements.txt

# Run the complete pipeline
python Final.py
```

## 📋 Table of Contents

- [Overview](#overview)
- [Features](#features)
- [Project Structure](#project-structure)
- [Installation](#installation)
- [Usage](#usage)
- [Input/Output](#inputoutput)
- [Configuration](#configuration)
- [Troubleshooting](#troubleshooting)
- [Contributing](#contributing)

## 🎯 Overview

This project provides an end-to-end solution for web content analysis:

1. **Web Content Extraction**: Extracts clean, hierarchical content from web pages
2. **Text Analysis**: Performs comprehensive sentiment analysis and readability metrics
3. **Automated Pipeline**: Single command execution with detailed logging

## ✨ Features

### Web Content Extraction
- Intelligent content extraction from web pages
- Hierarchical content organization (headings, paragraphs, lists)
- Navigation and advertisement filtering
- Robust error handling and retry mechanisms
- Rate limiting to respect server resources
- Detailed extraction logging

### Text Analysis Metrics
- **Sentiment Analysis**: Positive/negative scores, polarity, subjectivity
- **Readability Metrics**: FOG Index, average sentence length, complex word analysis
- **Linguistic Features**: Syllable counting, personal pronoun detection
- **Word Analysis**: Word count, average word length, stopword filtering

### Supported Analysis Metrics
- Positive Score
- Negative Score  
- Polarity Score
- Subjectivity Score
- Average Sentence Length
- Percentage of Complex Words
- FOG Index
- Complex Word Count
- Word Count
- Syllable Per Word
- Personal Pronouns Count
- Average Word Length

## 📁 Project Structure

```
├── Final.py                    # Main pipeline orchestrator
├── Code/
│   ├── extract.py             # Web content extraction module
│   └── analyze.py             # Text analysis module
├── Docs/
│   ├── Input.xlsx             # Input URLs (URL_ID, URL columns required)
│   ├── Objective.docx         # Project objectives documentation
│   ├── Output Data Structure.xlsx  # Expected output format
│   └── Text Analysis.docx     # Analysis methodology documentation
├── MasterDictionary/
│   ├── positive-words.txt     # Positive sentiment words dictionary
│   └── negative-words.txt     # Negative sentiment words dictionary
├── StopWords/
│   ├── StopWords_Auditor.txt      # Auditor-specific stopwords
│   ├── StopWords_Currencies.txt   # Currency-related stopwords
│   ├── StopWords_DatesandNumbers.txt  # Date and number stopwords
│   ├── StopWords_Generic.txt      # General stopwords
│   ├── StopWords_GenericLong.txt  # Extended general stopwords
│   ├── StopWords_Geographic.txt   # Geographic stopwords
│   └── StopWords_Names.txt        # Name-based stopwords
├── extracted_texts/           # Generated: Extracted web content (*.txt files)
├── output/                    # Generated: Analysis results
│   ├── final_output.csv       # CSV format results
│   └── final_output.xlsx      # Excel format results
├── logs/                      # Generated: Extraction logs
│   └── extraction_log.csv     # Detailed extraction status log
├── requirements.txt           # Python dependencies
└── README.md                  # This file
```

## 🛠 Installation

### Prerequisites
- Python 3.7 or higher
- Internet connection (for web content extraction)

### Step 1: Clone/Download Project
```bash
# If using git
git clone <repository-url>
cd <project-directory>

# Or download and extract the project files
```

### Step 2: Install Dependencies
```bash
pip install -r requirements.txt
```

### Step 3: Verify Installation
```bash
python -c "import requests, pandas, nltk, bs4; print('All dependencies installed successfully!')"
```

## 🚀 Usage

### Method 1: Complete Pipeline (Recommended)
Run the entire pipeline with a single command:
```bash
python Final.py
```

This will:
1. Extract content from all URLs in `Docs/Input.xlsx`
2. Perform text analysis on extracted content
3. Generate results in `output/` directory
4. Create detailed logs in `logs/` directory

### Method 2: Individual Modules

#### Extract Web Content Only
```bash
python Code/extract.py
```

#### Analyze Existing Text Files Only
```bash
python Code/analyze.py
```

### Command Line Options
The scripts use default file paths but can be modified by editing the script parameters:

```python
# In extract.py
extractor = WebContentExtractor(
    input_file="Docs/Input.xlsx",      # Input Excel file
    output_dir="extracted_texts",       # Output directory for text files
    log_dir="logs"                     # Log directory
)

# In analyze.py  
analyzer = TextAnalyzer(
    input_file="Docs/Input.xlsx",      # Input Excel file
    extracted_texts_dir="extracted_texts",  # Text files directory
    output_dir="output"                # Analysis results directory
)
```

## 📊 Input/Output

### Input Requirements

#### Input Excel File (`Docs/Input.xlsx`)
Must contain these columns:
- `URL_ID`: Unique identifier for each URL
- `URL`: Complete web URL to analyze

Example:
```
URL_ID | URL
-------|------------------------------------------
1      | https://example.com/article1
2      | https://example.com/article2
3      | https://example.com/article3
```

### Output Files

#### Extracted Content (`extracted_texts/`)
- Individual `.txt` files for each URL
- Filename format: `{URL_ID}.txt`
- Hierarchical markdown-style content with titles and sections

#### Analysis Results (`output/`)
- `final_output.csv`: Complete analysis results in CSV format
- `final_output.xlsx`: Complete analysis results in Excel format

#### Extraction Logs (`logs/`)
- `extraction_log.csv`: Detailed extraction status for each URL
- Columns: URL_ID, URL, status, file_path

### Output Data Structure
Each analyzed URL produces these metrics:
```
URL_ID, URL, POSITIVE SCORE, NEGATIVE SCORE, POLARITY SCORE, 
SUBJECTIVITY SCORE, AVG SENTENCE LENGTH, PERCENTAGE OF COMPLEX WORDS,
FOG INDEX, AVG NUMBER OF WORDS PER SENTENCE, COMPLEX WORD COUNT,
WORD COUNT, SYLLABLE PER WORD, PERSONAL PRONOUNS, AVG WORD LENGTH
```

## ⚙️ Configuration

### Customizing Dictionaries
- **Positive Words**: Edit `MasterDictionary/positive-words.txt`
- **Negative Words**: Edit `MasterDictionary/negative-words.txt`
- **Stop Words**: Modify files in `StopWords/` directory

### Extraction Settings
Modify these constants in `Code/extract.py`:
```python
# Request timeout (seconds)
timeout=30

# Rate limiting delay (seconds)
time.sleep(1)

# User agent string
DEFAULT_HEADERS = {
    'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36'
}
```

### Analysis Settings
Modify these parameters in `Code/analyze.py`:
```python
# Complex word threshold (syllables)
def _is_complex_word(self, word: str) -> bool:
    return self._count_syllables(word) > 2

# Personal pronoun patterns
pattern = r'\b(I|we|my|ours|us)\b'
```

## 🔧 Troubleshooting

### Common Issues

#### 1. Import Errors
```bash
# Error: ModuleNotFoundError
pip install -r requirements.txt

# For NLTK data issues
python -c "import nltk; nltk.download('punkt')"
```

#### 2. Web Extraction Failures
- Check internet connection
- Verify URLs are accessible
- Some sites may block automated requests
- Check `logs/extraction_log.csv` for specific error details

#### 3. File Permission Errors
```bash
# On Windows
# Run command prompt as administrator

# On Unix/Linux/Mac
chmod +w extracted_texts/ output/ logs/
```

#### 4. Memory Issues with Large Files
- Process URLs in smaller batches
- Increase system memory
- Check for very large web pages in extraction logs

#### 5. Encoding Issues
The scripts handle multiple encodings automatically:
- UTF-8 (primary)
- Latin-1, ISO-8859-1, CP1252 (fallbacks)
- Error handling for corrupted files

### Performance Optimization

#### For Large URL Lists
1. **Batch Processing**: Split input file into smaller chunks
2. **Parallel Processing**: Modify scripts to use multiprocessing
3. **Resume Capability**: Check existing files before re-extraction

#### Memory Management
```python
# Process files individually instead of loading all at once
# Current implementation already optimized for memory efficiency
```

### Debugging

#### Enable Verbose Logging
Add debug prints in the scripts:
```python
# In extract.py
print(f"Processing URL: {url}")
print(f"Content length: {len(html_content)}")

# In analyze.py  
print(f"Word count: {total_words}")
print(f"Positive words found: {positive_score}")
```

#### Check Intermediate Files
1. Verify `extracted_texts/` contains `.txt` files
2. Check `logs/extraction_log.csv` for extraction status
3. Examine sample `.txt` files for content quality

## 🤝 Contributing

### Development Setup
1. Fork the repository
2. Create a virtual environment
3. Install dependencies: `pip install -r requirements.txt`
4. Make changes and test thoroughly
5. Submit pull request

### Code Style
- Follow PEP 8 guidelines
- Add docstrings to functions
- Include error handling
- Write descriptive variable names

### Testing
```bash
# Test with small sample
# Create test_input.xlsx with 2-3 URLs
# Run pipeline and verify outputs
```

## 📝 License

This project is provided as-is for educational and research purposes.

## 📞 Support

For issues and questions:
1. Check the troubleshooting section above
2. Examine log files for error details
3. Verify input file format matches requirements
4. Test with a small sample of URLs first

---

**Happy Analyzing! 🎉**