import os
import mysql.connector

conn = mysql.connector.connect(
    host="localhost",
    user="root",
    password=os.getenv("MYSQL_PASSWORD"),
    database="student_attendance"
)

cursor = conn.cursor()

while True:
    print("\n===== STUDENT ATTENDANCE MANAGEMENT SYSTEM =====")
    print("1. View All Students")
    print("2. View All Faculty")
    print("3. View All Subjects")
    print("4. View Attendance Report")
    print("5. Students Below 75% Attendance")
    print("6. Exit")
    print("7. Add New Student")
    print("8. Delete Student")
    print("9. Search Student")
    print("10. Update Student")
    print("11. Mark Attendance")

    choice = input("\nEnter your choice: ")

    if choice == '1':
        cursor.execute("SELECT * FROM students")
        for row in cursor.fetchall():
            print(row)

    elif choice == '2':
        cursor.execute("SELECT * FROM faculty")
        for row in cursor.fetchall():
            print(row)

    elif choice == '3':
        cursor.execute("SELECT * FROM subjects")
        for row in cursor.fetchall():
            print(row)

    
    elif choice == '4':
        cursor.execute("""
            SELECT s.student_name,
                   COUNT(a.attendance_id),
                   SUM(a.status = 'Present'),
                   ROUND(SUM(a.status = 'Present') * 100.0 /
                   COUNT(a.attendance_id), 2)
            FROM students s
            JOIN enrollments e ON s.student_id = e.student_id
            JOIN attendance a ON e.enrollment_id = a.enrollment_id
            GROUP BY s.student_id, s.student_name
        """)

        rows = cursor.fetchall()

        print("\nSTUDENT ATTENDANCE REPORT")
        print("-" * 65)
        print(f"{'Name':<15}{'Total':<10}{'Present':<10}{'Percentage':<15}")
        print("-" * 65)

        for row in rows:
            print(f"{row[0]:<15}{row[1]:<10}{row[2]:<10}{str(row[3]) + '%':<15}")

        print("-" * 65)


    
    elif choice == '5':
        cursor.execute("""
            SELECT s.student_name, sub.subject_name,
                   ROUND(SUM(a.status = 'Present') * 100.0 /
                   COUNT(*), 2)
            FROM attendance a
            JOIN enrollments e ON a.enrollment_id = e.enrollment_id
            JOIN students s ON e.student_id = s.student_id
            JOIN subjects sub ON e.subject_id = sub.subject_id
            GROUP BY s.student_id, s.student_name,
                     sub.subject_id, sub.subject_name
            HAVING SUM(a.status = 'Present') * 100.0 /
                   COUNT(*) < 75
        """)

        rows = cursor.fetchall()

        print("\n===== STUDENTS BELOW 75% ATTENDANCE =====")
        print("-" * 55)
        print(f"{'Student Name':<20}{'Subject':<20}{'Percentage':<15}")
        print("-" * 55)

        for row in rows:
            print(f"{row[0]:<20}{row[1]:<20}{str(row[2]) + '%':<15}")

        print("-" * 55)


    elif choice == '6':
        print("Thank you for using Student Attendance Management System!")
        break
    elif choice == '7':
        name = input("Enter student name: ")
        department = input("Enter department: ")
        year = int(input("Enter year of study: "))
        email = input("Enter email: ")

        query = """
        INSERT INTO students
        (student_name, department, year_of_study, email)
        VALUES (%s, %s, %s, %s)
        """

        cursor.execute(query, (name, department, year, email))
        conn.commit()

        print("Student added successfully!")
    elif choice == '8':
        student_id = int(input("Enter student ID to delete: "))

        cursor.execute(
            "DELETE FROM students WHERE student_id = %s",
            (student_id,)
        )

        conn.commit()

        if cursor.rowcount > 0:
            print("Student deleted successfully!")
        else:
            print("Student ID not found!")
    elif choice == '9':
        student_id = int(input("Enter student ID: "))

        cursor.execute(
            "SELECT * FROM students WHERE student_id = %s",
            (student_id,)
        )

        student = cursor.fetchone()

        if student:
            print("\nStudent Details:")
            print("ID:", student[0])
            print("Name:", student[1])
            print("Department:", student[2])
            print("Year:", student[3])
            print("Email:", student[4])
        else:
            print("Student not found!")
    elif choice == '10':
        student_id = int(input("Enter student ID to update: "))

        cursor.execute(
            "SELECT * FROM students WHERE student_id = %s",
            (student_id,)
        )

        student = cursor.fetchone()

        if student:
            print("Current Details:", student)

            department = input("Enter new department: ")
            year = int(input("Enter new year: "))
            email = input("Enter new email: ")

            cursor.execute("""
                UPDATE students
                SET department = %s,
                    year_of_study = %s,
                    email = %s
                WHERE student_id = %s
            """, (department, year, email, student_id))

            conn.commit()
            print("Student updated successfully!")

        else:
            print("Student ID not found!")
    
    elif choice == '11':
        print("\n===== ENROLLMENT DETAILS =====")

        cursor.execute("""
            SELECT e.enrollment_id, s.student_name, sub.subject_name
            FROM enrollments e
            JOIN students s ON e.student_id = s.student_id
            JOIN subjects sub ON e.subject_id = sub.subject_id
        """)

        for row in cursor.fetchall():
            print(row)

        enrollment_id = int(input("Enter enrollment ID: "))
        attendance_date = input("Enter date (YYYY-MM-DD): ")
        status = input("Enter status (Present/Absent): ").capitalize()

        if status not in ['Present', 'Absent']:
            print("Invalid attendance status!")

        else:
            cursor.execute("""
                SELECT * FROM attendance
                WHERE enrollment_id = %s
                AND attendance_date = %s
            """, (enrollment_id, attendance_date))

            existing = cursor.fetchone()

            if existing:
                print("Attendance already marked for this date!")

            else:
                cursor.execute("""
                    INSERT INTO attendance
                    (enrollment_id, attendance_date, status)
                    VALUES (%s, %s, %s)
                """, (enrollment_id, attendance_date, status))

                conn.commit()
                print("Attendance marked successfully!")

    
    else:
        print("Invalid choice! Please try again.")

cursor.close()
conn.close()
