from flask import Flask, request, redirect, render_template, session

from db_config import get_database_connection

#create Flask Application
app = Flask(__name__)

app.secret_key = 'student_task_manager'


#----------------
# LOGIN PAGE
#----------------

@app.route('/login', methods=['GET', 'POST'])
def login():
 

 if request.method == 'POST':
 
     username = request.form['username']
     password = request.form['password']
 
     # Create database connection
     connection = get_database_connection()
 
     # Create cursor object
     cursor = connection.cursor(dictionary=True)
 
     query = """
         SELECT * FROM users
         WHERE username = %s AND password = %s
     """
 
     cursor.execute(query, (username, password))
 
     user = cursor.fetchone()
 
     cursor.close()
 
     connection.close()
 
     # Check if user is authenticated
     if user:
 
         session['user_id'] = user['user_id']
         session['full_name'] = user['full_name']
 
         # if user present in session redirect to the dashboard
         return redirect('/')
 
     else:
 
         return render_template(
             'login.html',
             error='Invalid Username or Password'
         )
 
 return render_template(
     'login.html',
     error=None
 )
#Logout Route
@app.route('/logout')
def logout():

    session.clear()
 
    return redirect('/login')

   



#Dashboard(Home Page)
@app.route('/')
def home():

     # check user login
    if 'user_id' not in session:
        return redirect('/login')

    #Create database connection
    connection = get_database_connection()

    #create cursor object
    cursor = connection.cursor(dictionary=True)

    # --------------------------------------
    # Total Students
    # -------------------------------------

    cursor.execute(
        "SELECT COUNT(*) AS total FROM students3"
    )

    total_students3 = cursor.fetchone()["total"]

    # --------------------------------------
    # Total Tasks
    # -------------------------------------
    
    cursor.execute(
        "SELECT COUNT(*) AS tasks FROM tasks"
    )
    
    total_tasks = cursor.fetchone()["tasks"]


    # --------------------------------------
    # Total Attendance
    # -------------------------------------
        
    cursor.execute(
        "SELECT COUNT(*) AS attendance FROM attendance"
    )
        
    total_attendance = cursor.fetchone()["attendance"]

    # --------------------------------------
    # Total assignment
    # -------------------------------------
        
    cursor.execute(
        "SELECT COUNT(*) AS total FROM student_tasks"
    )
        
    total_assignments = cursor.fetchone()["total"]
     
  
    cursor.close()

    connection.close()

    #Load Dashbord page
    return render_template(
        'index.html',
        total_students3=total_students3,
        total_tasks=total_tasks,
        total_attendance=total_attendance,
        total_assignments=total_assignments
    )


# Add Students Page
@app.route('/add_student/',methods=['GET','POST'])
def add_student():

    # check user login
    if 'user_id' not in session:
        return redirect('/login')
    
    if request.method == 'POST':

        first_name = request.form['first_name']
        last_name = request.form['last_name']
        gender = request.form['gender']
        mobile_number = request.form['mobile_number']
        email = request.form['email']
        course_name = request.form['course_name']

        connection = get_database_connection()

        cursor = connection.cursor()

        query = """
            INSERT INTO students3 (
                first_name,
                last_name,
                gender,
                mobile_number,
                email,
                course_name,
                admission_date
            )
            VALUES (%s, %s, %s, %s, %s, %s, CURDATE())
        """

        cursor.execute(
            query,
            (
                first_name,
                last_name,
                gender,
                mobile_number,
                email,
                course_name,
            )
        )

        connection.commit()

        cursor.close()

        connection.close()

        return redirect('/students')

    return render_template(
            'add_student.html'
        )

#Students Page
@app.route('/students')
def students():


    # check user login
    if 'user_id' not in session:
        return redirect('/login')
    



    connection = get_database_connection()

    cursor = connection.cursor(dictionary=True)

    query = "SELECT * FROM students3"

    cursor.execute(query)

    student_list = cursor.fetchall()

    cursor.close()

    connection.close()

    return render_template(
        'students.html',
        students3 = student_list
    )


@app.route('/edit_student/<int:student_id>',methods=['GET', 'POST'])
def edit_student(student_id):

    #create database connection
    connection = get_database_connection()

    #create cursor object
    cursor = connection.cursor(dictionary=True)

    #check form submission
    if request.method == 'POST':

        first_name = request.form['first_name']
        last_name = request.form['last_name']
        gender = request.form['gender']
        mobile_number = request.form['mobile_number']
        email = request.form['email']
        course_name = request.form['course_name']

        #SQL Update Query
        query = """
            UPDATE students3
            SET

                first_name = %s,
                last_name = %s,
                gender = %s,
                mobile_number = %s,
                email = %s,
                course_name = %s
            WHERE student_id = %s
        """
        #Execute query
        cursor.execute(
            query,
            (
                first_name,
                last_name,
                gender,
                mobile_number,
                email,
                course_name,
                student_id
            )
        )

        #save changes
        connection.commit()

        #Close connection
        cursor.close()

        connection.close()

        #Redirect to students list

        return redirect('/students')

    #Fetch existing student data
    query="""
        SELECT * FROM students3 WHERE student_id = %s
    """

    #Execute query
    cursor.execute(query,(student_id,))

    #Fetch single student
    student = cursor.fetchone()

    #Close database connection
    cursor.close()

    connection.close()

    return render_template(
            'edit_student.html',
            student = student
    )

# Delete Student
@app.route('/delete_student/<int:student_id>')
def delete_student(student_id):

    # check user login
    if 'user_id' not in session:
        return redirect('/login')
        
    



    # create database connection
    connection = get_database_connection()

    # create cursor object
    cursor = connection.cursor()

    # SQL Delete query
    query = """
        DELETE FROM students3
        WHERE student_id = %s
    """

    

    # Execute query
    cursor.execute(query,(student_id,))
    
    # save changes
    connection.commit()

    #close database connection
    cursor.close()

    connection.close()

    # Redirect to student list page
    return redirect('/students')

# attendance page
@app.route('/attendance',methods=['GET','POST'])
def attendance():
    # create database connection
    connection = get_database_connection()

    # create cursor object
    cursor = connection.cursor(dictionary=True)

    # store attendance details in the table
    if request.method == 'POST':
        # get foem data
        student_id = request.form['student_id']
        attendance_date = request.form['attendance_date']
        attendance_status = request.form['attendance_status']
        remarks = request.form['remarks']

        #sql insert query to add attendance details

        query = """
            INSERT INTO attendance
            (
                student_id,
                attendance_date,
                attendance_status,
                remarks
            )
            VALUES
            (%s, %s, %s, %s)
        """
        # execute query
        cursor.execute(
            query,
            (
            student_id,
            attendance_date,
            attendance_status,
            remarks
            )

        )
        # save changes
        connection.commit()
        connection.close()
        # redirect page
        return redirect('/attendance_report')

    # Fetch All student names in the select student element
    query = """

        SELECT * FROM students3
        ORDER BY first_name ASC
    """
    # Execute query
    cursor.execute(query)

    # fetch students
    student_list = cursor.fetchall()

    #close connection
    cursor.close()

    connection.close()

    # load page
    return render_template('attendance.html',students3=student_list)


# attendance report page
@app.route('/attendance_report')
def attendance_report():

    # check user login
    if 'user_id' not in session:
        return redirect('/login')
    


    # create database connection
    connection=get_database_connection()
    
    # create cursor object
    cursor=connection.cursor(dictionary=True)

    # sql query with inner join
    query = """
        SELECT
            attendance.attendance_id,
            attendance.attendance_date,
            attendance.attendance_status,
            attendance.remarks,

            students3.first_name,
            students3.last_name,
            students3.course_name

        FROM attendance
        INNER JOIN students3
        ON attendance.student_id = students3.student_id
        ORDER BY attendance.attendance_id DESC
    
    """ 
    #Execute query
    cursor.execute(query)
    # Fetch records
    attendance_list =cursor.fetchall()

    #close connection
    cursor.close()

    connection.close()

    # load report page
    return render_template(
        'attendance_report.html',
        attendance_records=attendance_list
    )

# ADD task page
@app.route('/add_task',methods=['GET','POST'])
def add_task():

    # check user login
    if 'user_id' not in session:
        return redirect('/login')


    # save task
    if request.method == 'POST':

        #GET form data
        task_name=request.form['task_name']
        task_description=request.form['task_description']
        due_date=request.form['due_date']
        maximum_marks=request.form['maximum_marks']

        # create database connection
        connection=get_database_connection()

        #create cursor object
        cursor=connection.cursor(dictionary=True)

        # SQL INSERT query
        query="""
            INSERT INTO tasks
            (
                task_name,
                task_description,
                due_date,
                maximum_marks

            )
            VALUES
            (%s,%s,%s,%s)
        """

        #Execute query
        cursor.execute(
            query,
            (
                task_name,
                task_description,
                due_date,
                maximum_marks

            )
         )

        # save changes
        connection.commit()

        # close connection
        cursor.close()   

        connection.close()

        # REdirect to the Tasks list page
        return redirect('/tasks')

    return render_template('add_task.html')


#Tasks page
@app.route('/tasks')
def tasks():

    # check user login
    if 'user_id' not in session:
        return redirect('/login')


    #create database connection
    connection=get_database_connection()

    # create cursor object
    cursor=connection.cursor(dictionary=True)

    # SQL query to fetch all Tasks
    query="""
        SELECT * FROM tasks
        ORDER BY task_id DESC
    """

    # execute query
    cursor.execute(query)

    #Fetch tasks
    task_list=cursor.fetchall()

    #close connection
    cursor.close()

    connection.close()

    # Load Tasks List Page
    return render_template(
        'tasks.html',
        tasks=task_list
    )

# assign task to the student
@app.route('/assign_task', methods=['GET','POST'])
def assign_task():

    # check user login
    if 'user_id' not in session:
        return redirect('/login')
        
    

    # create database connection
    connection = get_database_connection()
    cursor=connection.cursor(dictionary=True)

    #save assignment
    if request.method == 'POST':

        #GET FORM DATA
        student_id = request.form['student_id']
        task_id = request.form['task_id']
        submission_status = request.form['submission_status']
        marks_obtained = request.form['marks_obtained']
        remarks = request.form['remarks']

        #sql insert query
        query="""
            INSERT INTO student_tasks
            (
                student_id,
                task_id,
                submission_status,
                marks_obtained,
                remarks,
                submission_date
            )
            VALUES
            (%s, %s, %s, %s, %s, CURDATE())

        """
        cursor.execute(
            query,
            (
                student_id,
                task_id,
                submission_status,
                marks_obtained,
                remarks
            )
        )
        connection.commit()

        cursor.close()

        connection.close()

        return redirect('/student_tasks')

    #fetch students
    cursor.execute("""
            SELECT * FROM students3
            ORDER BY first_name ASC
    """)

    student_list = cursor.fetchall()    
    

    #fetch tasks
    cursor.execute("""
        SELECT * FROM tasks
        ORDER BY task_id DESC
    """) 
    task_list = cursor.fetchall()

    #close connection
    cursor.close()
    connection.close()

    return render_template(
        'assign_task.html',
        students3=student_list,
        tasks=task_list
    )

#student task report
@app.route('/student_tasks')
def student_tasks():

    # check user login
    if 'user_id' not in session:
        return redirect('/login')
            
        


    # create database connection
    connection = get_database_connection()

    cursor =  connection.cursor(dictionary=True)

    # sql query with multiple joins
    query="""
        SELECT
            student_tasks.student_task_id,
            student_tasks.submission_status,
            student_tasks.marks_obtained,
            student_tasks.submission_date,
            student_tasks.remarks,

            students3.first_name,
            students3.last_name,

            tasks.task_name,
            tasks.maximum_marks

        FROM student_tasks

        INNER JOIN students3
            ON student_tasks.student_id = students3.student_id

        INNER JOIN tasks
            ON student_tasks.task_id = tasks.task_id
        
        ORDER BY student_tasks.student_task_id DESC

    """
    # execute query
    cursor.execute(query)
    # fetch records
    task_records = cursor.fetchall()
    # close connection
    cursor.close()
    connection.close()
    # load page
    return render_template(
        'student_tasks.html',
        task_records=task_records
    )


#Attendance summary report
@app.route('/attendance_summary')
def attendance_summary():

    # check user login
    if 'user_id' not in session:
        return redirect('/login')

    #create database connection
    connection = get_database_connection()

    # create cursor object
    cursor = connection.cursor(dictionary=True)

    # sql summary query for attendance with aggregate functions
    query="""
        SELECT
            attendance_date,

            COUNT(attendance_id) AS total_records,

            SUM(
                CASE
                    WHEN attendance_status = 'present'
                    THEN 1
                    ELSE 0
                END
            ) AS total_present,
            SUM(
                CASE
                    WHEN attendance_status = 'absent'
                    THEN 1
                    ELSE 0
                    END
            ) AS total_absent,

            SUM(
                CASE
                    WHEN attendance_status = 'leave'
                    THEN 1
                    ELSE 0
                    END
            ) AS total_leave

        FROM attendance

        GROUP BY attendance_date

        ORDER BY attendance_date DESC
                        
    """

    cursor.execute(query)
    attendance_summary_records = cursor.fetchall()

    cursor.close()

    connection.close()

    return render_template(
        'attendance_summary.html',
        attendance_summary_records=attendance_summary_records
    )

# student performance report
@app.route('/performance_report')
def performance_report():

    # check user login
    if 'user_id' not in session:
        return redirect('/login')

    # create database connection
    connection = get_database_connection()

    #create cursor object
    cursor = connection.cursor(dictionary=True)

    #sql query with GROUP BY and agg fun
    query="""
        SELECT

            students3.student_id,
            students3.first_name,
            students3.last_name,
            students3.course_name,

            COUNT(student_tasks.student_task_id) AS total_tasks,

            SUM(student_tasks.marks_obtained) AS total_marks,

            AVG(student_tasks.marks_obtained) AS average_marks,

            SUM(
                CASE
                    WHEN submission_status = 'submitted'
                    THEN 1
                    ELSE 0
                END
                    
            ) AS submitted_tasks
            FROM students3

            LEFT JOIN student_tasks
                ON students3.student_id = student_tasks.student_id

            GROUP BY
                
                students3.student_id,
                students3.first_name,
                students3.last_name,
                students3.course_name

            ORDER BY total_marks DESC
                
    """
    cursor.execute(query)

    #fetch report data
    performance_reports = cursor.fetchall()
    cursor.close()

    connection.close()

    return render_template(
        'performance_report.html',
        performance_records=performance_reports
    )



                
    

if __name__=='__main__':
    app.run(debug=True)



