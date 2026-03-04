"""Dribble AI - Agent 7: ATS Resume Analyzer.

Analyzes PDF resumes against target roles and provides skill gap analysis.
"""

import logging
from typing import Dict, List, Any
import PyPDF2
import io
import re

logger = logging.getLogger(__name__)

class ResumeAgent:
    """Agent 7: ATS Resume Analysis and matching."""

    # Keywords for common roles
    ROLE_KEYWORDS = {
        "software engineer": ["python", "java", "javascript", "dsa", "system design", "sql", "git", "aws", "docker", "react"],
        "data scientist": ["python", "r", "machine learning", "statistics", "sql", "pandas", "scipy", "deep learning", "nlp"],
        "data analyst": ["sql", "excel", "tableau", "power bi", "python", "statistics", "reporting"],
        "backend engineer": ["go", "node", "python", "postgresql", "redis", "microservices", "grpc", "scaling"],
        "frontend engineer": ["react", "vue", "typescript", "css", "html", "testing", "webpack", "responsive"],
    }

    def analyze_resume(self, pdf_bytes: bytes, target_role: str) -> Dict[str, Any]:
        """Extract text from PDF and compare with target role requirements."""
        text = self._extract_text(pdf_bytes)
        if not text:
            return {"error": "Could not extract text from resume."}

        target_role = (target_role or "Software Engineer").lower()
        keywords = self.ROLE_KEYWORDS.get(target_role, self.ROLE_KEYWORDS["software engineer"])
        
        found_keywords = []
        missing_keywords = []
        
        clean_text = text.lower()
        for kw in keywords:
            if re.search(rf'\b{re.escape(kw)}\b', clean_text):
                found_keywords.append(kw)
            else:
                missing_keywords.append(kw)

        score = (len(found_keywords) / len(keywords)) * 100 if keywords else 0
        
        return {
            "score": round(score, 1),
            "found_skills": found_keywords,
            "missing_skills": missing_keywords,
            "ats_compatibility": "High" if score > 75 else ("Medium" if score > 40 else "Low"),
            "advice": self._generate_advice(missing_keywords, score)
        }

    def _extract_text(self, pdf_bytes: bytes) -> str:
        try:
            reader = PyPDF2.PdfReader(io.BytesIO(pdf_bytes))
            text = ""
            for page in reader.pages:
                text += page.extract_text() + "\n"
            return text
        except Exception as e:
            logger.error(f"Resume extraction error: {e}")
            return ""

    def _generate_advice(self, missing: List[str], score: float) -> str:
        if score > 80:
            return "Excellent resume! Your profile matches the target role well. Ensure these skills are highlighted with impact-based metrics."
        if not missing:
            return "All key skills detected. Consider adding more project-specific details."
        
        top_missing = missing[:3]
        return f"To improve your ATS score, consider adding projects or certifications related to: {', '.join(top_missing)}. Your resume currently lacks these specific keywords favored by recruiters for this role."
