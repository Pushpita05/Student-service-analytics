#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Sun Mar 16 12:31:26 2025

@author: DM Group-16
"""

# Import necessary libraries
import sqlite3
from faker import Faker
import random
from datetime import datetime, timedelta
import csv

# ===============================================================================================
# ============= 1. Creating the required database tables using SQL Implementation================
# ===============================================================================================

# Create a connection to the SQLite database (or create one if it doesn't exist)
conn = sqlite3.connect('astron_database_1.db')

# Create a cursor object to execute SQL commands
cursor = conn.cursor()

# Drop tables if they already exist (for clean re-execution)
cursor.executescript('''
DROP TABLE IF EXISTS Student_Feedback;
DROP TABLE IF EXISTS Student_Participation_Records;
DROP TABLE IF EXISTS Career_Guidance;
DROP TABLE IF EXISTS University_Application;
DROP TABLE IF EXISTS Counselling_Session;
DROP TABLE IF EXISTS Counsellor;
DROP TABLE IF EXISTS Student;
''')

# Create Student Table
cursor.execute('''
CREATE TABLE Student (
    Student_ID TEXT PRIMARY KEY,
    Full_Name TEXT NOT NULL,
    Date_of_Birth DATE NOT NULL,
    Gender TEXT CHECK (Gender IN ('Male', 'Female', 'Other')),
    Course_of_Study TEXT NOT NULL,
    Academic_Year INTEGER CHECK (Academic_Year > 0),
    Contact_Email TEXT UNIQUE NOT NULL,
    Special_Needs TEXT,
    Service_Opted TEXT NOT NULL CHECK (Service_Opted IN ('Career', 'Academic'))
);
''')

# Create Counsellor Table
cursor.execute('''
CREATE TABLE Counsellor (
    Counsellor_ID TEXT PRIMARY KEY,
    Full_Name TEXT NOT NULL,
    Specialisation TEXT CHECK (Specialisation IN ('Academic', 'Career')),
    Years_of_Experience INTEGER CHECK (Years_of_Experience >= 0),
    Contact_Email TEXT UNIQUE NOT NULL
);
''')

# Create Counselling Session Table
cursor.execute('''
CREATE TABLE Counselling_Session (
    Session_ID TEXT PRIMARY KEY,
    Student_ID TEXT NOT NULL,
    Counsellor_ID TEXT NOT NULL,
    Session_Date DATE NOT NULL,
    Session_Type TEXT CHECK (Session_Type IN ('Academic', 'Career')),
    Notes TEXT,
    Follow_Up TEXT CHECK (Follow_Up IN ('Y', 'N')),
    FOREIGN KEY (Student_ID) REFERENCES Student(Student_ID) ON DELETE CASCADE,
    FOREIGN KEY (Counsellor_ID) REFERENCES Counsellor(Counsellor_ID) ON DELETE SET NULL
);
''')

# Create University Application Table
cursor.execute('''
CREATE TABLE University_Application (
    Application_ID TEXT PRIMARY KEY,
    Student_ID TEXT NOT NULL,
    University_Name TEXT NOT NULL,
    Program_Applied TEXT NOT NULL,
    Order_of_Preference INTEGER CHECK (Order_of_Preference > 0),
    Application_Date DATE NOT NULL,
    Application_Status TEXT CHECK (Application_Status IN ('Submitted', 'In Progress', 'Accepted', 'Rejected')),
    Deadline DATE NOT NULL,
    FOREIGN KEY (Student_ID) REFERENCES Student(Student_ID) ON DELETE CASCADE
);
''')

# Create Career Guidance Table
cursor.execute('''
CREATE TABLE Career_Guidance (
    Career_ID INTEGER PRIMARY KEY AUTOINCREMENT,
    Student_ID TEXT NOT NULL,
    Industry_of_Interest TEXT NOT NULL,
    Internship_Completed TEXT CHECK (Internship_Completed IN ('Y', 'N')),
    Internship_Company TEXT,
    Internship_Duration INTEGER CHECK (Internship_Duration >= 0),
    Previous_Work_Experience TEXT CHECK (Previous_Work_Experience IN ('Y', 'N')),
    Work_Experience_Years INTEGER CHECK (Work_Experience_Years >= 0),
    Placed_At_Job_After_Joining TEXT CHECK (Placed_At_Job_After_Joining IN ('Y', 'N')),
    Industry_Placed_At TEXT,
    Job_Title TEXT,
    FOREIGN KEY (Student_ID) REFERENCES Student(Student_ID) ON DELETE CASCADE
);
''')

# Create Student Participation Records Table
cursor.execute('''
CREATE TABLE Student_Participation_Records (
    Engagement_ID TEXT PRIMARY KEY,
    Student_ID TEXT NOT NULL,
    Graduated TEXT NOT NULL CHECK (Graduated IN ('Y', 'N')),
    Time_Period TEXT NOT NULL,
    Attendance_Count INTEGER CHECK (Attendance_Count >= 0),
    Last_Attendance_Date DATE,
    Program_Engagement_Score REAL CHECK (Program_Engagement_Score BETWEEN 0 AND 10),
    FOREIGN KEY (Student_ID) REFERENCES Student(Student_ID) ON DELETE CASCADE
);
''')

# Create Student Feedback Table
cursor.execute('''
CREATE TABLE Student_Feedback (
    Evaluation_ID TEXT PRIMARY KEY,
    Session_ID TEXT NOT NULL,
    Student_ID TEXT NOT NULL,
    Counsellor_ID TEXT NOT NULL,
    Success_Rate REAL CHECK (Success_Rate BETWEEN 0 AND 100),
    Student_Feedback TEXT,
    Counsellor_Effectiveness_Rating INTEGER CHECK (Counsellor_Effectiveness_Rating BETWEEN 1 AND 5),
    FOREIGN KEY (Session_ID) REFERENCES Counselling_Session(Session_ID) ON DELETE CASCADE,
    FOREIGN KEY (Student_ID) REFERENCES Student(Student_ID) ON DELETE CASCADE,
    FOREIGN KEY (Counsellor_ID) REFERENCES Counsellor(Counsellor_ID) ON DELETE SET NULL
);
''')

# Commit changes and close the connection
conn.commit()
conn.close()

print("Database schema created successfully!")


# ===================================================================
# ================= 2. Generating data using Faker ==================
# ===================================================================

# Initialize Faker
fake = Faker()

# Connect to the SQLite database
conn = sqlite3.connect('astron_database_1.db')
cursor = conn.cursor()


# Number of records to generate
NUM_STUDENTS = 1200
NUM_COUNSELLORS = 510
NUM_SESSIONS = random.randint(1400, 1600)
NUM_APPLICATIONS = random.randint(900, 1200)
NUM_CAREER_GUIDANCE = 600
NUM_ENGAGEMENTS = random.randint(900, 1100)
NUM_EVALUATIONS = NUM_SESSIONS

# List of realistic university names
UNIVERSITIES = [
    'Harvard University', 'Stanford University', 'MIT', 'University of Cambridge',
    'University of Oxford', 'California Institute of Technology', 'University of Chicago',
    'Princeton University', 'Yale University', 'Columbia University', 'Kings College London',
    'University of Warwick', 'University of Manchester', 'University of Southampton', 
    'Coventry University', 'University of California, Berkeley', 'University of California, Los Angeles (UCLA)',
    'Imperial College London', 'London School of Economics (LSE)', 'ETH Zurich', 'University of Toronto',
    'McGill University', 'University of British Columbia', 'University of Melbourne', 
    'Australian National University', 'University of Sydney', 'National University of Singapore (NUS)',
    'Peking University', 'Tsinghua University', 'Seoul National University', 
    'University of Tokyo', 'Kyoto University', 'University of Amsterdam', 
    'Technical University of Munich (TUM)', 'University of Copenhagen', 
    'University of Helsinki', 'University of Auckland', 'University of Cape Town',
    'University of Sao Paulo', 'University of Delhi', 'IIT Bombay', 'IIT Madras',
    'Carnegie Mellon University', 'Duke University', 'University of Pennsylvania',
    'Johns Hopkins University', 'Northwestern University', 'University of Michigan',
    'New York University (NYU)', 'University of Washington', 'University of Texas at Austin',
    'University of Edinburgh', 'University of Glasgow', 'University of Bristol',
    'Trinity College Dublin', 'University of St Andrews', 'University of Barcelona'
]


# ======= Meaningful Notes for Counselling Sessions based on session type =======

career_notes = [
    "Discussed job placement opportunities with the student.",
    "Explored internship options and companies with the student.",
    "Advised on building a professional resume for job applications.",
    "Explored potential career paths based on the student's major.",
    "Talked about the importance of networking for job opportunities.",
    "Discussed salary expectations and job market trends.",
    "Advised on the process for job interviews and interview preparation.",
    "Provided guidance on creating a LinkedIn profile to increase job visibility.",
    "Discussed the importance of industry certifications and relevant skills.",
    "Advised on balancing work-life expectations in the chosen career path.",
    "Reviewed the student's career goals and aligned them with market trends.",
    "Encouraged the student to attend career fairs and networking events.",
    "Provided insights on salary negotiation and understanding employment contracts.",
    "Discussed the pros and cons of different job offers and career options.",
    "Explored the possibility of further studies to enhance career prospects.",
    "Advised the student on managing workplace challenges and expectations.",
    "Encouraged the student to seek mentorship from experienced professionals."
]

academic_notes = [
    "Reviewed the student's academic progress and performance.",
    "Discussed course selection for the upcoming semester.",
    "Advised the student on how to improve study habits and time management.",
    "Talked about available academic resources for better performance.",
    "Reviewed the student's grades and provided recommendations for improvement.",
    "Discussed academic challenges and potential solutions.",
    "Encouraged the student to seek help for any academic difficulties.",
    "Discussed strategies for improving focus and reducing exam stress.",
    "Encouraged participation in study groups and peer learning sessions.",
    "Suggested effective note-taking techniques to improve retention.",
    "Advised the student on using online resources for supplemental learning.",
    "Encouraged the student to balance academic workload with extracurriculars.",
    "Explored potential research opportunities and project work.",
    "Suggested time management techniques for balancing multiple courses.",
    "Encouraged the student to seek professor feedback for performance improvement.",
    "Provided advice on preparing for academic presentations and assignments.",
    "Discussed the importance of maintaining a healthy work-study balance."
]



# ======= Feedback Groups for selection based on success rate and counsellor effectiveness rating =======

good_feedback = [
    "The session was insightful and very helpful.",
    "I received excellent advice on my career path.",
    "The counsellor was knowledgeable and provided valuable guidance.",
    "The session helped me understand my academic options better.",
    "Very satisfied with the counselling session.",
    "The counsellor was supportive and offered great insights.",
    "I feel more confident about my career choices now.",
    "The advice was practical and easy to apply.",
    "The counsellor gave detailed answers to all my questions.",
    "The session exceeded my expectations — very informative and clear.",
    "The session gave me a clear action plan to follow.",
    "I felt motivated and empowered after the session.",
    "The counsellor provided excellent industry insights.",
    "I learned valuable strategies to improve my career prospects.",
    "The session helped me identify my strengths and weaknesses.",
    "The counsellor's advice was tailored to my personal goals.",
    "I gained a new perspective on my career choices."
]

average_feedback = [
    "The session was useful but could have been more detailed.",
    "I received some good advice, but I expected more information.",
    "The counsellor provided helpful input, but the session was too short.",
    "It was a decent session, but it lacked depth.",
    "Some of my questions were answered, but not all.",
    "The session gave me a general idea, but more clarity is needed.",
    "The counsellor was helpful but could have engaged more.",
    "I expected more concrete advice on next steps.",
    "The session touched on key points but lacked follow-up details.",
    "The session felt rushed — more time would have helped.",
    "The counsellor's advice was good but somewhat generic.",
    "The session was informative but not very engaging.",
    "The advice was helpful, but I still have some doubts.",
    "The session provided a basic understanding but not enough depth.",
    "The counsellor gave good insights but missed some key points.",
    "It was a balanced session, but more personalization was needed.",
    "I found some parts helpful, but the session lacked structure."
]

not_so_good_feedback = [
    "The session was unstructured and confusing.",
    "I didn’t receive clear advice on my career options.",
    "The counsellor seemed distracted during the session.",
    "The session was not helpful and lacked proper guidance.",
    "I left the session feeling more confused than before.",
    "The advice given was not relevant to my situation.",
    "The counsellor did not seem prepared.",
    "The session felt like a waste of time.",
    "The counsellor gave vague answers to my questions.",
    "The session lacked focus and direction.",
    "I didn’t feel like the counsellor understood my goals.",
    "The advice was inconsistent and unclear.",
    "The session ended without any clear next steps.",
    "The counsellor seemed disengaged and uninterested.",
    "The advice was generic and not tailored to my needs.",
    "I left the session with more questions than answers.",
    "The counsellor seemed inexperienced and lacked confidence."
]


# ======= Generate data for Students table =======

student_ids = []  
student_birth_years = {}
student_services = {}

# Split evenly (50% Academic, 50% Career)
num_academic_students = NUM_STUDENTS // 2
num_career_students = NUM_STUDENTS - num_academic_students

for i in range(NUM_STUDENTS):
    full_name = fake.name()
    
    # Generate student ID as "S" followed by a 7-digit number
    student_id = f"S{random.randint(1000000, 9999999)}"
    while student_id in student_ids:
        student_id = f"S{random.randint(1000000, 9999999)}"
    
    student_ids.append(student_id)

    # Generate a unique email address
    base_email = full_name.replace(" ", "").lower()
    email = f"{base_email}{random.randint(1000, 9999)}@gmail.com"
    while email in [row[0] for row in cursor.execute("SELECT Contact_Email FROM Student")]:
        email = f"{base_email}{random.randint(1000, 9999)}@gmail.com"
    
    birth_date = fake.date_of_birth(minimum_age=18, maximum_age=30)
    student_birth_years[student_id] = birth_date.year
    
    # Assign service opted (Career/Academic)
    # First half = Academic, Second half = Career
    if i < num_academic_students:
        service_opted = 'Academic'
    else:
        service_opted = 'Career'

    student_services[student_id] = service_opted

    cursor.execute('''
        INSERT INTO Student (Student_ID, Full_Name, Date_of_Birth, Gender, Course_of_Study, Academic_Year, Contact_Email, Special_Needs, Service_Opted)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        student_id,
        full_name,
        birth_date.isoformat(),
        random.choice(['Male', 'Female', 'Other']),
        random.choice(['Business', 'Engineering', 'Arts', 'Science', 'Medical', 'Law', 'Economics', 'Psychology', 'Philosophy', 'Biotechnology']),
        random.randint(1, 4),
        email,
        random.choice(["None", "Vision Impairment", "Dyslexia", "Hearing Impairment", "Learning Disabilities", "Traumatic Brain Injury"]),
        service_opted
    ))

    
# ======= Generate data for Counsellors table =======

counsellor_ids = []  
assigned_pairs = []

# Split specialisation evenly (50% Academic, 50% Career)
num_academic_counsellors = NUM_COUNSELLORS // 2
num_career_counsellors = NUM_COUNSELLORS - num_academic_counsellors

for i in range(NUM_COUNSELLORS):
    full_name = fake.name()
    
    # Generate counsellor ID as "C" followed by a 5-digit number
    counsellor_id = f"C{random.randint(10000, 99999)}"
    while counsellor_id in counsellor_ids or cursor.execute("SELECT COUNT(*) FROM Counsellor WHERE Counsellor_ID = ?", (counsellor_id,)).fetchone()[0] > 0:
        counsellor_id = f"C{random.randint(10000, 99999)}"
    
    counsellor_ids.append(counsellor_id)

    # Generate a unique email address
    base_email = full_name.replace(" ", "").lower()
    email = f"{base_email}{random.randint(1000, 9999)}@gmail.com"
    while email in [row[0] for row in cursor.execute("SELECT Contact_Email FROM Counsellor")]:
        email = f"{base_email}{random.randint(1000, 9999)}@gmail.com"
    
    # Assign specialization and create consistent pairs
    # First half = Academic, Second half = Career
    if i < num_academic_counsellors:
        specialisation = 'Academic'
    else:
        specialisation = 'Career'

    cursor.execute('''
        INSERT INTO Counsellor (Counsellor_ID, Full_Name, Specialisation, Years_of_Experience, Contact_Email)
        VALUES (?, ?, ?, ?, ?)
    ''', (
        counsellor_id,
        full_name,
        specialisation,
        random.randint(1, 20),
        email
    ))

    
# ======= Generate data for Counselling Sessions table =======

session_ids = []  

# Split evenly → 60% Academic, 40% Career
num_academic_sessions = int(NUM_SESSIONS * 0.6)
num_career_sessions = NUM_SESSIONS - num_academic_sessions

# Track the number of academic and career sessions created
academic_session_count = 0
career_session_count = 0

# Ensure every student gets at least one session
for _ in range(NUM_SESSIONS):
    student_id = random.choice(student_ids)
    service_opted = student_services[student_id]

    if service_opted == 'Academic' and academic_session_count < num_academic_sessions:
        session_type = 'Academic'
        cursor.execute('SELECT Counsellor_ID FROM Counsellor WHERE Specialisation = "Academic"')
        academic_session_count += 1
    
    elif service_opted == 'Career' and career_session_count < num_career_sessions:
        session_type = 'Career'
        cursor.execute('SELECT Counsellor_ID FROM Counsellor WHERE Specialisation = "Career"')
        career_session_count += 1
    else:
        # If neither condition is met, skip to next iteration
        continue 

    # Fetch available counsellors
    available_counsellors = cursor.fetchall()
    if not available_counsellors:
        continue

    counsellor_id = random.choice(available_counsellors)[0]    
    
    # Generate session ID as "10-digit numeric integer separated by '-'"
    session_id = f"{random.randint(100000, 999999)}-{random.randint(1000, 9999)}"
    while session_id in session_ids:
        session_id = f"{random.randint(100000, 999999)}-{random.randint(1000, 9999)}"
    
    session_ids.append(session_id) 

    # Meaningful notes based on session type
    if session_type == 'Career':
        notes = random.choice(career_notes)  # Select from career notes
    else: 
        notes = random.choice(academic_notes)  # Select from academic notes
        
    cursor.execute('''
        INSERT INTO Counselling_Session (Session_ID, Student_ID, Counsellor_ID, Session_Date, Session_Type, Notes, Follow_Up)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (
        session_id,
        student_id,
        counsellor_id,
        fake.date_this_year().isoformat(),
        session_type,
        notes,
        random.choice(['Y', 'N'])  # Follow up required: Yes or No
    ))

    
# ======= Generate data for University Applications table =======

# Track used combinations to prevent duplicate university applications
used_applications = set()
used_undergrad = set()
used_postgrad = set()

# Track preference order for each student
preference_count = {}

for _ in range(NUM_APPLICATIONS):
    student_id = random.choice(student_ids)
    birth_year = student_birth_years[student_id]
    
    # Only allow students with academic service to apply for universities
    if student_services[student_id] != 'Academic':
        continue
    
    
    # Restrict allowed programs based on birth year
    if 2003 <= birth_year <= 2010:
        allowed_programs = ['BSc', 'BE', 'BCom', 'BBA', 'BA', 'BTech', 'BEd']  # Undergrad only
    elif birth_year < 2003:
        allowed_programs = ['MBA', 'MSc', 'PhD', 'ME', 'MTech', 'MPhil', 'MCom', 'MA']  # Postgrad only
    
    # Direct validation to avoid mismatched birth year
    if not allowed_programs:
        continue

    # Prevent undergrad vs postgrad conflict
    if student_id in used_undergrad:
        filtered_programs = [p for p in allowed_programs if p in ['BSc', 'BE', 'BCom', 'BBA', 'BA', 'BTech', 'BEd']]
    elif student_id in used_postgrad:
        filtered_programs = [p for p in allowed_programs if p in ['MBA', 'MSc', 'PhD', 'ME', 'MTech', 'MPhil', 'MCom', 'MA']]
    else:
        filtered_programs = allowed_programs

    # Choose program from filtered list
    if not filtered_programs:
        continue
    
    program = random.choice(filtered_programs)

    # Prevent the same student from applying for the same course in the same university
    university = random.choice(UNIVERSITIES)
    while (student_id, university, program) in used_applications:
        student_id = random.choice(student_ids)
        university = random.choice(UNIVERSITIES)
        program = random.choice(filtered_programs)

    used_applications.add((student_id, university, program))

    # Track undergrad vs postgrad application to prevent mixed applications
    if program in ['BSc', 'BE', 'BCom', 'BBA', 'BA', 'BTech', 'BEd']:
        used_undergrad.add(student_id)
    elif program in ['MBA', 'MSc', 'PhD', 'ME', 'MTech', 'MPhil', 'MCom', 'MA']:
        used_postgrad.add(student_id)

    # Generate unique Application ID
    while True:
        application_id = f"U{random.randint(10000, 99999)}"
        cursor.execute("SELECT COUNT(*) FROM University_Application WHERE Application_ID = ?", (application_id,))
        result = cursor.fetchone()
        if result and result[0] == 0:
            break  # If ID is unique, break the loop

    # Ensure application date is before the deadline (within 1 month to 1 year)
    application_date = fake.date_this_year().isoformat()
    deadline = (datetime.strptime(application_date, '%Y-%m-%d') + timedelta(days=random.randint(30, 365)))
    formatted_deadline = deadline.strftime("%Y-%m-%d") # Format the deadline to "YYYY-MM-DD" without time
    
    # 50% Good Acceptance, 30% Moderate, 20% Bad Outcome
    prob = random.random()
    if prob < 0.5:
        status = 'Accepted'
        preference_order = random.randint(1, 2)
    elif prob < 0.8:
        status = 'Accepted'
        preference_order = random.randint(3, 4)
    else:
        status = 'Rejected'
        preference_order = random.randint(5, 7)
        

    # Insert into University Application table
    cursor.execute('''
        INSERT INTO University_Application (Application_ID, Student_ID, University_Name, Program_Applied, Order_of_Preference, Application_Date, Application_Status, Deadline)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        application_id,
        student_id,
        university,
        program,
        preference_order,
        application_date,
        status,
        formatted_deadline
        
    ))



# ======= Generate data for Career Guidance table =======

# Track assigned career guidance to enforce 1:1 relationship
used_career_guidance = set()

career_ids = []

for student_id in student_ids:
    if student_services[student_id] != 'Career':
        continue
    
    career_id = random.randint(100000, 999999)
    while career_id in career_ids:
        career_id = random.randint(100000, 999999)
    
    career_ids.append(career_id)
    
    internship_completed = random.choice(['Y', 'N'])
    internship_company = fake.company() if internship_completed == 'Y' else 'None'
    internship_duration = random.randint(1, 12) if internship_completed == 'Y' else 'N/A'
    
    # Previous Work Experience Logic
    previous_work_experience = random.choice(['Y', 'N'])
    if previous_work_experience == 'Y':
        work_experience_years = random.randint(1, 10)  # Valid years of work experience
    else:
        work_experience_years = 'N/A'

    
    industry_of_interest = random.choice(['Finance', 'Technology', 'Healthcare', 'Education', 'Manufacturing', 'Energy', 'Telecommunications', 'Automotive', 'Hospitality'])
    
    # 40% Good Placement, 40% Moderate, 20% Bad Placement
    prob = random.random()
    if prob < 0.4:  # 40% GOOD
        placed_at_job_after_joining = 'Y'
        industry_placed_at = industry_of_interest
    elif prob < 0.8:  # 40% MODERATE
        placed_at_job_after_joining = 'Y'
        industry_placed_at = random.choice(['Retail', 'Aerospace', 'Construction', 'Media', 'Transportation', 'Entertainment'])
    else:  # 20% BAD
        placed_at_job_after_joining = 'N'
        industry_placed_at = 'N/A'
        
    # Generate Job Title only if placed at a job
    job_title = random.choice(['Analyst', 'Manager', 'Consultant', 'Engineer', 'Developer', 'Administrator', 'Executive', 'Team Leader']) if placed_at_job_after_joining == 'Y' else None
    
    cursor.execute('''
        INSERT INTO Career_Guidance (Career_ID, Student_ID, Industry_of_Interest, Internship_Completed, Internship_Company, Internship_Duration, Previous_Work_Experience, Work_Experience_Years, Placed_At_Job_After_Joining, Industry_Placed_At, Job_Title)
        VALUES (?, ?, ?, ?, ?, ?, ?, ?, ?, ?, ?)
    ''', (
        career_id,
        student_id,
        industry_of_interest,
        internship_completed,
        internship_company,
        internship_duration,
        previous_work_experience,
        work_experience_years,
        placed_at_job_after_joining,
        industry_placed_at,
        job_title
    ))


    # Mark student as having a career guidance record (1:1 relationship)
    used_career_guidance.add(student_id)
    

# ======= Generate data for Student Participation Records table =======

engagement_ids = []

# Function to generate the date range for the given time period
def get_date_range_for_time_period(time_period):
    start_date, end_date = None, None  # Initialize variables
    
    # Handle both 'Quarter-X' and 'Season term' formats
    if 'Quarter' in time_period:
        year, quarter = time_period.split(' Quarter-')
        year = int(year)
        quarter = int(quarter)
        
        if quarter == 1:
            start_date = datetime(year, 1, 1)
            end_date = datetime(year, 3, 31)
        elif quarter == 2:
            start_date = datetime(year, 4, 1)
            end_date = datetime(year, 6, 30)
        elif quarter == 3:
            start_date = datetime(year, 7, 1)
            end_date = datetime(year, 9, 30)
        elif quarter == 4:
            start_date = datetime(year, 10, 1)
            end_date = datetime(year, 12, 31)
    elif 'term' in time_period:
        year, season_term = time_period.split(' ', 1)  # Split by space to separate year and season term
        year = int(year)
        
        if 'Spring' in season_term:
            start_date = datetime(year, 3, 1)
            end_date = datetime(year, 5, 31)
        elif 'Summer' in season_term:
            start_date = datetime(year, 6, 1)
            end_date = datetime(year, 8, 31)
        elif 'Fall' in season_term:
            start_date = datetime(year, 9, 1)
            end_date = datetime(year, 11, 30)
    
    # Raise an error if start_date is still None, which means the time period format was unrecognized
    if start_date is None or end_date is None:
        raise ValueError(f"Unknown or invalid time period format: {time_period}")
    
    return start_date, end_date


for _ in range(NUM_ENGAGEMENTS):
    
    student_id = random.choice(student_ids)

    # Assign service opted (Career/Academic)
    service_opted = student_services[student_id]  # This should already have been set
    
    # Determine graduation status based on service opted
    graduated = 'Y' if service_opted == 'Career' else 'N'
    
    # Determine time period format based on graduation status
    if graduated == 'Y':
        year = random.randint(2022, 2025)
        time_period = f"{year} Quarter-{random.randint(1, 4)}"
    else:
        year = random.randint(2022, 2025)
        time_period = f"{year} {random.choice(['Spring', 'Summer', 'Fall'])} term"
    
    # Generate unique Engagement ID
    engagement_id = f"P{random.randint(1000, 9999)}"
    while engagement_id in engagement_ids:
        engagement_id = f"P{random.randint(1000, 9999)}"
    
    engagement_ids.append(engagement_id)
        
        
    # Ensure direct proportionality between attendance and engagement score
    attendance_count = random.randint(0, 10)
    if attendance_count <= 3:
        program_engagement_score = round(random.uniform(0.0, 3.0), 2)  # Low attendance → Low engagement score
    elif attendance_count <= 7:
        program_engagement_score = round(random.uniform(3.1, 7.0), 2)  # Medium attendance → Medium engagement score
    else:
        program_engagement_score = round(random.uniform(7.1, 10.0), 2)  # High attendance → High engagement score

    # Get the date range based on time period
    start_date, end_date = get_date_range_for_time_period(time_period)
    
    # Generate a random attendance date within the time period
    attendance_date = start_date + timedelta(days=random.randint(0, (end_date - start_date).days))
    # Format the date to "YYYY-MM-DD" without time
    formatted_attendance_date = attendance_date.strftime("%Y-%m-%d")

    cursor.execute('''
    INSERT INTO Student_Participation_Records (Engagement_ID, Student_ID, Graduated, Time_Period, Attendance_Count, Last_Attendance_Date, Program_Engagement_Score)
    VALUES (?, ?, ?, ?, ?, ?, ?)
''', (
    engagement_id,
    student_id,
    graduated,
    time_period,
    attendance_count,
    formatted_attendance_date,
    program_engagement_score
))
    


# ======= Generate data for Student Feedback table =======

evaluation_ids = []

# Fetch existing session, student, and counsellor details from Counselling_Session table
cursor.execute("SELECT Session_ID, Student_ID, Counsellor_ID FROM Counselling_Session")
available_sessions = cursor.fetchall()

# Limit the number of evaluations to the number of available sessions
num_evaluations = min(NUM_EVALUATIONS, len(available_sessions))

for _ in range(num_evaluations):
    evaluation_id = f"E{random.randint(100000, 999999)}"
    while evaluation_id in evaluation_ids:
        evaluation_id = f"E{random.randint(100000, 999999)}"
    
    evaluation_ids.append(evaluation_id)
    
    # Pick a unique session ID and remove it from the available list
    session = available_sessions.pop(random.randint(0, len(available_sessions) - 1))
    
    session_id, student_id, counsellor_id = session  # Unpack the session tuple
    
    # 50% Good Feedback, 30% Moderate Feedback, 20% Bad Feedback
    prob = random.random()
    if prob < 0.5:  # 50% GOOD
        success_rate = round(random.uniform(81, 100), 2)  # High success rate
        effectiveness = random.randint(4, 5)  # High effectiveness
        feedback = random.choice(good_feedback)
    elif prob < 0.8:  # 30% MODERATE
        success_rate = round(random.uniform(40, 80), 2)  # Moderate success rate
        effectiveness = random.randint(2, 3)  # Medium effectiveness
        feedback = random.choice(average_feedback)
    else:  # 20% BAD
        success_rate = round(random.uniform(0, 39), 2)  # Low success rate
        effectiveness = random.randint(1, 2)  # Low effectiveness
        feedback = random.choice(not_so_good_feedback)
    
    cursor.execute('''
        INSERT INTO Student_Feedback (Evaluation_ID, Session_ID, Student_ID, Counsellor_ID, Success_Rate, Student_Feedback, Counsellor_Effectiveness_Rating)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (
        evaluation_id,
        session_id,  # Use session_id from the session tuple
        student_id,
        counsellor_id,
        success_rate,
        feedback,
        effectiveness
    ))


# ======= Commit Changes and Close Connection =======

conn.commit()
conn.close()

print("Synthetic data generated successfully (following all conditions)!")


# =========================================================
# ======== 3. Exporting the tables to csv files ===========
# =========================================================

# Connect to the SQLite database
conn = sqlite3.connect('astron_database_1.db')
cursor = conn.cursor()

# Function to export table to CSV
def export_to_csv(table_name, csv_filename):
    cursor.execute(f"SELECT * FROM {table_name}")
    rows = cursor.fetchall()
    
    # Get column headers
    columns = [description[0] for description in cursor.description]
    
    # Write data to CSV file
    with open(csv_filename, mode='w', newline='') as file:
        writer = csv.writer(file)
        writer.writerow(columns)  # Write header
        writer.writerows(rows)  # Write data rows
    
    print(f"Data from {table_name} has been written to {csv_filename}")
    
# Export Student to CSV
export_to_csv('Student', 'student_details.csv')

# Export Counsellor to CSV
export_to_csv('Counsellor', 'counsellor_details.csv')

# Export Counselling_Session to CSV
export_to_csv('Counselling_Session', 'counselling_session_details.csv')

# Export University_Application to CSV
export_to_csv('University_Application', 'university_application_details .csv')

# Export Career_Guidance to CSV
export_to_csv('Career_Guidance', 'career_guidance_details.csv')

# Export Student_Participation_Records to CSV
export_to_csv('Student_Participation_Records', 'student_participation_records_details.csv')

# Export Student_Feedback to CSV
export_to_csv('Student_Feedback', 'student_feedback_details.csv')


# Close the connection
conn.close()


# =================================================================================
# ============== 4. Normalisation of tables to ensure data integrity ==============
# =================================================================================

# Import necessary libraries
import pandas as pd
import numpy as np
import os


# ======== Handling Null values from Career Guidance Table ===============

# Load data from Career Guidance CSV
file_path = 'career_guidance_details.csv'
df_career_guidance = pd.read_csv(file_path)

# Display the original table
print("Original Career Guidance Table:")
display(df_career_guidance)

# Replace None with 'N/A' for better readability
df_career_guidance['Job_Title'].fillna('N/A', inplace=True)
df_career_guidance['Industry_Placed_At'].fillna('N/A', inplace=True)
df_career_guidance['Internship_Company'].fillna('N/A', inplace=True)
df_career_guidance['Internship_Duration'].fillna('N/A', inplace=True)
df_career_guidance['Work_Experience_Years'].fillna('N/A', inplace=True)

# Display cleaned table
print("\n Cleaned Career Guidance Table:")
display(df_career_guidance)

# Save cleaned table back to CSV
df_career_guidance.to_csv('cleaned_career_guidance.csv', index=False)

# Delete Original Table
# remove the original CSV file
if os.path.exists(file_path):
    os.remove(file_path)
    print(f"\n Original file '{file_path}' deleted successfully!")


# ========= Splitting the Student Feedback Table into two to tackle 3NF violation ==========

# Load data from Feedback CSV
file_path = 'student_feedback_details.csv'
df_feedback = pd.read_csv(file_path)

# Display the original table
print("Original Feedback Table:")
display(df_feedback)

# Session_Feedback Table
# Generate a new feedback_id based on a random 5-digit number
session_feedback = df_feedback[['Session_ID', 'Student_ID', 'Counsellor_ID', 'Student_Feedback']].copy()

# Set to keep track of already generated feedback_ids
unique_feedback_ids = set()

# Create a unique feedback_id with random 5-digit numbers and format as 'F' followed by the 5-digit number
def generate_unique_feedback_id():
    while True:
        Feedback_ID = f'F{random.randint(10000, 99999)}'  # Generate random 5-digit feedback ID
        if Feedback_ID not in unique_feedback_ids:  # Check if it's unique
            unique_feedback_ids.add(Feedback_ID)  # Add to the set if unique
            return Feedback_ID

# Apply the unique feedback_id generator to each row
session_feedback['Feedback_ID'] = [generate_unique_feedback_id() for _ in range(len(session_feedback))]

# Reorder columns for better readability
session_feedback = session_feedback[['Feedback_ID', 'Session_ID', 'Student_ID', 'Counsellor_ID', 'Student_Feedback']]

# Save to CSV
session_feedback.to_csv('session_feedback.csv', index=False)

print("\n Session Feedback Table:")
display(session_feedback)

# Session_Rating Table
# Create Session_Rating Table
session_rating = df_feedback[['Evaluation_ID', 'Session_ID', 'Student_ID', 'Counsellor_ID', 'Success_Rate', 'Counsellor_Effectiveness_Rating']]

# Save to CSV
session_rating.to_csv('session_rating.csv', index=False)

print("\n Counsellor Performance Table:")
display(session_rating)

# Delete Original Table
# Drop the original table from memory
del df_feedback

# Optionally, remove the original CSV file
if os.path.exists(file_path):
    os.remove(file_path)
    print(f"\n Original file '{file_path}' deleted successfully!")
    

# ========== Creating separate University Table from University Applications table to tackle 1NF violation ===========

# Load data from University Application CSV
file_path = 'university_application_details .csv'
df_application = pd.read_csv(file_path)

# Display the original table
print("Original University Application Table:")
display(df_application)

# Create unique University Table
university = df_application[['University_Name']].drop_duplicates().reset_index(drop=True)

# Set to track existing university_ids to ensure uniqueness
unique_university_ids = set()

# Function to generate a unique university_id
def generate_unique_university_id():
    while True:
        University_ID = f'UNI{random.randint(100, 999)}'  # Generate random 3-digit ID
        if University_ID not in unique_university_ids:  # Check for uniqueness
            unique_university_ids.add(University_ID)  # Add to the set if unique
            return University_ID

# Apply the unique ID generator to each row
university['University_ID'] = [generate_unique_university_id() for _ in range(len(university))]

print("\n University Table:")
display(university)

# Save to CSV
university.to_csv('university_details.csv', index=False)


# Replace University_Name with University_ID
# Merge university_id into application table
df_application = df_application.merge(university, on='University_Name', how='left')

# Drop university_name column
df_application.drop('University_Name', axis=1, inplace=True)

# Reorder columns for better readability
df_application = df_application[['Application_ID', 'Student_ID', 'University_ID', 'Program_Applied', 'Order_of_Preference', 'Application_Date', 'Application_Status', 'Deadline']]

# Save to CSV
df_application.to_csv('normalized_university_application.csv', index=False)

print("\n Normalized University Application Table:")
display(df_application)

# Delete Original Table
# remove the original CSV file
if os.path.exists(file_path):
    os.remove(file_path)
    print(f"\n Original file '{file_path}' deleted successfully!")


# =====================================================================================================
# ============== 5. Creating New Tables for Normalised Data and Loading Data into Tables ==============
# =====================================================================================================


# ======= Connect to SQLite Database =======
conn = sqlite3.connect('astron_database_1.db')
cursor = conn.cursor()

# ======= Step 1: Create New Tables =======

# Create Session_Feedback Table
cursor.execute('''
CREATE TABLE IF NOT EXISTS Session_Feedback (
    Feedback_ID TEXT PRIMARY KEY,
    Session_ID TEXT NOT NULL,
    Student_ID TEXT NOT NULL,
    Counsellor_ID TEXT NOT NULL,
    Feedback_Text TEXT NOT NULL,
    FOREIGN KEY (Session_ID) REFERENCES Counselling_Session(Session_ID) ON DELETE CASCADE,
    FOREIGN KEY (Student_ID) REFERENCES Student(Student_ID) ON DELETE CASCADE,
    FOREIGN KEY (Counsellor_ID) REFERENCES Counsellor(Counsellor_ID) ON DELETE CASCADE
);
''')

# Create Session_Rating Table
cursor.execute('''
CREATE TABLE IF NOT EXISTS Session_Rating (
    Evaluation_ID TEXT PRIMARY KEY,
    Session_ID TEXT NOT NULL,
    Student_ID TEXT NOT NULL,
    Counsellor_ID TEXT NOT NULL,
    Success_Rate REAL CHECK (Success_Rate BETWEEN 0 AND 100),
    Counsellor_Effectiveness_Rating INTEGER CHECK (Counsellor_Effectiveness_Rating BETWEEN 1 AND 5),
    FOREIGN KEY (Session_ID) REFERENCES Counselling_Session(Session_ID) ON DELETE CASCADE,
    FOREIGN KEY (Student_ID) REFERENCES Student(Student_ID) ON DELETE CASCADE,
    FOREIGN KEY (Counsellor_ID) REFERENCES Counsellor(Counsellor_ID) ON DELETE CASCADE
);
''')

# Create University Table
cursor.execute('''
CREATE TABLE IF NOT EXISTS University (
    University_ID TEXT PRIMARY KEY,
    University_Name TEXT UNIQUE NOT NULL
);
''')

conn.commit()


# ====================== Step 2: Load Data into New Tables ======================

# -------- Load University Data --------
if os.path.exists('university_details.csv'):
    university = pd.read_csv('university_details.csv')
    university.to_sql('University', conn, if_exists='replace', index=False)
    print("University data loaded successfully")

# -------- Load Session_Feedback Data --------
if os.path.exists('session_feedback.csv'):
    session_feedback = pd.read_csv('session_feedback.csv')
    session_feedback.to_sql('Session_Feedback', conn, if_exists='replace', index=False)
    print("Session feedback data loaded successfully")

# -------- Load Session_Rating Data --------
if os.path.exists('session_rating.csv'):
    session_rating = pd.read_csv('session_rating.csv')
    session_rating.to_sql('Session_Rating', conn, if_exists='replace', index=False)
    print("Session rating data loaded successfully")


# ====================== Step 3: Update Existing Tables ======================

# -------- Update University_Application Table --------
# Add University_ID column (if not already added)
cursor.execute('''
    ALTER TABLE University_Application 
    ADD COLUMN University_ID TEXT;
''')

# Update University_Application table using University table
cursor.execute('''
    UPDATE University_Application
    SET University_ID = (
        SELECT University.University_ID 
        FROM University 
        WHERE University.University_Name = University_Application.University_Name
    );
''')

# Drop University_Name column (if needed)
cursor.execute('''
    CREATE TABLE University_Application_New AS 
    SELECT 
        Application_ID, 
        Student_ID, 
        University_ID, 
        Program_Applied, 
        Order_of_Preference, 
        Application_Date, 
        Application_Status, 
        Deadline
    FROM University_Application;
''')

# Remove the old table and rename the new one
cursor.execute('DROP TABLE IF EXISTS University_Application')
cursor.execute('ALTER TABLE University_Application_New RENAME TO University_Application')

print("University_Application table updated successfully")


# ====================== Step 4: Remove Old Tables ======================

# -------- Drop Old Student_Feedback Table --------
cursor.execute('DROP TABLE IF EXISTS Student_Feedback')
print("Old Student_Feedback table dropped successfully")

# ====================== Step 5: Commit and Close Connection ======================
conn.commit()
conn.close()

print("\n Database successfully updated with normalized data")


# ================== Extract the structure of tables and display them =================
# Connect to the SQLite database
conn = sqlite3.connect('astron_database_1.db')
cursor = conn.cursor()

cursor.execute("SELECT name FROM sqlite_master WHERE type='table';")
tables = cursor.fetchall()

for table_name in tables:
    print(f"Table: {table_name[0]}")
    cursor.execute(f"PRAGMA table_info({table_name[0]});")
    columns = cursor.fetchall()
    for col in columns:
        print(f"  Column: {col[1]}, Type: {col[2]}, NotNull: {col[3]}, DefaultVal: {col[4]}, PrimaryKey: {col[5]}")
    print("-" * 20)

conn.close()












