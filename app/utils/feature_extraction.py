from typing import List, Dict, Any, Optional, Tuple, Union
import numpy as np
import logging
from pathlib import Path
import pickle
import json

# ML libraries
from sentence_transformers import SentenceTransformer
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity
import faiss

from app.core.config import settings

logger = logging.getLogger(__name__)

class FeatureExtractor:
    def __init__(self):
        self.embedding_model = None
        self.tfidf_vectorizer = None
        self.skill_embeddings = None
        self.skill_index = None
        self.skill_names = []
        
        # Skill normalization dictionary
        self.skill_normalizations = {
            'python': ['python', 'py', 'python3'],
            'javascript': ['javascript', 'js', 'node.js', 'nodejs', 'ecmascript'],
            'react': ['react', 'reactjs', 'react.js'],
            'angular': ['angular', 'angularjs', 'angular2', 'angular4', 'angular6', 'angular8'],
            'vue': ['vue', 'vuejs', 'vue.js'],
            'sql': ['sql', 'mysql', 'postgresql', 'postgres', 'sqlite', 'mssql'],
            'machine learning': ['machine learning', 'ml', 'artificial intelligence', 'ai'],
            'deep learning': ['deep learning', 'dl', 'neural networks', 'cnn', 'rnn'],
            'aws': ['aws', 'amazon web services'],
            'docker': ['docker', 'containerization', 'containers'],
            'kubernetes': ['kubernetes', 'k8s', 'container orchestration'],
            'java': ['java', 'openjdk', 'oracle java'],
            'spring': ['spring', 'spring boot', 'spring framework'],
            'git': ['git', 'github', 'gitlab', 'version control'],
            'ci/cd': ['ci/cd', 'continuous integration', 'continuous deployment', 'jenkins', 'github actions'],
        }
        
        self._initialize_models()

    def _initialize_models(self):
        """Initialize the embedding and vectorization models."""
        try:
            # Load sentence transformer for semantic embeddings
            self.embedding_model = SentenceTransformer(settings.EMBEDDING_MODEL)
            logger.info(f"Loaded embedding model: {settings.EMBEDDING_MODEL}")
            
            # Initialize TF-IDF vectorizer for keyword matching
            self.tfidf_vectorizer = TfidfVectorizer(
                max_features=5000,
                stop_words='english',
                ngram_range=(1, 3),
                lowercase=True
            )
            
            # Load or create skill embeddings
            self._load_or_create_skill_embeddings()
            
        except Exception as e:
            logger.error(f"Error initializing models: {str(e)}")
            raise

    def _load_or_create_skill_embeddings(self):
        """Load pre-computed skill embeddings or create them."""
        embeddings_path = Path("models/skill_embeddings.pkl")
        index_path = Path("models/skill_index.faiss")
        
        if embeddings_path.exists() and index_path.exists():
            try:
                with open(embeddings_path, 'rb') as f:
                    data = pickle.load(f)
                    self.skill_embeddings = data['embeddings']
                    self.skill_names = data['skill_names']
                
                self.skill_index = faiss.read_index(str(index_path))
                logger.info("Loaded pre-computed skill embeddings")
                return
            except Exception as e:
                logger.warning(f"Error loading skill embeddings: {str(e)}")
        
        # Create skill embeddings
        self._create_skill_embeddings()

    def _create_skill_embeddings(self):
        """Create embeddings for all known skills."""
        # Collect all skills from normalization dictionary
        all_skills = set()
        for canonical, variations in self.skill_normalizations.items():
            all_skills.add(canonical)
            all_skills.update(variations)
        
        # Add common technical skills
        additional_skills = [
            'python', 'java', 'javascript', 'c++', 'c#', 'php', 'ruby', 'go', 'rust',
            'react', 'angular', 'vue', 'nodejs', 'django', 'flask', 'spring',
            'mysql', 'postgresql', 'mongodb', 'redis', 'elasticsearch',
            'aws', 'azure', 'gcp', 'docker', 'kubernetes', 'jenkins',
            'machine learning', 'deep learning', 'data science', 'statistics',
            'git', 'linux', 'bash', 'agile', 'scrum', 'ci/cd'
        ]
        
        all_skills.update(additional_skills)
        self.skill_names = list(all_skills)
        
        # Generate embeddings
        logger.info(f"Generating embeddings for {len(self.skill_names)} skills...")
        self.skill_embeddings = self.embedding_model.encode(self.skill_names)
        
        # Create FAISS index for fast similarity search
        dimension = self.skill_embeddings.shape[1]
        self.skill_index = faiss.IndexFlatIP(dimension)  # Inner product for cosine similarity
        
        # Normalize embeddings for cosine similarity
        normalized_embeddings = self.skill_embeddings / np.linalg.norm(
            self.skill_embeddings, axis=1, keepdims=True
        )
        self.skill_index.add(normalized_embeddings.astype('float32'))
        
        # Save embeddings
        self._save_skill_embeddings()

    def _save_skill_embeddings(self):
        """Save skill embeddings to disk."""
        models_dir = Path("models")
        models_dir.mkdir(exist_ok=True)
        
        # Save embeddings and skill names
        embeddings_path = models_dir / "skill_embeddings.pkl"
        with open(embeddings_path, 'wb') as f:
            pickle.dump({
                'embeddings': self.skill_embeddings,
                'skill_names': self.skill_names
            }, f)
        
        # Save FAISS index
        index_path = models_dir / "skill_index.faiss"
        faiss.write_index(self.skill_index, str(index_path))
        
        logger.info("Saved skill embeddings to disk")

    def normalize_skills(self, skills: List[str]) -> List[str]:
        """Normalize skill names using canonical mappings."""
        normalized = []
        
        for skill in skills:
            skill_lower = skill.lower().strip()
            
            # Find canonical form
            canonical_skill = None
            for canonical, variations in self.skill_normalizations.items():
                if skill_lower in [v.lower() for v in variations]:
                    canonical_skill = canonical
                    break
            
            if canonical_skill:
                normalized.append(canonical_skill.title())
            else:
                normalized.append(skill.title())
        
        return list(set(normalized))  # Remove duplicates

    def extract_text_features(self, text: str) -> Dict[str, Any]:
        """Extract various features from text."""
        features = {}
        
        # Basic text statistics
        features['word_count'] = len(text.split())
        features['sentence_count'] = len(text.split('.'))
        features['char_count'] = len(text)
        
        # Text embeddings
        features['embedding'] = self.embedding_model.encode([text])[0]
        
        # TF-IDF features (if trained)
        if hasattr(self.tfidf_vectorizer, 'vocabulary_'):
            features['tfidf'] = self.tfidf_vectorizer.transform([text]).toarray()[0]
        
        return features

    def compute_skill_similarity(self, skills1: List[str], skills2: List[str]) -> Dict[str, Any]:
        """Compute similarity between two skill sets."""
        # Normalize skills
        norm_skills1 = self.normalize_skills(skills1)
        norm_skills2 = self.normalize_skills(skills2)
        
        # Exact matches
        exact_matches = set(norm_skills1) & set(norm_skills2)
        
        # Semantic similarity using embeddings
        semantic_matches = []
        if self.embedding_model:
            semantic_matches = self._find_semantic_skill_matches(norm_skills1, norm_skills2)
        
        # Calculate scores
        total_required = len(norm_skills2) if norm_skills2 else 1
        exact_score = len(exact_matches) / total_required
        
        # Combine exact and semantic matches
        all_matches = set(exact_matches)
        for match in semantic_matches:
            all_matches.add(match['skill1'])
        
        combined_score = len(all_matches) / total_required
        
        return {
            'exact_matches': list(exact_matches),
            'semantic_matches': semantic_matches,
            'exact_score': exact_score,
            'combined_score': min(combined_score, 1.0),
            'missing_skills': list(set(norm_skills2) - all_matches),
            'total_required': total_required,
            'total_found': len(all_matches)
        }

    def _find_semantic_skill_matches(self, skills1: List[str], skills2: List[str], threshold: float = 0.7) -> List[Dict[str, Any]]:
        """Find semantic matches between skills using embeddings."""
        if not skills1 or not skills2:
            return []
        
        matches = []
        
        # Encode skills
        skills1_embeddings = self.embedding_model.encode(skills1)
        skills2_embeddings = self.embedding_model.encode(skills2)
        
        # Compute similarity matrix
        similarity_matrix = cosine_similarity(skills1_embeddings, skills2_embeddings)
        
        # Find matches above threshold
        for i, skill1 in enumerate(skills1):
            for j, skill2 in enumerate(skills2):
                similarity = similarity_matrix[i][j]
                if similarity >= threshold and skill1.lower() != skill2.lower():
                    matches.append({
                        'skill1': skill1,
                        'skill2': skill2,
                        'similarity': float(similarity),
                        'match_type': 'semantic'
                    })
        
        # Sort by similarity and remove duplicates
        matches = sorted(matches, key=lambda x: x['similarity'], reverse=True)
        
        # Remove lower-scoring matches for the same skill
        seen_skills1 = set()
        filtered_matches = []
        
        for match in matches:
            if match['skill1'] not in seen_skills1:
                filtered_matches.append(match)
                seen_skills1.add(match['skill1'])
        
        return filtered_matches

    def compute_experience_match(self, candidate_exp: Optional[float], required_exp: Optional[float]) -> Dict[str, Any]:
        """Compute experience match score."""
        if required_exp is None:
            return {'score': 1.0, 'status': 'not_specified'}
        
        if candidate_exp is None:
            return {'score': 0.0, 'status': 'not_found', 'gap': required_exp}
        
        if candidate_exp >= required_exp:
            # Bonus for exceeding requirements
            bonus = min((candidate_exp - required_exp) / required_exp * 0.2, 0.3)
            return {
                'score': min(1.0 + bonus, 1.0),
                'status': 'exceeds',
                'excess': candidate_exp - required_exp
            }
        else:
            # Penalty for not meeting requirements
            gap = required_exp - candidate_exp
            score = max(0.0, 1.0 - (gap / required_exp))
            return {
                'score': score,
                'status': 'below',
                'gap': gap
            }

    def compute_education_match(self, candidate_education: List[str], required_education: List[str]) -> Dict[str, Any]:
        """Compute education match score."""
        if not required_education:
            return {'score': 1.0, 'status': 'not_specified'}
        
        if not candidate_education:
            return {'score': 0.0, 'status': 'not_found', 'missing': required_education}
        
        # Normalize education levels
        education_hierarchy = {
            'phd': 4, 'doctorate': 4,
            'master': 3, 'mba': 3, 'm.s.': 3, 'm.a.': 3, 'm.tech': 3, 'm.e.': 3,
            'bachelor': 2, 'b.s.': 2, 'b.a.': 2, 'b.tech': 2, 'b.e.': 2,
            'diploma': 1, 'certificate': 1
        }
        
        # Get highest education level for candidate
        candidate_level = 0
        for edu in candidate_education:
            for key, level in education_hierarchy.items():
                if key in edu.lower():
                    candidate_level = max(candidate_level, level)
        
        # Get required education level
        required_level = 0
        for edu in required_education:
            for key, level in education_hierarchy.items():
                if key in edu.lower():
                    required_level = max(required_level, level)
        
        if candidate_level >= required_level:
            return {'score': 1.0, 'status': 'meets_requirements'}
        else:
            # Partial score based on how close they are
            score = candidate_level / required_level if required_level > 0 else 0.0
            return {'score': score, 'status': 'below_requirements', 'gap': required_level - candidate_level}

    def extract_project_features(self, projects: List[Dict[str, Any]]) -> Dict[str, Any]:
        """Extract features from project descriptions."""
        if not projects:
            return {'score': 0.0, 'skill_diversity': 0.0, 'complexity_score': 0.0}
        
        all_technologies = []
        complexity_indicators = [
            'machine learning', 'deep learning', 'microservices', 'distributed systems',
            'real-time', 'scalable', 'high-performance', 'big data', 'cloud',
            'kubernetes', 'docker', 'api', 'database', 'full-stack'
        ]
        
        complexity_score = 0.0
        
        for project in projects:
            # Extract technologies
            technologies = project.get('technologies', [])
            all_technologies.extend(technologies)
            
            # Calculate complexity based on description
            description = project.get('description', '').lower()
            for indicator in complexity_indicators:
                if indicator in description:
                    complexity_score += 1
        
        # Calculate diversity of technologies
        unique_technologies = set(all_technologies)
        skill_diversity = len(unique_technologies) / 10.0  # Normalize to 0-1 scale
        
        # Overall project score
        project_score = min((len(projects) / 3.0) * 0.5 + skill_diversity * 0.3 + (complexity_score / 10.0) * 0.2, 1.0)
        
        return {
            'score': project_score,
            'skill_diversity': min(skill_diversity, 1.0),
            'complexity_score': min(complexity_score / 10.0, 1.0),
            'total_projects': len(projects),
            'unique_technologies': len(unique_technologies)
        }

    def compute_text_similarity(self, text1: str, text2: str) -> float:
        """Compute semantic similarity between two texts."""
        if not text1 or not text2:
            return 0.0
        
        embeddings = self.embedding_model.encode([text1, text2])
        similarity = cosine_similarity([embeddings[0]], [embeddings[1]])[0][0]
        return float(similarity)

    def find_similar_skills(self, skill: str, top_k: int = 5, threshold: float = 0.6) -> List[Dict[str, Any]]:
        """Find similar skills using the pre-computed skill embeddings."""
        if not self.skill_index or not self.skill_names:
            return []
        
        # Encode the input skill
        skill_embedding = self.embedding_model.encode([skill])
        skill_embedding = skill_embedding / np.linalg.norm(skill_embedding)
        
        # Search for similar skills
        similarities, indices = self.skill_index.search(skill_embedding.astype('float32'), top_k + 1)
        
        results = []
        for sim, idx in zip(similarities[0], indices[0]):
            if idx < len(self.skill_names):
                similar_skill = self.skill_names[idx]
                if similar_skill.lower() != skill.lower() and sim >= threshold:
                    results.append({
                        'skill': similar_skill,
                        'similarity': float(sim)
                    })
        
        return results[:top_k]

    def train_tfidf_vectorizer(self, texts: List[str]):
        """Train TF-IDF vectorizer on a corpus of texts."""
        if texts:
            self.tfidf_vectorizer.fit(texts)
            logger.info(f"Trained TF-IDF vectorizer on {len(texts)} documents")

    def get_feature_importance(self, text: str) -> Dict[str, float]:
        """Get feature importance scores for text."""
        if not hasattr(self.tfidf_vectorizer, 'vocabulary_'):
            return {}
        
        # Get TF-IDF scores
        tfidf_scores = self.tfidf_vectorizer.transform([text]).toarray()[0]
        feature_names = self.tfidf_vectorizer.get_feature_names_out()
        
        # Create feature importance dictionary
        importance = {}
        for i, score in enumerate(tfidf_scores):
            if score > 0:
                importance[feature_names[i]] = float(score)
        
        # Sort by importance
        return dict(sorted(importance.items(), key=lambda x: x[1], reverse=True))