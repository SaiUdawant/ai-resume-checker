import re
from typing import List, Dict, Optional, Set
import logging

# NLP
import spacy
import nltk
from nltk.tokenize import sent_tokenize

from app.models.schemas import ParsedRequirements

logger = logging.getLogger(__name__)

class JobDescriptionParser:
    def __init__(self):
        # Load spaCy model
        try:
            self.nlp = spacy.load("en_core_web_sm")
        except OSError:
            logger.warning("spaCy model 'en_core_web_sm' not found. Some features may be limited.")
            self.nlp = None
        
        # Skill patterns and categories
        self.technical_skills = {
            'programming_languages': [
                'python', 'java', 'javascript', 'c++', 'c#', 'php', 'ruby', 'go', 'rust', 'swift',
                'kotlin', 'scala', 'r', 'matlab', 'perl', 'typescript', 'dart', 'c', 'objective-c'
            ],
            'web_technologies': [
                'html', 'css', 'react', 'angular', 'vue', 'nodejs', 'node.js', 'express', 'django', 
                'flask', 'spring', 'spring boot', 'asp.net', 'laravel', 'ruby on rails', 'next.js', 
                'nuxt.js', 'bootstrap', 'tailwind', 'jquery', 'webpack', 'babel'
            ],
            'databases': [
                'mysql', 'postgresql', 'postgres', 'mongodb', 'redis', 'sqlite', 'oracle', 
                'sql server', 'elasticsearch', 'cassandra', 'dynamodb', 'firebase', 'mariadb',
                'neo4j', 'influxdb', 'clickhouse'
            ],
            'cloud_platforms': [
                'aws', 'amazon web services', 'azure', 'microsoft azure', 'gcp', 'google cloud', 
                'google cloud platform', 'heroku', 'digitalocean', 'linode', 'cloudflare'
            ],
            'devops_tools': [
                'docker', 'kubernetes', 'k8s', 'jenkins', 'gitlab ci', 'github actions', 'ansible',
                'terraform', 'helm', 'vagrant', 'puppet', 'chef', 'circleci', 'travis ci'
            ],
            'ai_ml': [
                'machine learning', 'deep learning', 'artificial intelligence', 'tensorflow', 
                'pytorch', 'scikit-learn', 'keras', 'pandas', 'numpy', 'matplotlib', 'seaborn',
                'jupyter', 'anaconda', 'spark', 'pyspark', 'hadoop', 'kafka', 'airflow'
            ],
            'data_tools': [
                'tableau', 'power bi', 'qlik', 'looker', 'grafana', 'kibana', 'splunk',
                'snowflake', 'databricks', 'dbt', 'apache spark', 'hive', 'presto'
            ],
            'version_control': [
                'git', 'github', 'gitlab', 'bitbucket', 'svn', 'mercurial'
            ],
            'testing_tools': [
                'junit', 'pytest', 'jest', 'mocha', 'cypress', 'selenium', 'postman',
                'newman', 'cucumber', 'testng', 'rspec'
            ]
        }
        
        # Experience level keywords
        self.experience_levels = {
            'entry': ['entry level', 'junior', '0-1 years', '0-2 years', 'fresh', 'graduate', 'new grad'],
            'mid': ['mid level', 'intermediate', '2-5 years', '3-5 years', '2-4 years'],
            'senior': ['senior', 'sr.', '5+ years', '5-8 years', '6+ years', 'lead', 'principal'],
            'expert': ['expert', 'architect', '8+ years', '10+ years', 'staff', 'distinguished']
        }
        
        # Education keywords
        self.education_keywords = [
            'bachelor', 'master', 'phd', 'doctorate', 'b.s.', 'b.a.', 'm.s.', 'm.a.', 'mba',
            'b.tech', 'm.tech', 'b.e.', 'm.e.', 'diploma', 'certificate', 'degree'
        ]
        
        # Certification keywords
        self.certification_keywords = [
            'aws certified', 'azure certified', 'google certified', 'oracle certified',
            'cisco certified', 'microsoft certified', 'pmp', 'cissp', 'cisa', 'cism',
            'comptia', 'ccna', 'ccnp', 'ccie', 'rhce', 'rhcsa', 'ckad', 'cka'
        ]
        
        # Requirement indicators
        self.requirement_patterns = {
            'required': [
                'required', 'must have', 'mandatory', 'essential', 'minimum', 'minimum requirements',
                'requirements', 'qualifications', 'you must', 'candidates must', 'should have'
            ],
            'preferred': [
                'preferred', 'nice to have', 'bonus', 'plus', 'advantageous', 'desirable',
                'preferred qualifications', 'additional skills', 'would be great'
            ]
        }

    def parse_job_description(self, text: str) -> ParsedRequirements:
        """Main method to parse job description and extract requirements."""
        text_lower = text.lower()
        
        # Extract different components
        required_skills = self._extract_skills(text, skill_type='required')
        preferred_skills = self._extract_skills(text, skill_type='preferred')
        min_experience_years = self._extract_experience_years(text)
        education_requirements = self._extract_education_requirements(text)
        certifications = self._extract_certifications(text)
        domain_experience = self._extract_domain_experience(text)
        
        return ParsedRequirements(
            required_skills=required_skills,
            preferred_skills=preferred_skills,
            min_experience_years=min_experience_years,
            education_requirements=education_requirements,
            certifications=certifications,
            domain_experience=domain_experience
        )

    def _extract_skills(self, text: str, skill_type: str = 'all') -> List[str]:
        """Extract technical skills from job description."""
        skills = set()
        text_lower = text.lower()
        
        # Get sections based on skill type
        if skill_type == 'required':
            relevant_sections = self._get_sections_by_keywords(text, self.requirement_patterns['required'])
        elif skill_type == 'preferred':
            relevant_sections = self._get_sections_by_keywords(text, self.requirement_patterns['preferred'])
        else:
            relevant_sections = [text]  # Use entire text
        
        # Extract skills from relevant sections
        for section in relevant_sections:
            section_lower = section.lower()
            
            # Look for skills in all categories
            for category, skill_list in self.technical_skills.items():
                for skill in skill_list:
                    # Create multiple patterns for better matching
                    patterns = [
                        rf'\b{re.escape(skill)}\b',
                        rf'\b{re.escape(skill.replace(" ", ""))}\b',  # No spaces
                        rf'\b{re.escape(skill.replace(".", ""))}\b',  # No dots
                        rf'{re.escape(skill)}(?:\s*[,.\n])',  # Followed by punctuation
                    ]
                    
                    for pattern in patterns:
                        if re.search(pattern, section_lower):
                            skills.add(self._normalize_skill_name(skill))
                            break
        
        # Also look for skills in parentheses, quotes, or bullet points
        skill_patterns = [
            r'[•·\-]\s*([A-Za-z][A-Za-z0-9\s\.\+\#]{2,25})(?:\n|$)',  # Bullet points
            r'"([A-Za-z][A-Za-z0-9\s\.\+\#]{2,25})"',  # Quoted skills
            r'\(([A-Za-z][A-Za-z0-9\s\.\+\#]{2,25})\)',  # Parentheses
        ]
        
        for pattern in skill_patterns:
            matches = re.findall(pattern, text)
            for match in matches:
                match = match.strip()
                if self._looks_like_skill(match):
                    skills.add(self._normalize_skill_name(match))
        
        return list(skills)

    def _extract_experience_years(self, text: str) -> Optional[float]:
        """Extract minimum years of experience required."""
        text_lower = text.lower()
        
        # Look for experience patterns
        experience_patterns = [
            r'(\d+)\+?\s*years?\s+(?:of\s+)?experience',
            r'(\d+)\+?\s*years?\s+(?:of\s+)?(?:relevant\s+)?(?:professional\s+)?experience',
            r'minimum\s+(\d+)\+?\s*years?',
            r'at least\s+(\d+)\+?\s*years?',
            r'(\d+)\+?\s*years?\s+(?:in|with)',
            r'(\d+)\s*-\s*(\d+)\s*years?',  # Range like "3-5 years"
        ]
        
        min_years = None
        
        for pattern in experience_patterns:
            matches = re.findall(pattern, text_lower)
            for match in matches:
                if isinstance(match, tuple):
                    # Handle range patterns
                    years = [int(m) for m in match if m.isdigit()]
                    if years:
                        current_min = min(years)
                else:
                    current_min = int(match) if match.isdigit() else None
                
                if current_min:
                    if min_years is None or current_min < min_years:
                        min_years = current_min
        
        return float(min_years) if min_years else None

    def _extract_education_requirements(self, text: str) -> List[str]:
        """Extract education requirements."""
        education_reqs = []
        text_lower = text.lower()
        
        # Look for degree mentions
        for degree in self.education_keywords:
            patterns = [
                rf'\b{re.escape(degree)}\b',
                rf'{re.escape(degree)}s?\s+(?:degree|in)',
                rf'(?:degree|qualification)\s+in\s+\w+.*{re.escape(degree)}',
            ]
            
            for pattern in patterns:
                if re.search(pattern, text_lower):
                    education_reqs.append(degree.upper())
                    break
        
        # Look for specific fields of study
        field_patterns = [
            r'(?:degree|bachelor|master|phd)\s+in\s+([A-Za-z\s]{3,30})',
            r'([A-Za-z\s]{3,30})\s+(?:degree|bachelor|master|phd)',
        ]
        
        for pattern in field_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                field = match.strip()
                if len(field) > 2 and field.lower() not in ['the', 'and', 'or']:
                    education_reqs.append(f"Degree in {field.title()}")
        
        return list(set(education_reqs))  # Remove duplicates

    def _extract_certifications(self, text: str) -> List[str]:
        """Extract certification requirements."""
        certifications = []
        text_lower = text.lower()
        
        # Look for specific certifications
        for cert in self.certification_keywords:
            if cert in text_lower:
                certifications.append(cert.upper())
        
        # Look for certification patterns
        cert_patterns = [
            r'([A-Z]{2,6})\s+certif(?:ied|ication)',
            r'certif(?:ied|ication)\s+([A-Za-z\s]{3,25})',
            r'([A-Za-z\s]{3,25})\s+certif(?:ied|ication)',
        ]
        
        for pattern in cert_patterns:
            matches = re.findall(pattern, text, re.IGNORECASE)
            for match in matches:
                cert = match.strip()
                if len(cert) > 2:
                    certifications.append(cert.upper())
        
        return list(set(certifications))

    def _extract_domain_experience(self, text: str) -> List[str]:
        """Extract domain/industry experience requirements."""
        domains = []
        text_lower = text.lower()
        
        # Common domain keywords
        domain_keywords = [
            'fintech', 'finance', 'banking', 'healthcare', 'e-commerce', 'retail',
            'education', 'edtech', 'saas', 'enterprise', 'startup', 'consulting',
            'media', 'entertainment', 'gaming', 'automotive', 'manufacturing',
            'logistics', 'supply chain', 'telecommunications', 'security', 'cybersecurity'
        ]
        
        for domain in domain_keywords:
            patterns = [
                rf'\b{re.escape(domain)}\b',
                rf'{re.escape(domain)}\s+(?:experience|background|domain|industry)',
                rf'(?:experience|background)\s+in\s+{re.escape(domain)}',
            ]
            
            for pattern in patterns:
                if re.search(pattern, text_lower):
                    domains.append(domain.title())
                    break
        
        # Look for "experience in X" patterns
        experience_patterns = [
            r'experience\s+(?:in|with)\s+([A-Za-z\s]{3,25})',
            r'background\s+in\s+([A-Za-z\s]{3,25})',
            r'familiarity\s+with\s+([A-Za-z\s]{3,25})',
        ]
        
        for pattern in experience_patterns:
            matches = re.findall(pattern, text_lower)
            for match in matches:
                domain = match.strip()
                if len(domain) > 3 and domain not in ['the', 'and', 'or', 'this', 'that']:
                    domains.append(domain.title())
        
        return list(set(domains))

    def _get_sections_by_keywords(self, text: str, keywords: List[str]) -> List[str]:
        """Get text sections that contain specific keywords."""
        sections = []
        sentences = sent_tokenize(text)
        
        current_section = []
        in_relevant_section = False
        
        for sentence in sentences:
            sentence_lower = sentence.lower()
            
            # Check if this sentence contains relevant keywords
            contains_keywords = any(keyword in sentence_lower for keyword in keywords)
            
            if contains_keywords:
                in_relevant_section = True
                current_section.append(sentence)
            elif in_relevant_section:
                # Continue collecting until we hit a new section
                if any(word in sentence_lower for word in ['responsibilities', 'duties', 'about', 'company']):
                    # End of requirements section
                    if current_section:
                        sections.append(' '.join(current_section))
                        current_section = []
                    in_relevant_section = False
                else:
                    current_section.append(sentence)
        
        # Add the last section if it exists
        if current_section:
            sections.append(' '.join(current_section))
        
        return sections

    def _looks_like_skill(self, text: str) -> bool:
        """Heuristic to determine if a text looks like a skill."""
        text = text.strip()
        
        # Basic checks
        if len(text) < 2 or len(text) > 30:
            return False
        
        # Check if it's mostly alphabetic with some allowed special chars
        if not re.match(r'^[A-Za-z0-9\s\.\+\#\-]+$', text):
            return False
        
        # Exclude common non-skill words
        exclude_words = {
            'the', 'and', 'or', 'with', 'for', 'in', 'on', 'at', 'to', 'of',
            'experience', 'knowledge', 'skills', 'ability', 'years', 'work',
            'team', 'project', 'development', 'software', 'application'
        }
        
        if text.lower() in exclude_words:
            return False
        
        # Check if it contains any known skill patterns
        text_lower = text.lower()
        for category, skill_list in self.technical_skills.items():
            for skill in skill_list:
                if skill in text_lower or text_lower in skill:
                    return True
        
        # If it looks like a technology name (mixed case, dots, etc.)
        if re.search(r'[A-Z][a-z]+|\.js|\.net|\+\+|#', text):
            return True
        
        return False

    def _normalize_skill_name(self, skill: str) -> str:
        """Normalize skill names for consistency."""
        skill = skill.strip()
        
        # Common normalizations
        normalizations = {
            'nodejs': 'Node.js',
            'node.js': 'Node.js',
            'reactjs': 'React',
            'react.js': 'React',
            'vuejs': 'Vue.js',
            'vue.js': 'Vue.js',
            'angularjs': 'Angular',
            'javascript': 'JavaScript',
            'typescript': 'TypeScript',
            'postgresql': 'PostgreSQL',
            'mysql': 'MySQL',
            'mongodb': 'MongoDB',
            'c++': 'C++',
            'c#': 'C#',
            'asp.net': 'ASP.NET',
            '.net': '.NET',
            'aws': 'AWS',
            'gcp': 'Google Cloud Platform',
            'azure': 'Microsoft Azure',
        }
        
        skill_lower = skill.lower()
        return normalizations.get(skill_lower, skill.title())