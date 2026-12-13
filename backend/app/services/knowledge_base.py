"""Shared career taxonomy, skills catalog, YouTube learning paths, and role definitions."""

SKILL_CATALOG: dict[str, dict] = {
    "Python": {"category": "Programming", "aliases": ["python", "python3", "py"]},
    "Java": {"category": "Programming", "aliases": ["java", "core java", "jdk"]},
    "JavaScript": {"category": "Programming", "aliases": ["javascript", "js", "es6", "ecmascript"]},
    "TypeScript": {"category": "Programming", "aliases": ["typescript", "ts"]},
    "C++": {"category": "Programming", "aliases": ["c++", "cpp"]},
    "SQL": {"category": "Database", "aliases": ["sql", "mysql", "postgresql", "postgres", "sqlite", "pl/sql", "t-sql"]},
    "NoSQL / MongoDB": {"category": "Database", "aliases": ["mongodb", "nosql", "dynamodb", "firebase"]},
    "Data Structures & Algorithms": {"category": "DSA", "aliases": ["dsa", "data structures", "algorithms", "leetcode", "competitive programming"]},
    "Object-Oriented Programming": {"category": "Core CS", "aliases": ["oop", "oops", "object oriented", "object-oriented"]},
    "React": {"category": "Web Development", "aliases": ["react", "reactjs", "react.js", "next.js", "nextjs"]},
    "HTML & CSS": {"category": "Web Development", "aliases": ["html", "html5", "css", "css3", "tailwind", "tailwindcss", "bootstrap"]},
    "Node.js": {"category": "Web Development", "aliases": ["node", "nodejs", "node.js", "express", "expressjs"]},
    "FastAPI / Flask / Django": {"category": "Backend", "aliases": ["fastapi", "flask", "django", "rest api", "restful", "spring boot"]},
    "Git & GitHub": {"category": "Tools", "aliases": ["git", "github", "gitlab", "version control"]},
    "Docker & Linux": {"category": "Cloud & DevOps", "aliases": ["docker", "linux", "kubernetes", "ci/cd", "aws", "azure", "gcp"]},
    "Machine Learning": {"category": "AI/ML", "aliases": ["machine learning", "ml", "scikit-learn", "sklearn", "regression", "classification"]},
    "Deep Learning & NLP": {"category": "AI/ML", "aliases": ["deep learning", "nlp", "pytorch", "tensorflow", "transformers", "llm", "nltk", "spacy"]},
    "Data Analysis & Pandas": {"category": "Data", "aliases": ["pandas", "numpy", "excel", "power bi", "tableau", "data analysis", "matplotlib"]},
    "Software Testing & QA": {"category": "Testing", "aliases": ["selenium", "pytest", "junit", "manual testing", "automation testing", "qa", "playwright", "postman"]},
    "System Design": {"category": "Architecture", "aliases": ["system design", "microservices", "caching", "redis", "kafka"]},
    "Communication & Soft Skills": {"category": "Communication", "aliases": ["communication", "leadership", "teamwork", "presentation", "agile", "scrum"]},
}

ROLE_PROFILES: dict[str, dict] = {
    "Software Developer": {
        "core_skills": ["Data Structures & Algorithms", "Object-Oriented Programming", "Python", "Java", "SQL", "Git & GitHub"],
        "bonus_skills": ["System Design", "FastAPI / Flask / Django", "Docker & Linux", "React"],
        "description": "Builds reliable backend/application systems with strong CS fundamentals, clean code, and problem-solving.",
        "avg_fresher_focus": "DSA, OOP, one primary language (Python/Java), SQL queries, and 2 solid projects.",
    },
    "Python Developer": {
        "core_skills": ["Python", "FastAPI / Flask / Django", "SQL", "Git & GitHub", "Object-Oriented Programming"],
        "bonus_skills": ["Docker & Linux", "Software Testing & QA", "Data Structures & Algorithms", "NoSQL / MongoDB"],
        "description": "Develops APIs, automation pipelines, and scalable backend services in the Python ecosystem.",
        "avg_fresher_focus": "Python internals, REST APIs with FastAPI/Django, Pytest, SQLAlchemy, and Git.",
    },
    "Full Stack Developer": {
        "core_skills": ["JavaScript", "React", "HTML & CSS", "Node.js", "SQL", "Git & GitHub"],
        "bonus_skills": ["TypeScript", "FastAPI / Flask / Django", "NoSQL / MongoDB", "Docker & Linux"],
        "description": "Owns end-to-end web applications from responsive frontend UIs to REST APIs and databases.",
        "avg_fresher_focus": "React state & hooks, REST APIs, database schema design, auth, and deployed full-stack apps.",
    },
    "Data Analyst": {
        "core_skills": ["SQL", "Python", "Data Analysis & Pandas", "Communication & Soft Skills"],
        "bonus_skills": ["Machine Learning", "Git & GitHub", "NoSQL / MongoDB"],
        "description": "Transforms raw datasets into actionable business insights using SQL, Python, and visual dashboards.",
        "avg_fresher_focus": "Complex SQL joins/window functions, Pandas data cleaning, EDA, and storytelling dashboards.",
    },
    "AI/ML Engineer": {
        "core_skills": ["Python", "Machine Learning", "Deep Learning & NLP", "Data Analysis & Pandas", "SQL"],
        "bonus_skills": ["FastAPI / Flask / Django", "Docker & Linux", "Git & GitHub", "Data Structures & Algorithms"],
        "description": "Designs, evaluates, and deploys predictive ML and NLP/LLM systems into production APIs.",
        "avg_fresher_focus": "Scikit-learn pipelines, feature engineering, NLP/PyTorch basics, and serving models via FastAPI.",
    },
    "Software Tester": {
        "core_skills": ["Software Testing & QA", "SQL", "Python", "Java", "Git & GitHub"],
        "bonus_skills": ["JavaScript", "Docker & Linux", "HTML & CSS"],
        "description": "Ensures software quality through test planning, API validation, and automated regression suites.",
        "avg_fresher_focus": "Test case design, Pytest/Selenium/Playwright automation, Postman API testing, and SQL verification.",
    },
    "SQL Developer": {
        "core_skills": ["SQL", "Data Analysis & Pandas", "Python", "Git & GitHub"],
        "bonus_skills": ["NoSQL / MongoDB", "FastAPI / Flask / Django", "Docker & Linux"],
        "description": "Architects relational schemas, optimizes queries/indexes, and builds reliable ETL & reporting pipelines.",
        "avg_fresher_focus": "Normalization, indexing, CTEs, window functions, stored procedures, and query tuning.",
    },
}

# Verified real public documentation & curated educational playlists (preserving original SkillBridge YouTube Paths feature)
LEARNING_RESOURCES: dict[str, list[dict]] = {
    "Python": [
        {"title": "Python Official Tutorial", "type": "Documentation", "provider": "docs.python.org", "url": "https://docs.python.org/3/tutorial/"},
        {"title": "CS50's Introduction to Programming with Python", "type": "YouTube", "provider": "CS50 / Harvard", "url": "https://www.youtube.com/playlist?list=PLhQjrBD2T3817j24-GogXmWqO5Q5vYy0V"},
        {"title": "Corey Schafer Python Programming Series", "type": "YouTube", "provider": "Corey Schafer", "url": "https://www.youtube.com/playlist?list=PL-osiE80TeTt2d9bfVyTiXJA-UTHn6WwU"},
    ],
    "Data Structures & Algorithms": [
        {"title": "NeetCode Roadmap & Explanations", "type": "Documentation", "provider": "neetcode.io", "url": "https://neetcode.io/roadmap"},
        {"title": "Striver's A2Z DSA Course Playlist", "type": "YouTube", "provider": "take U forward", "url": "https://www.youtube.com/playlist?list=PLgUwDviBIf0oF6QL8m22w1hIDC1vJ_BHz"},
        {"title": "Abdul Bari Algorithms Playlist", "type": "YouTube", "provider": "Abdul Bari", "url": "https://www.youtube.com/playlist?list=PLDN4rrl48XKpZkf03iYFl-O29szjTrs_O"},
    ],
    "SQL": [
        {"title": "PostgreSQL Official Tutorial", "type": "Documentation", "provider": "postgresql.org", "url": "https://www.postgresql.org/docs/current/tutorial.html"},
        {"title": "SQLBolt Interactive Lessons", "type": "Interactive", "provider": "sqlbolt.com", "url": "https://sqlbolt.com/"},
        {"title": "freeCodeCamp SQL Full Database Course", "type": "YouTube", "provider": "freeCodeCamp.org", "url": "https://www.youtube.com/watch?v=HXV3zeQKqGY"},
    ],
    "React": [
        {"title": "React Official Learn Docs", "type": "Documentation", "provider": "react.dev", "url": "https://react.dev/learn"},
        {"title": "Chai aur React / Hitesh Choudhary", "type": "YouTube", "provider": "Chai aur Code", "url": "https://www.youtube.com/playlist?list=PLu71SKxNbfoDqgPchmvIsL4hTnJIrtige"},
    ],
    "FastAPI / Flask / Django": [
        {"title": "FastAPI Official User Guide", "type": "Documentation", "provider": "fastapi.tiangolo.com", "url": "https://fastapi.tiangolo.com/tutorial/"},
        {"title": "freeCodeCamp FastAPI Full Course", "type": "YouTube", "provider": "freeCodeCamp.org", "url": "https://www.youtube.com/watch?v=0sOvCWFmrtA"},
    ],
    "Machine Learning": [
        {"title": "Scikit-learn Official User Guide", "type": "Documentation", "provider": "scikit-learn.org", "url": "https://scikit-learn.org/stable/user_guide.html"},
        {"title": "StatQuest Machine Learning Playlist", "type": "YouTube", "provider": "StatQuest with Josh Starmer", "url": "https://www.youtube.com/playlist?list=PLblh5JKOoLUICTaGLRoHQDuF_7q2GfuJF"},
    ],
    "Deep Learning & NLP": [
        {"title": "PyTorch Official Tutorials", "type": "Documentation", "provider": "pytorch.org", "url": "https://pytorch.org/tutorials/"},
        {"title": "Andrej Karpathy Neural Networks: Zero to Hero", "type": "YouTube", "provider": "Andrej Karpathy", "url": "https://www.youtube.com/playlist?list=PLAqhIrjkxbuWI23v9cThsA9GvCAUhRvKZ"},
    ],
    "Software Testing & QA": [
        {"title": "Pytest Official Getting Started", "type": "Documentation", "provider": "docs.pytest.org", "url": "https://docs.pytest.org/en/stable/getting-started.html"},
        {"title": "Playwright Official Docs", "type": "Documentation", "provider": "playwright.dev", "url": "https://playwright.dev/docs/intro"},
    ],
    "Git & GitHub": [
        {"title": "Pro Git Official Book", "type": "Documentation", "provider": "git-scm.com", "url": "https://git-scm.com/book/en/v2"},
        {"title": "freeCodeCamp Git & GitHub Crash Course", "type": "YouTube", "provider": "freeCodeCamp.org", "url": "https://www.youtube.com/watch?v=RGOj5yH7evk"},
    ],
    "Java": [
        {"title": "Oracle Java Tutorials", "type": "Documentation", "provider": "docs.oracle.com", "url": "https://docs.oracle.com/javase/tutorial/"},
        {"title": "Kunal Kushwaha Java + DSA Bootcamp", "type": "YouTube", "provider": "Kunal Kushwaha", "url": "https://www.youtube.com/playlist?list=PL9gnSGHSqcnr_DxHsP7AW9ftq0AtAyYqJ"},
    ],
    "JavaScript": [
        {"title": "MDN JavaScript Guide", "type": "Documentation", "provider": "developer.mozilla.org", "url": "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide"},
        {"title": "Namaste JavaScript Playlist", "type": "YouTube", "provider": "Akshay Saini", "url": "https://www.youtube.com/playlist?list=PLlasXeu85E9cQ32gLCvAvr9vNaUccPVNP"},
    ],
    "Node.js": [
        {"title": "Node.js Official Learn", "type": "Documentation", "provider": "nodejs.org", "url": "https://nodejs.org/en/learn/getting-started/introduction-to-nodejs"},
    ],
    "Data Analysis & Pandas": [
        {"title": "Pandas Official 10-Minute Guide", "type": "Documentation", "provider": "pandas.pydata.org", "url": "https://pandas.pydata.org/docs/user_guide/10min.html"},
        {"title": "Alex The Analyst Data Analyst Bootcamp", "type": "YouTube", "provider": "Alex The Analyst", "url": "https://www.youtube.com/playlist?list=PLUaB-1hjhk8FE_XZ87vPPSfHqb6OcM0cF"},
    ],
    "Docker & Linux": [
        {"title": "Docker Official Get Started", "type": "Documentation", "provider": "docs.docker.com", "url": "https://docs.docker.com/get-started/"},
    ],
    "System Design": [
        {"title": "System Design Primer (GitHub)", "type": "Documentation", "provider": "github.com/donnemartin", "url": "https://github.com/donnemartin/system-design-primer"},
    ],
}

SKILL_DEPENDENCIES: dict[str, list[str]] = {
    "Python": [],
    "Java": [],
    "JavaScript": ["HTML & CSS"],
    "HTML & CSS": [],
    "SQL": [],
    "Git & GitHub": [],
    "Object-Oriented Programming": ["Python", "Java"],
    "Data Structures & Algorithms": ["Object-Oriented Programming"],
    "React": ["JavaScript", "HTML & CSS"],
    "Node.js": ["JavaScript"],
    "FastAPI / Flask / Django": ["Python", "SQL"],
    "Data Analysis & Pandas": ["Python", "SQL"],
    "Machine Learning": ["Python", "Data Analysis & Pandas"],
    "Deep Learning & NLP": ["Machine Learning"],
    "Software Testing & QA": ["Python", "SQL"],
    "Docker & Linux": ["Git & GitHub"],
    "System Design": ["Data Structures & Algorithms", "SQL", "FastAPI / Flask / Django"],
}

