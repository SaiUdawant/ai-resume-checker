import re
import io
from typing import List, Dict, Optional, Tuple
from pathlib import Path
import logging

# Document processing
import pdfplumber
import PyPDF2
import docx2txt
from docx import Document

# NLP
import spacy
import nltk
from nltk.tokenize import sent_tokenize, word_tokenize
from nltk.corpus import stopwords

from app.models.schemas import ParsedResume, ParsedEducation, ParsedExperience, ParsedProject

# Download required NLTK data
try:
    nltk.data.find('tokenizers/punkt')
except LookupError:
    nltk.download('punkt')

try:
    nltk.data.find('corpora/stopwords')
except LookupError:
    nltk.download('stopwords')

logger = logging.getLogger(__name__)

class ResumeParser:
    def __init__(self):
        # Load spaCy model
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            logger.warning("spaCy model 'en_core_web_sm' not found. Some features may be limited.")
            self.nlp = None
        
        self.stop_words = set(stopwords.words('english'))
        
        # Common patterns
        self.email_pattern = re.compile(r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b')
        self.phone_pattern = re.compile(r'(\+\d{1,3}[-.\s]?)?\(?\d{3}\)?[-.\s]?\d{3}[-.\s]?\d{4}')
        self.year_pattern = re.compile(r'\b(19|20)\d{2}\b')
        self.gpa_pattern = re.compile(r'\b([0-3]?\.\d{1,2}|4\.0?)\s*(?:/\s*4\.0?)?\s*(?:GPA|gpa)?\b')
        
        # Skills dictionary (expandable)
        self.technical_skills = {
            'programming_languages': [
                'python', 'java', 'javascript', 'c++', 'c#', 'php', 'ruby', 'go', 'rust', 'swift',
                'kotlin', 'scala', 'r', 'matlab', 'perl', 'typescript', 'dart'
            ],
            'web_technologies': [
                'html', 'css', 'react', 'angular', 'vue', 'nodejs', 'express', 'django', 'flask',
                'spring', 'asp.net', 'laravel', 'ruby on rails', 'next.js', 'nuxt.js'
            ],
            'databases': [
                'mysql', 'postgresql', 'mongodb', 'redis', 'sqlite', 'oracle', 'sql server',
                'elasticsearch', 'cassandra', 'dynamodb', 'firebase'
            ],
            'cloud_platforms': [
                'aws', 'azure', 'gcp', 'google cloud', 'heroku', 'digitalocean', 'linode'
            ],
            'tools_frameworks': [
                'docker', 'kubernetes', 'jenkins', 'git', 'github', 'gitlab', 'jira', 'confluence',
                'webpack', 'babel', 'gradle', 'maven', 'npm', 'yarn', 'pip'
            ],
            'ai_ml': [
                'machine learning', 'deep learning', 'tensorflow', 'pytorch', 'scikit-learn',
                'pandas', 'numpy', 'matplotlib', 'seaborn', 'jupyter', 'anaconda', 'spark'
            ]
        }
        
        # Education keywords
        self.degree_keywords = [
            'bachelor', 'master', 'phd', 'doctorate', 'b.s.', 'b.a.', 'm.s.', 'm.a.', 'mba',
            'b.tech', 'm.tech', 'b.e.', 'm.e.', 'diploma', 'certificate'
        ]
        
        # Experience indicators
        self.experience_keywords = [
            'experience', 'work experience', 'employment', 'career', 'professional experience',
            'work history', 'employment history'
        ]
        
        # Project indicators
        self.project_keywords = [
            'projects', 'project', 'personal projects', 'academic projects', 'work projects'
        ]

    def extract_text_from_file(self, file_path: str) -> str:
        """Extract text from various file formats."""
        file_path = Path(file_path)
        file_extension = file_path.suffix.lower()
        
        try:
            if file_extension == '.pdf':
                return self._extract_text_from_pdf(file_path)
            elif file_extension == '.docx':
                return self._extract_text_from_docx(file_path)
            elif file_extension == '.txt':
                return self._extract_text_from_txt(file_path)
            else:
                raise ValueError(f"Unsupported file format: {file_extension}")
        except Exception as e:
            logger.error(f"Error extracting text from {file_path}: {str(e)}")
            raise

    def _extract_text_from_pdf(self, file_path: Path) -> str:
        """Extract text from PDF using multiple methods for better accuracy."""
        text = ""
        
        # Method 1: pdfplumber (better for formatted text)
        try:
            with pdfplumber.open(file_path) as pdf:
                for page in pdf.pages:
                    page_text = page.extract_text()
                    if page_text:
                        text += page_text + "\n"
        except Exception as e:
            logger.warning(f"pdfplumber failed for {file_path}: {str(e)}")
        
        # Method 2: PyPDF2 (fallback)
        if not text.strip():
            try:
                with open(file_path, 'rb') as file:
                    pdf_reader = PyPDF2.PdfReader(file)
                    for page in pdf_reader.pages:
                        text += page.extract_text() + "\n"
            except Exception as e:
                logger.warning(f"PyPDF2 failed for {file_path}: {str(e)}")
        
        return text.strip()

    def _extract_text_from_docx(self, file_path: Path) -> str:
        """Extract text from DOCX files."""
        try:
            # Method 1: docx2txt (simpler)
            text = docx2txt.process(str(file_path))
            if text.strip():
                return text.strip()
        except Exception as e:
            logger.warning(f"docx2txt failed for {file_path}: {str(e)}")
        
        # Method 2: python-docx (more structured)
        try:
            doc = Document(file_path)
            text = "\n".join([paragraph.text for paragraph in doc.paragraphs])
            return text.strip()
        except Exception as e:
            logger.warning(f"python-docx failed for {file_path}: {str(e)}")
            raise

    def _extract_text_from_txt(self, file_path: Path) -> str:
        """Extract text from TXT files."""
        try:
            with open(file_path, 'r', encoding='utf-8') as file:
                return file.read()
        except UnicodeDecodeError:
            # Try different encodings
            for encoding in ['latin-1', 'cp1252', 'iso-8859-1']:
                try:
                    with open(file_path, 'r', encoding=encoding) as file:
                        return file.read()
                except UnicodeDecodeError:
                    continue
            raise ValueError(f"Could not decode {file_path} with any common encoding")

    def parse_resume(self, file_path: str) -> ParsedResume:
        """Main method to parse resume and extract structured data."""
        # Extract text
        text = self.extract_text_from_file(file_path)
        
        # Parse different sections
        candidate_name = self._extract_name(text)
        candidate_email = self._extract_email(text)
        education = self._extract_education(text)
        experience = self._extract_experience(text)
        skills = self._extract_skills(text)
        projects = self._extract_projects(text)
        certifications = self._extract_certifications(text)
        total_experience = self._calculate_total_experience(experience)
        
        return ParsedResume(
            candidate_name=candidate_name,
            candidate_email=candidate_email,
            education=education,
            experience=experience,
            skills=skills,
            projects=projects,
            certifications=certifications,
            total_experience_years=total_experience
        )

    def _extract_name(self, text: str) -> Optional[str]:
        """Extract candidate name (usually at the top of resume)."""
        lines = text.split('\n')
        
        # Look for name in first few lines
        for i, line in enumerate(lines[:5]):
            line = line.strip()
            if not line:
                continue
                
            # Skip lines that are likely not names
            if any(keyword in line.lower() for keyword in [
                'resume', 'cv', 'curriculum vitae', 'email', 'phone', 'address', '@'
            ]):
                continue
            
            # Check if line looks like a name (2-3 words, capitalized)
            words = line.split()
            if 2 <= len(words) <= 3 and all(word.replace('.', '').isalpha() for word in words):
                if all(word[0].isupper() for word in words if word):
                    return line
        
        return None

    def _extract_email(self, text: str) -> Optional[str]:
        """Extract email address."""
        emails = self.email_pattern.findall(text)
        return emails[0] if emails else None

    def _extract_education(self, text: str) -> List[ParsedEducation]:
        """Extract education information."""
        education_list = []
        
        # Find education section
        education_section = self._find_section(text, ['education', 'academic', 'qualification'])
        if not education_section:
            education_section = text  # Fallback to full text
        
        # Extract degree information
        lines = education_section.split('\n')
        current_education = {}
        
        for line in lines:
            line = line.strip().lower()
            if not line:
                continue
            
            # Look for degree keywords
            for degree_keyword in self.degree_keywords:
                if degree_keyword in line:
                    current_education['degree'] = line
                    break
            
            # Look for years
            years = self.year_pattern.findall(line)
            if years:
                current_education['year'] = years[-1]  # Take the latest year
            
            # Look for university/college names (heuristic)
            if any(keyword in line for keyword in ['university', 'college', 'institute', 'school']):
                current_education['university'] = line
            
            # Look for GPA
            gpa_match = self.gpa_pattern.search(line)
            if gpa_match:
                current_education['gpa'] = gpa_match.group(1)
        
        if current_education:
            education_list.append(ParsedEducation(**current_education))
        
        return education_list

    def _extract_experience(self, text: str) -> List[ParsedExperience]:
        """Extract work experience information."""
        experience_list = []
        
        # Find experience section
        experience_section = self._find_section(text, self.experience_keywords)
        if not experience_section:
            experience_section = text
        
        # Split by common separators and analyze each block
        blocks = re.split(r'\n\s*\n', experience_section)
        
        for block in blocks:
            if len(block.strip()) < 50:  # Skip short blocks
                continue
            
            experience = self._parse_experience_block(block)
            if experience:
                experience_list.append(experience)
        
        return experience_list

    def _parse_experience_block(self, block: str) -> Optional[ParsedExperience]:
        """Parse individual experience block."""
        lines = [line.strip() for line in block.split('\n') if line.strip()]
        
        if len(lines) < 2:
            return None
        
        # First line often contains job title and company
        first_line = lines[0]
        
        # Look for patterns like "Software Engineer at Google" or "Software Engineer | Google"
        job_title = None
        company = None
        
        # Pattern 1: "Title at Company"
        at_match = re.search(r'(.+?)\s+at\s+(.+)', first_line, re.IGNORECASE)
        if at_match:
            job_title = at_match.group(1).strip()
            company = at_match.group(2).strip()
        else:
            # Pattern 2: "Title | Company" or "Title - Company"
            sep_match = re.search(r'(.+?)\s*[|\-]\s*(.+)', first_line)
            if sep_match:
                job_title = sep_match.group(1).strip()
                company = sep_match.group(2).strip()
            else:
                # Fallback: assume first line is job title
                job_title = first_line
        
        # Look for duration in subsequent lines
        duration = None
        years_of_experience = None
        
        for line in lines[1:3]:  # Check next couple of lines
            # Look for date patterns
            date_patterns = [
                r'(\d{4})\s*[-–]\s*(\d{4})',  # 2020 - 2023
                r'(\d{4})\s*[-–]\s*(?:present|current)',  # 2020 - Present
                r'(\w+\s+\d{4})\s*[-–]\s*(\w+\s+\d{4})',  # Jan 2020 - Dec 2023
                r'(\w+\s+\d{4})\s*[-–]\s*(?:present|current)',  # Jan 2020 - Present
            ]
            
            for pattern in date_patterns:
                match = re.search(pattern, line, re.IGNORECASE)
                if match:
                    duration = line
                    years_of_experience = self._calculate_years_from_duration(match.groups())
                    break
            
            if duration:
                break
        
        # Join remaining lines as description
        description_lines = []
        for line in lines[1:]:
            if duration and duration in line:
                continue
            description_lines.append(line)
        
        description = '\n'.join(description_lines) if description_lines else None
        
        return ParsedExperience(
            job_title=job_title,
            company=company,
            duration=duration,
            years_of_experience=years_of_experience,
            description=description
        )

    def _calculate_years_from_duration(self, date_groups: Tuple[str, ...]) -> Optional[float]:
        """Calculate years of experience from date strings."""
        try:
            start_str, end_str = date_groups
            
            # Handle "present" or "current"
            if end_str.lower() in ['present', 'current']:
                import datetime
                end_year = datetime.datetime.now().year
            else:
                # Extract year from end date
                end_year_match = re.search(r'\d{4}', end_str)
                end_year = int(end_year_match.group()) if end_year_match else None
            
            # Extract year from start date
            start_year_match = re.search(r'\d{4}', start_str)
            start_year = int(start_year_match.group()) if start_year_match else None
            
            if start_year and end_year:
                return float(end_year - start_year)
        except:
            pass
        
        return None

    def _extract_skills(self, text: str) -> List[str]:
        """Extract technical and soft skills."""
        skills = set()
        text_lower = text.lower()
        
        # Extract from all technical skill categories
        for category, skill_list in self.technical_skills.items():
            for skill in skill_list:
                # Look for exact matches and variations
                skill_patterns = [
                    rf'\b{re.escape(skill)}\b',
                    rf'\b{re.escape(skill.replace(" ", ""))}\b',  # Remove spaces
                    rf'\b{re.escape(skill.replace(".", ""))}\b',  # Remove dots
                ]
                
                for pattern in skill_patterns:
                    if re.search(pattern, text_lower):
                        skills.add(skill.title())
                        break
        
        # Look for skills section and extract additional skills
        skills_section = self._find_section(text, ['skills', 'technical skills', 'competencies'])
        if skills_section:
            # Split by common separators
            skill_candidates = re.split(r'[,\n\|•·\-]', skills_section)
            
            for candidate in skill_candidates:
                candidate = candidate.strip()
                if len(candidate) > 2 and len(candidate) < 30:  # Reasonable skill name length
                    # Check if it looks like a skill (no common words)
                    if not any(word in candidate.lower() for word in [
                        'the', 'and', 'or', 'with', 'experience', 'knowledge', 'years'
                    ]):
                        skills.add(candidate.title())
        
        return list(skills)

    def _extract_projects(self, text: str) -> List[ParsedProject]:
        """Extract project information."""
        projects = []
        
        # Find projects section
        projects_section = self._find_section(text, self.project_keywords)
        if not projects_section:
            return projects
        
        # Split into project blocks
        blocks = re.split(r'\n\s*\n', projects_section)
        
        for block in blocks:
            if len(block.strip()) < 30:  # Skip short blocks
                continue
            
            project = self._parse_project_block(block)
            if project:
                projects.append(project)
        
        return projects

    def _parse_project_block(self, block: str) -> Optional[ParsedProject]:
        """Parse individual project block."""
        lines = [line.strip() for line in block.split('\n') if line.strip()]
        
        if not lines:
            return None
        
        # First line is usually the project title
        title = lines[0]
        
        # Rest is description
        description = '\n'.join(lines[1:]) if len(lines) > 1 else None
        
        # Extract technologies mentioned in the project
        technologies = []
        project_text = block.lower()
        
        for category, skill_list in self.technical_skills.items():
            for skill in skill_list:
                if skill in project_text:
                    technologies.append(skill.title())
        
        return ParsedProject(
            title=title,
            description=description,
            technologies=list(set(technologies))  # Remove duplicates
        )

    def _extract_certifications(self, text: str) -> List[str]:
        """Extract certifications and licenses."""
        certifications = []
        
        # Find certifications section
        cert_section = self._find_section(text, [
            'certifications', 'certificates', 'licenses', 'credentials'
        ])
        
        if cert_section:
            # Split by lines and clean up
            lines = cert_section.split('\n')
            for line in lines:
                line = line.strip()
                if len(line) > 5 and len(line) < 100:  # Reasonable cert name length
                    certifications.append(line)
        
        return certifications

    def _calculate_total_experience(self, experience_list: List[ParsedExperience]) -> Optional[float]:
        """Calculate total years of experience."""
        total_years = 0.0
        
        for exp in experience_list:
            if exp.years_of_experience:
                total_years += exp.years_of_experience
        
        return total_years if total_years > 0 else None

    def _find_section(self, text: str, keywords: List[str]) -> Optional[str]:
        """Find a specific section in the resume text."""
        text_lower = text.lower()
        lines = text.split('\n')
        
        # Find the start of the section
        section_start = None
        for i, line in enumerate(lines):
            line_lower = line.lower()
            if any(keyword in line_lower for keyword in keywords):
                section_start = i
                break
        
        if section_start is None:
            return None
        
        # Find the end of the section (next major heading or end of text)
        section_end = len(lines)
        major_headings = [
            'experience', 'education', 'skills', 'projects', 'certifications',
            'awards', 'publications', 'references', 'contact'
        ]
        
        for i in range(section_start + 1, len(lines)):
            line_lower = lines[i].lower().strip()
            if line_lower in major_headings:
                section_end = i
                break
        
        # Extract the section
        section_lines = lines[section_start:section_end]
        return '\n'.join(section_lines)