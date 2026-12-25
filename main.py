
from fastapi import FastAPI,HTTPException
from pydantic import BaseModel
from typing import Optional
import mysql.connector

app=FastAPI()


#first we create a connection of database
def get_connection():
    conn=mysql.connector.connect(
        host="localhost",
        user="root",
        password="123456",
        database="College_CRUD"
    )
    return conn

#models receveing students details
class Students(BaseModel):
    name:str
    email:str
    age:int


class StudentUpdate(BaseModel):
    name:Optional[str]=None
    email:Optional[str]=None
    age:Optional[int]=None


#operation 1 (Create)
# POST API - Insert a new student
@app.post("/students")
def create_students(student:Students):
    #connect to my sql
    conn=get_connection()

    #create a cursor to execute sql query
    cursor=conn.cursor()

    #sql query to insert data
    query="insert into students(name,email,age) values (%s,%s,%s)"

    #execute
    cursor.execute(query,(student.name,student.email,student.age))

    #save
    conn.commit()

    # Get automatically generated student ID
    student_id = cursor.lastrowid

    #close cursor and connection
    cursor.close()
    conn.close()

    return{
        "message":"Student create succssfully",
        "id":student_id
    }

#op 2 (Read)
# GET API - Display all students
@app.get("/students")
def get_students():
    #first connection set
    conn=get_connection()

    #then cursor set
    cursor=conn.cursor(dictionary=True)
    
    #sql query to fetch
    query="select * from students"

    #execute
    cursor.execute(query)

    #fetch all records
    result=cursor.fetchall()

    #close connection
    cursor.close()
    conn.close()

    return result

# GET API - Display one student using ID
@app.get("/students/{student_id}")
def get_student(student_id:int):
    #connect to my sql
    conn=get_connection()

    #cursor set
    cursor=conn.cursor(dictionary=True)

    #query
    query="select * from students where id=%s"

    #execute
    cursor.execute(query,(student_id,))

    #fetch one record
    result=cursor.fetchone()

    cursor.close()
    conn.close()
    if result is None:
        raise HTTPException(status_code=404,detail="Not found")
    return result

#op 3 (PUT)
# PUT API - Update all student details

@app.put("/students/{student_id}")
def update_student(student_id:int,student:Students):

    #connection
    conn=get_connection()

    #cursor set
    cursor=conn.cursor()

    #update query
    query="update students set name=%s,email=%s,age=%s where id = %s"

    #execute query
    cursor.execute(query,(student.name,student.email,student.age,student_id))

    #check whether student exists
    if cursor.rowcount == 0:
        cursor.execute("select id from students where id=%s",(student_id,))
        result=cursor.fetchone()

        if result is None:
            cursor.close()
            conn.close()
            raise HTTPException(status_code=404, detail="Student not found")

    # Save changes
    conn.commit()

    # Close connection
    cursor.close()
    conn.close()

    # Return updated details
    return {
        "message": "Student updated successfully"
    }

# PATCH API - Update selected student details
@app.patch("/students/{student_id}")
def patch_student(student_id: int, student: StudentUpdate):

    # Connect to MySQL
    connection = get_connection()

    # Create cursor to execute SQL queries
    cursor = connection.cursor()

    # Check whether student exists
    cursor.execute(
        "SELECT * FROM students WHERE id = %s",
        (student_id,)
    )

    existing_student = cursor.fetchone()

    # If student does not exist, return error
    if existing_student is None:
        cursor.close()
        connection.close()

        raise HTTPException(status_code=404, detail="Student not found")

    # Update name if provided
    if student.name is not None:
        cursor.execute(
            "UPDATE students SET name = %s WHERE id = %s",
            (student.name, student_id)
        )

    # Update email if provided
    if student.email is not None:
        cursor.execute(
            "UPDATE students SET email = %s WHERE id = %s",
            (student.email, student_id)
        )

    # Update age if provided
    if student.age is not None:
        cursor.execute(
            "UPDATE students SET age = %s WHERE id = %s",
            (student.age, student_id)
        )

    # Save changes in database
    connection.commit()

    # Close cursor and connection
    cursor.close()
    connection.close()

    return {
        "message": "Student details updated successfully"
    }

#op 4 (Delte)
# DELETE API - Delete student using ID
@app.delete("/students/{student_id}")
def delete_student(student_id: int):

    # Connect to MySQL
    conn = get_connection()

    # Create cursor
    cursor = conn.cursor()

    # SQL query to delete student
    query = "DELETE FROM students WHERE id=%s"

    # Execute query
    cursor.execute(query, (student_id,))

    # Check whether student exists
    if cursor.rowcount == 0:
        cursor.close()
        conn.close()
        raise HTTPException(status_code=404, detail="Student not found")

    # Save changes
    conn.commit()

    # Close connection
    cursor.close()
    conn.close()

    # Return response
    return {
        "message": "Student deleted successfully"
    }