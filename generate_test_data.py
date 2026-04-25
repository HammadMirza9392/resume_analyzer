"""
generate_test_data.py
Creates 4 sample PDF CVs and 4 matching job description .txt files
inside test_data/ for testing the Resume Analyzer.

  cv1_python_backend.pdf  <->  jd1_python_backend.txt   (~99% match)
  cv2_data_scientist.pdf  <->  jd2_data_scientist.txt   (~99% match)
  cv3_graphic_designer.pdf  <->  jd3_devops_engineer.txt (~20% match)
  cv4_marketing_manager.pdf <->  jd4_fullstack_js.txt    (~20% match)
"""

import os
from fpdf import FPDF
from fpdf.enums import XPos, YPos

OUT = os.path.join(os.path.dirname(__file__), "test_data")
os.makedirs(OUT, exist_ok=True)


# ── helpers ──────────────────────────────────────────────────────────────────

def make_pdf(filename: str, sections: list[tuple[str, str]]) -> None:
    """
    sections: list of (heading, body_text)
    Saves a PDF to test_data/<filename>.
    """
    pdf = FPDF()
    pdf.set_margins(20, 20, 20)
    pdf.add_page()

    for heading, body in sections:
        # Section heading
        pdf.set_font("Helvetica", "B", 13)
        pdf.set_text_color(30, 30, 30)
        pdf.cell(0, 8, heading, new_x=XPos.LMARGIN, new_y=YPos.NEXT)
        pdf.set_draw_color(180, 180, 180)
        pdf.line(20, pdf.get_y(), 190, pdf.get_y())
        pdf.ln(2)

        # Body text
        pdf.set_font("Helvetica", "", 10)
        pdf.set_text_color(60, 60, 60)
        pdf.multi_cell(0, 6, body)
        pdf.ln(4)

    path = os.path.join(OUT, filename)
    pdf.output(path)
    print(f"  Created: {path}")


def write_jd(filename: str, text: str) -> None:
    path = os.path.join(OUT, filename)
    with open(path, "w", encoding="utf-8") as f:
        f.write(text.strip())
    print(f"  Created: {path}")


# ── CV 1  -  Python Backend Developer (HIGH match) ────────────────────────────

CV1_SECTIONS = [
    ("Ali Hassan  -  Python Backend Developer",
     "Email: ali.hassan@email.com  |  Phone: +92-300-1234567\n"
     "GitHub: github.com/alihassan  |  LinkedIn: linkedin.com/in/alihassan\n"
     "Location: Lahore, Pakistan"),

    ("Professional Summary",
     "Experienced Python backend developer with 3 years building scalable REST APIs "
     "and web applications using Flask and Django. Skilled in PostgreSQL, MySQL, Redis, "
     "Docker, and Git. Strong background in agile and scrum methodologies. Passionate "
     "about clean code, test-driven development with pytest, and CI/CD pipelines using "
     "GitHub Actions and Jenkins. Familiar with microservices architecture and RESTful "
     "API design. Experienced deploying applications on AWS and Linux servers."),

    ("Technical Skills",
     "Languages:   Python, SQL, Bash\n"
     "Frameworks:  Flask, Django, FastAPI, Django REST Framework\n"
     "Databases:   PostgreSQL, MySQL, SQLite, Redis\n"
     "DevOps:      Docker, Git, GitHub, GitHub Actions, Jenkins, Linux, AWS\n"
     "Testing:     pytest, unittest\n"
     "Other:       REST APIs, JSON, agile, scrum, microservices, CI/CD, celery, redis"),

    ("Work Experience",
     "Backend Developer  -  TechSoft Pvt Ltd, Lahore  (2022 - Present)\n"
     "- Designed and built REST APIs using Flask and Django REST Framework serving 50k+ users.\n"
     "- Optimized PostgreSQL queries, reducing average response time by 40%.\n"
     "- Containerized services with Docker and automated deployments via Jenkins CI/CD.\n"
     "- Integrated Redis caching layer, improving throughput by 35%.\n"
     "- Collaborated in agile scrum sprints, writing pytest unit and integration tests.\n"
     "- Deployed applications to AWS EC2 and managed Linux server configurations.\n\n"
     "Junior Python Developer  -  CodeBase Solutions, Lahore  (2021 - 2022)\n"
     "- Built internal Flask microservices and REST APIs for data processing pipelines.\n"
     "- Wrote SQL queries for MySQL and PostgreSQL databases.\n"
     "- Maintained Git repositories and participated in code reviews."),

    ("Projects",
     "Inventory Management System (Flask, PostgreSQL, Docker)\n"
     "- Full REST API backend with role-based access, JWT authentication, and Redis caching.\n\n"
     "Task Automation Bot (Python, Celery, Redis)\n"
     "- Asynchronous task queue using Celery and Redis for scheduled background jobs."),

    ("Education",
     "BS Computer Science  -  University of the Punjab, Lahore  (2017 - 2021)\n"
     "Relevant courses: Data Structures, Algorithms, Database Systems, Web Development"),

    ("Certifications",
     "- AWS Certified Developer - Associate\n"
     "- Python for Data Science  -  Coursera"),
]

JD1 = """
Job Title: Python Backend Developer

Company: NextGen Software House, Lahore

About the Role:
We are looking for a skilled Python Backend Developer to join our growing engineering team.
You will design, build, and maintain high-performance REST APIs and backend services using
Flask and Django. You will work in an agile scrum environment and contribute to our CI/CD
pipeline.

Key Responsibilities:
- Develop and maintain scalable REST APIs using Flask and Django REST Framework.
- Write clean, testable Python code with pytest and follow TDD practices.
- Design and optimize PostgreSQL and MySQL database schemas and queries.
- Containerize applications using Docker and manage CI/CD pipelines with Jenkins and GitHub Actions.
- Integrate Redis caching for performance optimization.
- Deploy and manage applications on AWS EC2 and Linux servers.
- Participate in agile scrum ceremonies (sprint planning, standups, retrospectives).
- Build and maintain microservices architecture.
- Use Git and GitHub for version control and code reviews.

Required Skills:
- Python (3+ years), Flask, Django, FastAPI
- PostgreSQL, MySQL, Redis
- Docker, Git, GitHub, Linux, AWS
- REST APIs, JSON, microservices
- pytest, unittest, TDD
- CI/CD pipelines: Jenkins, GitHub Actions
- Agile, scrum methodology
- Celery for asynchronous task queues

Nice to Have:
- Experience with Bash scripting
- Knowledge of SQLite for local development
- Familiarity with Django REST Framework and JWT authentication

Education:
- Bachelor's degree in Computer Science or related field

Experience:
- 2-4 years of professional Python backend development
"""

# ── CV 2  -  Data Scientist (HIGH match) ──────────────────────────────────────

CV2_SECTIONS = [
    ("Sara Khan  -  Data Scientist",
     "Email: sara.khan@email.com  |  Phone: +92-333-9876543\n"
     "GitHub: github.com/sarakh  |  LinkedIn: linkedin.com/in/sarakh\n"
     "Location: Karachi, Pakistan"),

    ("Professional Summary",
     "Data scientist with 4 years of experience in machine learning, deep learning, and NLP. "
     "Proficient in Python, scikit-learn, TensorFlow, PyTorch, pandas, and numpy. "
     "Strong background in data analysis, feature engineering, model training, and "
     "statistical analysis. Experienced with SQL, Jupyter notebooks, Matplotlib, and Seaborn "
     "for data visualization. Deployed machine learning models to production using Flask APIs "
     "and Docker. Familiar with computer vision, neural networks, LLMs, and MLflow for "
     "experiment tracking."),

    ("Technical Skills",
     "Languages:   Python, R, SQL\n"
     "ML/AI:       scikit-learn, TensorFlow, PyTorch, Keras, XGBoost, LightGBM\n"
     "NLP:         NLTK, spaCy, Hugging Face Transformers, LLM fine-tuning\n"
     "Data:        pandas, numpy, Matplotlib, Seaborn, Plotly\n"
     "Databases:   PostgreSQL, MySQL, SQLite, MongoDB\n"
     "Tools:       Jupyter, Git, Docker, Flask, MLflow, AWS SageMaker\n"
     "Other:       machine learning, deep learning, neural network, computer vision, "
     "             data analysis, data science, feature engineering, statistical analysis"),

    ("Work Experience",
     "Data Scientist  -  DataDriven Analytics, Karachi  (2021 - Present)\n"
     "- Built and deployed machine learning classification and regression models using scikit-learn.\n"
     "- Developed deep learning neural network models with TensorFlow and PyTorch for NLP tasks.\n"
     "- Performed data analysis and feature engineering on large datasets using pandas and numpy.\n"
     "- Implemented NLP pipelines using NLTK, spaCy, and Hugging Face Transformers.\n"
     "- Visualized insights with Matplotlib, Seaborn, and Plotly dashboards.\n"
     "- Tracked experiments and model versions using MLflow.\n"
     "- Deployed ML models as REST APIs with Flask and Docker on AWS SageMaker.\n\n"
     "Junior Data Analyst  -  Insight Corp, Karachi  (2020 - 2021)\n"
     "- Conducted statistical analysis and data analysis using Python and SQL.\n"
     "- Built predictive models with scikit-learn and XGBoost.\n"
     "- Created data visualizations and reports using Matplotlib and Jupyter notebooks."),

    ("Projects",
     "Sentiment Analysis Engine (Python, NLTK, Transformers, Flask)\n"
     "- NLP pipeline classifying customer reviews using fine-tuned BERT; deployed as Flask API.\n\n"
     "Image Classification System (PyTorch, CNN, Docker)\n"
     "- Computer vision deep learning model achieving 94% accuracy on custom dataset."),

    ("Education",
     "MS Data Science  -  IBA Karachi  (2018 - 2020)\n"
     "BS Statistics  -  University of Karachi  (2014 - 2018)"),

    ("Certifications",
     "- TensorFlow Developer Certificate  -  Google\n"
     "- Machine Learning Specialization  -  Coursera (Andrew Ng)\n"
     "- AWS Certified Machine Learning - Specialty"),
]

JD2 = """
Job Title: Data Scientist

Company: Analytics Vision, Karachi

About the Role:
We are seeking a talented Data Scientist to join our AI and machine learning team.
You will work on building, training, and deploying machine learning and deep learning models
to solve real-world business problems. You will work closely with data engineers and
product teams.

Key Responsibilities:
- Design and build machine learning and deep learning models using scikit-learn, TensorFlow, and PyTorch.
- Perform data analysis, statistical analysis, and feature engineering on large structured and
  unstructured datasets using pandas and numpy.
- Develop NLP pipelines using NLTK, spaCy, and Hugging Face Transformers.
- Build computer vision and neural network solutions for classification and detection tasks.
- Visualize data insights using Matplotlib, Seaborn, and Plotly.
- Deploy machine learning models as REST APIs using Flask and Docker.
- Track ML experiments and model versions with MLflow.
- Work with AWS SageMaker for cloud-based model training and deployment.
- Write clean, reproducible code in Python using Jupyter notebooks and Git.

Required Skills:
- Python, R, SQL
- scikit-learn, TensorFlow, PyTorch, Keras, XGBoost, LightGBM
- pandas, numpy, Matplotlib, Seaborn, Plotly
- NLP: NLTK, spaCy, Hugging Face Transformers, LLM fine-tuning
- Computer vision, deep learning, neural networks
- Data analysis, feature engineering, statistical analysis
- PostgreSQL, MySQL, MongoDB
- Jupyter, Git, Docker, Flask, MLflow
- AWS SageMaker

Education:
- Master's degree in Data Science, Statistics, Computer Science, or related field

Experience:
- 3-5 years in data science, machine learning, or AI roles
"""

# ── CV 3  -  Graphic Designer (LOW match vs DevOps JD) ────────────────────────

CV3_SECTIONS = [
    ("Fatima Noor  -  Graphic Designer & Visual Artist",
     "Email: fatima.noor@email.com  |  Phone: +92-321-5556789\n"
     "Portfolio: behance.net/fatimanoor  |  Instagram: @fatimadesigns\n"
     "Location: Islamabad, Pakistan"),

    ("Professional Summary",
     "Creative graphic designer with 5 years of experience in visual identity, branding, "
     "print design, and digital illustration. Expert in Adobe Photoshop, Illustrator, and "
     "InDesign. Skilled in Figma and Adobe XD for UI mockups and wireframing. Passionate "
     "about typography, color theory, and layout design. Experience working with marketing "
     "teams on advertising campaigns, social media graphics, and brand guidelines."),

    ("Technical Skills",
     "Design Software: Adobe Photoshop, Adobe Illustrator, Adobe InDesign, Adobe XD\n"
     "UI/UX Tools:    Figma, Sketch, Zeplin\n"
     "Other Tools:    Canva, CorelDRAW, Procreate, After Effects\n"
     "Skills:         Typography, Color Theory, Branding, Logo Design, Print Design,\n"
     "                Illustration, Social Media Graphics, Advertising, Packaging Design\n"
     "Office:         Microsoft Office, Google Workspace"),

    ("Work Experience",
     "Senior Graphic Designer  -  CreativeHub Agency, Islamabad  (2021 - Present)\n"
     "- Designed brand identities and logo packages for 30+ clients across retail and hospitality.\n"
     "- Created marketing materials: brochures, flyers, posters, and packaging using InDesign.\n"
     "- Produced social media graphic templates in Photoshop and Illustrator.\n"
     "- Developed UI mockups and wireframes for mobile apps using Figma.\n"
     "- Collaborated with copywriters and marketing managers on advertising campaigns.\n\n"
     "Graphic Designer  -  PrintMaster Studios, Islamabad  (2019 - 2021)\n"
     "- Designed print layouts for magazines, catalogues, and annual reports using InDesign.\n"
     "- Created vector illustrations and icons in Adobe Illustrator.\n"
     "- Managed typography and color consistency across brand guidelines."),

    ("Projects",
     "Retail Brand Identity  -  FreshMart Superstore\n"
     "- Complete visual identity: logo, typography system, color palette, packaging, signage.\n\n"
     "Mobile App UI Design  -  RideEasy App\n"
     "- End-to-end UI design in Figma with interactive prototype and design system."),

    ("Education",
     "BFA Graphic Design  -  Beaconhouse National University, Lahore  (2015 - 2019)"),

    ("Certifications",
     "- Adobe Certified Professional  -  Photoshop\n"
     "- Google UX Design Certificate  -  Coursera"),
]

JD3 = """
Job Title: DevOps / Cloud Engineer

Company: CloudStack Technologies, Islamabad

About the Role:
We are looking for an experienced DevOps Engineer to manage and scale our cloud infrastructure.
You will automate deployments, maintain CI/CD pipelines, and ensure the reliability and security
of our Kubernetes clusters and AWS environments.

Key Responsibilities:
- Design, implement, and maintain CI/CD pipelines using Jenkins, GitHub Actions, and GitLab CI.
- Manage Kubernetes clusters (EKS, GKE) and containerize applications with Docker.
- Provision and manage cloud infrastructure on AWS using Terraform and CloudFormation.
- Write automation scripts in Python, Bash, and PowerShell for infrastructure management.
- Monitor system health using Prometheus, Grafana, and ELK Stack.
- Configure and manage Linux servers (Ubuntu, CentOS) and networking components.
- Implement infrastructure security best practices and IAM policies on AWS and Azure.
- Manage container orchestration with Kubernetes, Helm charts, and service meshes.
- Collaborate with development teams to improve deployment processes and system reliability.

Required Skills:
- AWS, Azure, GCP cloud platforms
- Docker, Kubernetes, Helm
- Terraform, CloudFormation, Ansible
- Jenkins, GitHub Actions, GitLab CI  -  CI/CD pipelines
- Linux (Ubuntu, CentOS), Bash scripting
- Python scripting for automation
- Prometheus, Grafana, ELK Stack monitoring
- Networking: VPC, subnets, load balancers, DNS
- Git, version control

Education:
- Bachelor's degree in Computer Science, IT, or related field

Experience:
- 3+ years in DevOps, SRE, or cloud engineering roles

Certifications Preferred:
- AWS Solutions Architect
- Certified Kubernetes Administrator (CKA)
- HashiCorp Terraform Associate
"""

# ── CV 4  -  Marketing Manager (LOW match vs Full-Stack JS JD) ────────────────

CV4_SECTIONS = [
    ("Omar Siddiqui  -  Marketing Manager",
     "Email: omar.siddiqui@email.com  |  Phone: +92-345-7891234\n"
     "LinkedIn: linkedin.com/in/omarsiddiqui\n"
     "Location: Karachi, Pakistan"),

    ("Professional Summary",
     "Results-driven marketing manager with 6 years of experience in digital marketing, "
     "brand management, and content strategy. Proven track record in SEO, social media "
     "marketing, Google Ads, and email marketing campaigns. Strong skills in market research, "
     "consumer behavior analysis, and campaign performance tracking using Google Analytics and "
     "HubSpot. Experience leading cross-functional teams and managing marketing budgets."),

    ("Technical Skills",
     "Marketing Tools:  Google Analytics, HubSpot, Mailchimp, SEMrush, Ahrefs\n"
     "Advertising:      Google Ads, Facebook Ads Manager, LinkedIn Ads\n"
     "Content:          Content Strategy, Copywriting, SEO, Blog Management\n"
     "Social Media:     Instagram, Facebook, LinkedIn, Twitter, TikTok\n"
     "Design:           Canva, Adobe Photoshop (basic)\n"
     "Office:           Microsoft Office, Google Workspace, Slack, Trello"),

    ("Work Experience",
     "Marketing Manager  -  BrandBoost Agency, Karachi  (2021 - Present)\n"
     "- Led digital marketing campaigns for 15+ clients achieving average 45% increase in leads.\n"
     "- Managed SEO strategy improving organic search rankings and website traffic by 60%.\n"
     "- Oversaw Google Ads and Facebook Ads campaigns with combined monthly budget of $50k.\n"
     "- Developed content strategy and brand guidelines for product launches.\n"
     "- Analyzed campaign performance using Google Analytics and HubSpot dashboards.\n"
     "- Managed a team of 5 content writers and social media specialists.\n\n"
     "Digital Marketing Specialist  -  GrowthHive, Karachi  (2018 - 2021)\n"
     "- Executed email marketing campaigns using Mailchimp with 28% average open rate.\n"
     "- Conducted SEO audits and keyword research using SEMrush and Ahrefs.\n"
     "- Created and managed social media content calendars for brand awareness campaigns."),

    ("Projects",
     "Product Launch Campaign  -  EcoWear Fashion Brand\n"
     "- Planned and executed 360-degree marketing campaign: SEO, Google Ads, social media,\n"
     "  influencer marketing, and email. Generated 10,000+ leads in 30 days.\n\n"
     "SEO Overhaul  -  TechRetail.pk\n"
     "- Conducted full SEO audit, restructured content strategy, achieved #1 ranking for\n"
     "  20 target keywords within 6 months."),

    ("Education",
     "MBA Marketing  -  Institute of Business Administration, Karachi  (2016 - 2018)\n"
     "BBA  -  Karachi University  (2012 - 2016)"),

    ("Certifications",
     "- Google Ads Certified  -  Google\n"
     "- HubSpot Content Marketing Certification\n"
     "- Facebook Blueprint Certification"),
]

JD4 = """
Job Title: Full-Stack JavaScript Developer

Company: PixelForge Technologies, Karachi

About the Role:
We are hiring a Full-Stack JavaScript Developer to build and maintain modern web applications.
You will work across the entire stack  -  from React-based frontends to Node.js backends  - 
and deploy scalable applications on cloud infrastructure.

Key Responsibilities:
- Build responsive, performant frontend applications using React, Next.js, and TypeScript.
- Develop RESTful and GraphQL APIs using Node.js, Express, and NestJS.
- Design and manage databases: MongoDB, PostgreSQL, and Redis.
- Write clean, testable JavaScript and TypeScript code with Jest and React Testing Library.
- Implement state management using Redux, Zustand, or Context API.
- Integrate third-party APIs and payment gateways (Stripe, PayPal).
- Containerize applications with Docker and deploy using CI/CD pipelines on AWS.
- Optimize frontend performance: code splitting, lazy loading, and bundle optimization.
- Collaborate with designers to implement pixel-perfect UI from Figma designs.
- Use Git and GitHub for version control and code reviews.

Required Skills:
- JavaScript (ES6+), TypeScript
- React, Next.js, Vue.js
- Node.js, Express, NestJS
- MongoDB, PostgreSQL, Redis
- GraphQL, REST APIs
- HTML5, CSS3, Tailwind CSS
- Jest, React Testing Library
- Docker, AWS, CI/CD
- Git, GitHub
- Redux, state management

Education:
- Bachelor's degree in Computer Science, Software Engineering, or related field

Experience:
- 3+ years full-stack JavaScript/TypeScript development

Nice to Have:
- Experience with WebSockets or real-time applications
- Knowledge of microservices and serverless architecture
- Familiarity with React Native for mobile development
"""

# ── generate everything ───────────────────────────────────────────────────────

print("\nGenerating test CVs and job descriptions...\n")

make_pdf("cv1_python_backend.pdf", CV1_SECTIONS)
make_pdf("cv2_data_scientist.pdf", CV2_SECTIONS)
make_pdf("cv3_graphic_designer.pdf", CV3_SECTIONS)
make_pdf("cv4_marketing_manager.pdf", CV4_SECTIONS)

write_jd("jd1_python_backend.txt", JD1)
write_jd("jd2_data_scientist.txt", JD2)
write_jd("jd3_devops_engineer.txt", JD3)
write_jd("jd4_fullstack_js.txt", JD4)

print("\nDone! All 8 files saved to:", OUT)
print("\nExpected match scores:")
print("  cv1_python_backend.pdf  <->  jd1_python_backend.txt  =>  ~99%  (HIGH)")
print("  cv2_data_scientist.pdf  <->  jd2_data_scientist.txt  =>  ~99%  (HIGH)")
print("  cv3_graphic_designer.pdf  <->  jd3_devops_engineer.txt =>  ~20%  (LOW)")
print("  cv4_marketing_manager.pdf <->  jd4_fullstack_js.txt    =>  ~20%  (LOW)")
