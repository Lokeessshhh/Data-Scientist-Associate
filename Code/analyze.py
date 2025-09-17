#!/usr/bin/env python3
"""
Text Analysis Script

Analyzes extracted text files to calculate sentiment scores, readability metrics,
and other linguistic features as specified in the Text Analysis requirements.

Requirements: pandas, openpyxl, nltk
"""

import os
import re
import csv
from pathlib import Path
from typing import Dict, List, Tuple, Set

import pandas as pd
import nltk
from nltk.tokenize import sent_tokenize, word_tokenize

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    print("Downloading NLTK punkt tokenizer...")
    nltk.download('punkt')


class TextAnalyzer:
    """Analyze text files and calculate various linguistic metrics."""
    
    def __init__(self, 
                 input_file: str = "Docs/Input.xlsx",
                 extracted_texts_dir: str = "extracted_texts",
                 output_dir: str = "output"):
        """Initialize the text analyzer with directory paths."""
        self.input_file = Path(input_file)
        self.extracted_texts_dir = Path(extracted_texts_dir)
        self.output_dir = Path(output_dir)
        
        # Dictionary paths
        self.master_dict_dir = Path("MasterDictionary")
        self.stopwords_dir = Path("StopWords")
        
        # Load dictionaries and stopwords
        self.positive_words = self._load_word_list(self.master_dict_dir / "positive-words.txt")
        self.negative_words = self._load_word_list(self.master_dict_dir / "negative-words.txt")
        self.stopwords = self._load_all_stopwords()
        
        # Create output directory
        self.output_dir.mkdir(exist_ok=True)
        
        print(f"Loaded {len(self.positive_words)} positive words")
        print(f"Loaded {len(self.negative_words)} negative words")
        print(f"Loaded {len(self.stopwords)} stopwords")
    
    def _load_word_list(self, file_path: Path) -> Set[str]:
        """Load words from a text file into a set with robust encoding handling."""
        try:
            # First try UTF-8
            with open(file_path, 'r', encoding='utf-8') as f:
                words = set(word.strip().lower() for word in f.readlines() if word.strip())
            return words
        except UnicodeDecodeError:
            # If UTF-8 fails, try common encodings
            encodings = ['latin-1', 'iso-8859-1', 'cp1252', 'utf-8-sig']
            for encoding in encodings:
                try:
                    print(f"Trying encoding {encoding} for {file_path}...")
                    with open(file_path, 'r', encoding=encoding) as f:
                        words = set(word.strip().lower() for word in f.readlines() if word.strip())
                    print(f"Successfully loaded {file_path} with {encoding} encoding")
                    return words
                except UnicodeDecodeError:
                    continue
                except Exception as e:
                    print(f"Error with {encoding} encoding: {e}")
                    continue
            
            # If all encodings fail, try with error handling
            try:
                print(f"Trying UTF-8 with error handling for {file_path}...")
                with open(file_path, 'r', encoding='utf-8', errors='ignore') as f:
                    words = set(word.strip().lower() for word in f.readlines() if word.strip())
                print(f"Loaded {file_path} with UTF-8 (ignoring errors)")
                return words
            except Exception as e:
                print(f"Final attempt failed for {file_path}: {e}")
                return set()
                
        except FileNotFoundError:
            print(f"Warning: {file_path} not found. Using empty set.")
            return set()
        except Exception as e:
            print(f"Unexpected error loading {file_path}: {e}")
            return set()
    
    def _load_all_stopwords(self) -> Set[str]:
        """Load all stopword files and combine them."""
        all_stopwords = set()
        stopword_files = [
            "StopWords_Auditor.txt",
            "StopWords_Currencies.txt", 
            "StopWords_DatesandNumbers.txt",
            "StopWords_Generic.txt",
            "StopWords_GenericLong.txt",
            "StopWords_Geographic.txt",
            "StopWords_Names.txt"
        ]
        
        for filename in stopword_files:
            file_path = self.stopwords_dir / filename
            stopwords = self._load_word_list(file_path)
            all_stopwords.update(stopwords)
        
        return all_stopwords
    
    def _clean_text(self, text: str) -> str:
        """Clean text by converting to lowercase and removing punctuation."""
        # Convert to lowercase
        text = text.lower()
        # Remove punctuation, keep only word characters and whitespace
        text = re.sub(r'[^\w\s]', ' ', text)
        # Replace multiple spaces with single space
        text = re.sub(r'\s+', ' ', text)
        return text.strip()
    
    def _remove_stopwords(self, words: List[str]) -> List[str]:
        """Remove stopwords from word list."""
        return [word for word in words if word not in self.stopwords]
    
    def _count_syllables(self, word: str) -> int:
        """Count syllables in a word using vowel-based heuristic."""
        word = word.lower()
        vowels = "aeiouy"
        syllable_count = 0
        prev_was_vowel = False
        
        for char in word:
            if char in vowels:
                if not prev_was_vowel:
                    syllable_count += 1
                prev_was_vowel = True
            else:
                prev_was_vowel = False
        
        # Handle silent 'e' and 'es' endings
        if word.endswith('e') and syllable_count > 1:
            syllable_count -= 1
        elif word.endswith('es') and syllable_count > 1:
            syllable_count -= 1
        elif word.endswith('ed') and syllable_count > 1:
            syllable_count -= 1
        
        # Ensure at least 1 syllable
        return max(1, syllable_count)
    
    def _is_complex_word(self, word: str) -> bool:
        """Check if a word is complex (more than 2 syllables)."""
        return self._count_syllables(word) > 2
    
    def _count_personal_pronouns(self, text: str) -> int:
        """Count personal pronouns using regex, excluding 'US' country."""
        # Pattern matches I, we, my, ours, us but not US (all caps)
        pattern = r'\b(I|we|my|ours|us)\b'
        matches = re.findall(pattern, text, re.IGNORECASE)
        
        # Filter out 'US' (country code) - keep only lowercase 'us'
        filtered_matches = [match for match in matches if match.upper() != 'US' or match.lower() == 'us']
        return len(filtered_matches)
    
    def _read_text_file(self, file_path: Path) -> Tuple[str, str]:
        """Read text file and extract title and body."""
        try:
            with open(file_path, 'r', encoding='utf-8') as f:
                content = f.read().strip()
            
            lines = content.split('\n')
            if lines:
                # First line is title (remove markdown header if present)
                title = lines[0].replace('#', '').strip()
                # Rest is body
                body = '\n'.join(lines[1:]).strip()
                return title, body
            else:
                return "", ""
                
        except Exception as e:
            print(f"Error reading {file_path}: {e}")
            return "", ""
    
    def _analyze_text(self, text: str) -> Dict:
        """Analyze text and calculate all required metrics."""
        if not text.strip():
            return self._get_empty_metrics()
        
        # Clean text for word analysis
        cleaned_text = self._clean_text(text)
        
        # Tokenization
        sentences = sent_tokenize(text)  # Use original text for sentence tokenization
        words = word_tokenize(cleaned_text)
        
        # Remove stopwords for main analysis
        cleaned_words = self._remove_stopwords(words)
        
        # Calculate basic counts
        total_sentences = len(sentences)
        total_words = len(cleaned_words)
        
        if total_words == 0:
            return self._get_empty_metrics()
        
        # Sentiment analysis
        positive_score = sum(1 for word in cleaned_words if word in self.positive_words)
        negative_score = sum(1 for word in cleaned_words if word in self.negative_words)
        
        # Calculate scores with small epsilon to avoid division by zero
        eps = 1e-6
        polarity_score = (positive_score - negative_score) / (positive_score + negative_score + eps)
        subjectivity_score = (positive_score + negative_score) / (total_words + eps)
        
        # Readability metrics
        avg_sentence_length = total_words / max(1, total_sentences)
        
        # Complex words and syllables
        complex_words = [word for word in cleaned_words if self._is_complex_word(word)]
        complex_word_count = len(complex_words)
        percentage_complex_words = (complex_word_count / total_words) * 100
        
        # FOG Index
        fog_index = 0.4 * (avg_sentence_length + percentage_complex_words)
        
        # Syllable analysis
        total_syllables = sum(self._count_syllables(word) for word in cleaned_words)
        syllables_per_word = total_syllables / total_words
        
        # Personal pronouns (use original text)
        personal_pronouns = self._count_personal_pronouns(text)
        
        # Average word length
        total_chars = sum(len(word) for word in cleaned_words)
        avg_word_length = total_chars / total_words
        
        return {
            'POSITIVE SCORE': positive_score,
            'NEGATIVE SCORE': negative_score,
            'POLARITY SCORE': round(polarity_score, 6),
            'SUBJECTIVITY SCORE': round(subjectivity_score, 6),
            'AVG SENTENCE LENGTH': round(avg_sentence_length, 2),
            'PERCENTAGE OF COMPLEX WORDS': round(percentage_complex_words, 2),
            'FOG INDEX': round(fog_index, 2),
            'AVG NUMBER OF WORDS PER SENTENCE': round(avg_sentence_length, 2),
            'COMPLEX WORD COUNT': complex_word_count,
            'WORD COUNT': total_words,
            'SYLLABLE PER WORD': round(syllables_per_word, 2),
            'PERSONAL PRONOUNS': personal_pronouns,
            'AVG WORD LENGTH': round(avg_word_length, 2)
        }
    
    def _get_empty_metrics(self) -> Dict:
        """Return empty metrics for files with no content."""
        return {
            'POSITIVE SCORE': 0,
            'NEGATIVE SCORE': 0,
            'POLARITY SCORE': 0.0,
            'SUBJECTIVITY SCORE': 0.0,
            'AVG SENTENCE LENGTH': 0.0,
            'PERCENTAGE OF COMPLEX WORDS': 0.0,
            'FOG INDEX': 0.0,
            'AVG NUMBER OF WORDS PER SENTENCE': 0.0,
            'COMPLEX WORD COUNT': 0,
            'WORD COUNT': 0,
            'SYLLABLE PER WORD': 0.0,
            'PERSONAL PRONOUNS': 0,
            'AVG WORD LENGTH': 0.0
        }
    
    def analyze_files(self) -> pd.DataFrame:
        """Analyze all text files and return results DataFrame."""
        try:
            # Load input file
            print(f"Reading input file: {self.input_file}")
            input_df = pd.read_excel(self.input_file)
            
            # Validate required columns
            required_columns = ['URL_ID', 'URL']
            if not all(col in input_df.columns for col in required_columns):
                raise ValueError(f"Input file must contain columns: {required_columns}")
            
            print(f"Processing {len(input_df)} URLs...")
            
            results = []
            
            for index, row in input_df.iterrows():
                url_id = str(row['URL_ID'])
                url = str(row['URL'])
                
                print(f"[{index + 1}/{len(input_df)}] Processing {url_id}...")
                
                # Find corresponding text file
                text_file = self.extracted_texts_dir / f"{url_id}.txt"
                
                if text_file.exists():
                    try:
                        # Read and analyze text
                        title, body = self._read_text_file(text_file)
                        full_text = f"{title} {body}".strip()
                        
                        # Perform analysis
                        metrics = self._analyze_text(full_text)
                        
                        # Add URL info
                        result = {
                            'URL_ID': url_id,
                            'URL': url,
                            **metrics
                        }
                        results.append(result)
                        print(f"  ✓ Analysis complete")
                        
                    except Exception as e:
                        print(f"  ✗ Error analyzing {url_id}: {e}")
                        # Add empty result
                        result = {
                            'URL_ID': url_id,
                            'URL': url,
                            **self._get_empty_metrics()
                        }
                        results.append(result)
                else:
                    print(f"  ✗ Text file not found: {text_file}")
                    # Add empty result
                    result = {
                        'URL_ID': url_id,
                        'URL': url,
                        **self._get_empty_metrics()
                    }
                    results.append(result)
            
            # Create DataFrame with correct column order
            column_order = [
                'URL_ID', 'URL', 'POSITIVE SCORE', 'NEGATIVE SCORE', 
                'POLARITY SCORE', 'SUBJECTIVITY SCORE', 'AVG SENTENCE LENGTH',
                'PERCENTAGE OF COMPLEX WORDS', 'FOG INDEX', 
                'AVG NUMBER OF WORDS PER SENTENCE', 'COMPLEX WORD COUNT',
                'WORD COUNT', 'SYLLABLE PER WORD', 'PERSONAL PRONOUNS',
                'AVG WORD LENGTH'
            ]
            
            results_df = pd.DataFrame(results)
            results_df = results_df[column_order]
            
            return results_df
            
        except Exception as e:
            print(f"Error in analysis: {e}")
            return pd.DataFrame()
    
    def save_results(self, results_df: pd.DataFrame) -> None:
        """Save results to CSV and Excel files."""
        try:
            if results_df.empty:
                print("No results to save.")
                return
            
            # Save to CSV
            csv_path = self.output_dir / "final_output.csv"
            results_df.to_csv(csv_path, index=False, encoding='utf-8')
            print(f"Results saved to: {csv_path}")
            
            # Save to Excel
            excel_path = self.output_dir / "final_output.xlsx"
            with pd.ExcelWriter(excel_path, engine='openpyxl') as writer:
                results_df.to_excel(writer, sheet_name='Analysis Results', index=False)
            print(f"Results saved to: {excel_path}")
            
            print(f"\nSummary:")
            print(f"Total files processed: {len(results_df)}")
            print(f"Files with content: {len(results_df[results_df['WORD COUNT'] > 0])}")
            
        except Exception as e:
            print(f"Error saving results: {e}")
    
    def run_analysis(self) -> None:
        """Run complete analysis pipeline."""
        print("Text Analysis Tool")
        print("=" * 50)
        
        # Check if required directories exist
        required_dirs = [self.master_dict_dir, self.stopwords_dir, self.extracted_texts_dir]
        for directory in required_dirs:
            if not directory.exists():
                print(f"Warning: Directory {directory} not found!")
        
        if not self.input_file.exists():
            print(f"Error: Input file {self.input_file} not found!")
            return
        
        # Run analysis
        results_df = self.analyze_files()
        
        if not results_df.empty:
            # Save results
            self.save_results(results_df)
            
            # Display sample results
            print(f"\nSample Results (first 3 rows):")
            print(results_df.head(3).to_string(index=False))
        
        print(f"\n{'='*50}")
        print("Analysis complete!")


def main():
    """Run the text analysis."""
    analyzer = TextAnalyzer()
    analyzer.run_analysis()


if __name__ == "__main__":
    main()