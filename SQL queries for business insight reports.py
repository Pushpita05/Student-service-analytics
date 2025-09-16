#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
Created on Sat Mar 15 18:55:16 2025

@author: DM Group-16
"""

import sqlite3
import pandas as pd

# Connect to SQLite database
conn = sqlite3.connect("astron_database_1.db")
cursor = conn.cursor()

# Function to execute SQL queries and display results
def execute_query(query, conn):
    df = pd.read_sql_query(query, conn)
    print(df)
    return df

# 1. Identify counsellors with highest engagement and effectiveness over time
query_1 = """
SELECT 
    sr.Counsellor_ID,
    c.Full_Name AS Counsellor_Name,
    strftime('%Y', cs.Session_Date) AS Year,
    cs.Session_Type,
    COUNT(cs.Session_ID) AS Total_Sessions_Conducted,
    ROUND(AVG(sr.Success_Rate), 2) AS Avg_Success_Rate,
    ROUND(AVG(sr.Counsellor_Effectiveness_Rating), 2) AS Avg_Effectiveness_Rating
FROM session_rating sr
JOIN counsellor c ON sr.Counsellor_ID = c.Counsellor_ID
JOIN counselling_session cs ON sr.Session_ID = cs.Session_ID
GROUP BY sr.Counsellor_ID, c.Full_Name, Year, cs.Session_Type
ORDER BY Avg_Effectiveness_Rating DESC, Total_Sessions_Conducted DESC;
"""
counsellor_performance_df = execute_query(query_1, conn)

# 2. Compare acceptance rates over time by program and university
query_2 = """
SELECT 
    strftime('%Y', ua.Application_Date) AS Application_Year,
    ua.Program_Applied,
    u.University_Name,
    COUNT(ua.Application_ID) AS Total_Applications,
    SUM(CASE WHEN ua.Application_Status = 'Accepted' THEN 1 ELSE 0 END) AS Accepted_Count,
    ROUND(100.0 * SUM(CASE WHEN ua.Application_Status = 'Accepted' THEN 1 ELSE 0 END) / COUNT(ua.Application_ID), 2) AS Acceptance_Rate
FROM university_application ua
JOIN university u ON ua.University_ID = u.University_ID
GROUP BY Application_Year, ua.Program_Applied, u.University_Name
ORDER BY Application_Year ASC, Acceptance_Rate DESC;
"""
acceptance_trends_df = execute_query(query_2, conn)

# 3. Analyze job placement success rates by student background
query_3 = """
SELECT 
    s.Course_Of_Study,
    cg.Industry_Placed_At,
    COUNT(cg.Student_ID) AS Total_Students,
    SUM(CASE WHEN cg.Placed_At_Job_After_Joining = 'Y' THEN 1 ELSE 0 END) AS Job_Placed_Count,
    ROUND(100.0 * SUM(CASE WHEN cg.Placed_At_Job_After_Joining = 'Y' THEN 1 ELSE 0 END) / COUNT(cg.Student_ID), 2) AS Placement_Success_Rate
FROM career_guidance cg
JOIN student s ON cg.Student_ID = s.Student_ID
GROUP BY s.Course_Of_Study, cg.Industry_Placed_At
ORDER BY Placement_Success_Rate DESC;
"""
job_placement_df = execute_query(query_3, conn)

# 4. Identify most sought-after career fields
query_4 = """
SELECT 
    cg.Industry_of_Interest,
    COUNT(cg.Student_ID) AS Total_Students_Interested
FROM career_guidance cg
GROUP BY cg.Industry_of_Interest
ORDER BY Total_Students_Interested DESC
LIMIT 10;
"""
sought_after_careers_df = execute_query(query_4, conn)

# 5. Track correlation between student interests and job placements
query_5 = """
SELECT 
    cg.Industry_of_Interest,
    cg.Industry_Placed_At,
    COUNT(cg.Student_ID) AS Total_Students,
    SUM(CASE WHEN cg.Placed_At_Job_After_Joining = 'Y' THEN 1 ELSE 0 END) AS Job_Placed_Count,
    ROUND(100.0 * SUM(CASE WHEN cg.Placed_At_Job_After_Joining = 'Y' THEN 1 ELSE 0 END) / COUNT(cg.Student_ID), 2) AS Placement_Success_Rate
FROM career_guidance cg
WHERE cg.Industry_Placed_At IS NOT NULL
GROUP BY cg.Industry_of_Interest, cg.Industry_Placed_At
ORDER BY Placement_Success_Rate DESC;
"""
correlation_career_df = execute_query(query_5, conn)

# 6. Track student participation levels over time
query_6 = """
SELECT 
    sp.Student_ID,
    s.Full_Name AS Student_Name,
    COUNT(sp.Engagement_ID) AS Total_Engagements,
    ROUND(AVG(sp.Program_Engagement_Score), 2) AS Avg_Engagement_Score
FROM student_participation_records sp
JOIN student s ON sp.Student_ID = s.Student_ID
GROUP BY sp.Student_ID, s.Full_Name
ORDER BY Avg_Engagement_Score DESC;
"""
engagement_levels_df = execute_query(query_6, conn)

# 7. Identify students at risk of disengagement
query_7 = """
SELECT 
    sp.Student_ID,
    s.Full_Name AS Student_Name,
    sp.Attendance_Count,
    sp.Program_Engagement_Score
FROM student_participation_records sp
JOIN student s ON sp.Student_ID = s.Student_ID
WHERE sp.Attendance_Count < 3 OR sp.Program_Engagement_Score < 3
ORDER BY sp.Program_Engagement_Score ASC, sp.Attendance_Count ASC;
"""
students_at_risk_df = execute_query(query_7, conn)

# 8. Track impact of counselling on student engagement
query_8 = """
SELECT 
    sp.Student_ID,
    s.Full_Name AS Student_Name,
    COUNT(cs.Session_ID) AS Total_Counselling_Sessions,
    ROUND(AVG(sp.Program_Engagement_Score), 2) AS Avg_Engagement_Score
FROM student_participation_records sp
JOIN student s ON sp.Student_ID = s.Student_ID
LEFT JOIN counselling_session cs ON sp.Student_ID = cs.Student_ID
GROUP BY sp.Student_ID, s.Full_Name
ORDER BY Avg_Engagement_Score DESC;
"""
engagement_impact_df = execute_query(query_8, conn)

# 9. Track Acceptance Rates Based on Students’ Preferred University and Program Choices
query_9 = """
SELECT 
    u.University_Name,
    ua.Program_Applied,
    COUNT(ua.Student_ID) AS Total_Applications,
    SUM(CASE WHEN ua.Application_Status = 'Accepted' AND ua.Order_of_Preference IN (1, 2) THEN 1 ELSE 0 END) AS Accepted_In_Preferred_Choice,
    ROUND(100.0 * SUM(CASE WHEN ua.Application_Status = 'Accepted' AND ua.Order_of_Preference IN (1, 2) THEN 1 ELSE 0 END) / 
          COUNT(ua.Student_ID), 2) AS Preferred_Acceptance_Rate
FROM 
    University_Application ua
JOIN 
    University u ON ua.University_ID = u.University_ID
WHERE 
    ua.Application_Status = 'Accepted'
GROUP BY 
    u.University_Name, ua.Program_Applied
ORDER BY 
    Preferred_Acceptance_Rate DESC;
"""
preferred_university_df = execute_query(query_9, conn)


# Close the database connection
conn.close()

print("Data analysis completed successfully!")




